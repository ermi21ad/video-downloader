#!/usr/bin/env python3
"""
Video Downloader API Server
Access via: http://localhost:8080
Download videos from any site through Chrome
"""

from flask import Flask, request, jsonify, send_file, render_template_string
from flask_cors import CORS
import yt_dlp
import os
import uuid
import threading
import time
import json
import re
from datetime import datetime

# ==================== CONFIGURATION ====================

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

DOWNLOADS_DIR = "downloads"
HISTORY_FILE = "download_history.json"
os.makedirs(DOWNLOADS_DIR, exist_ok=True)

# Store active downloads
active_downloads = {}
download_history = []

# ==================== LOAD HISTORY ====================

def load_history():
    global download_history
    try:
        with open(HISTORY_FILE, 'r') as f:
            download_history = json.load(f)
    except:
        download_history = []

def save_history():
    with open(HISTORY_FILE, 'w') as f:
        json.dump(download_history, f, indent=2)

load_history()

# ==================== HTML INTERFACE ====================

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🎬 Video Downloader API</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }
        h1 {
            color: #333;
            margin-bottom: 10px;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .subtitle {
            color: #666;
            margin-bottom: 30px;
            font-size: 14px;
        }
        .input-group {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }
        .input-group input {
            flex: 1;
            padding: 15px 20px;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            font-size: 16px;
            min-width: 200px;
            transition: border-color 0.3s;
        }
        .input-group input:focus {
            outline: none;
            border-color: #667eea;
        }
        .input-group select {
            padding: 15px 20px;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            font-size: 16px;
            background: white;
            cursor: pointer;
        }
        .btn {
            padding: 15px 30px;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
            color: white;
        }
        .btn-primary {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.4);
        }
        .btn-primary:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        .btn-success {
            background: #10b981;
        }
        .btn-danger {
            background: #ef4444;
        }
        .btn-info {
            background: #3b82f6;
        }
        #status {
            padding: 15px;
            border-radius: 10px;
            margin: 20px 0;
            display: none;
            font-weight: 500;
        }
        #status.loading {
            display: block;
            background: #dbeafe;
            color: #1e40af;
            border: 1px solid #93c5fd;
        }
        #status.success {
            display: block;
            background: #d1fae5;
            color: #065f46;
            border: 1px solid #6ee7b7;
        }
        #status.error {
            display: block;
            background: #fee2e2;
            color: #991b1b;
            border: 1px solid #fca5a5;
        }
        #status.info {
            display: block;
            background: #fef3c7;
            color: #92400e;
            border: 1px solid #fcd34d;
        }
        .video-info {
            background: #f8fafc;
            border-radius: 10px;
            padding: 20px;
            margin: 20px 0;
            display: none;
        }
        .video-info h3 {
            color: #333;
            margin-bottom: 10px;
        }
        .video-info .detail {
            color: #666;
            margin: 5px 0;
        }
        .progress-bar {
            width: 100%;
            height: 8px;
            background: #e5e7eb;
            border-radius: 4px;
            overflow: hidden;
            margin: 10px 0;
            display: none;
        }
        .progress-bar .progress {
            height: 100%;
            background: linear-gradient(90deg, #667eea, #764ba2);
            width: 0%;
            transition: width 0.5s;
        }
        .history {
            margin-top: 30px;
            border-top: 2px solid #e5e7eb;
            padding-top: 20px;
        }
        .history h3 {
            color: #333;
            margin-bottom: 15px;
        }
        .history-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 10px 15px;
            background: #f8fafc;
            border-radius: 8px;
            margin-bottom: 8px;
            font-size: 14px;
        }
        .history-item .title {
            flex: 1;
            color: #333;
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
            margin-right: 10px;
        }
        .history-item .date {
            color: #999;
            font-size: 12px;
            margin-right: 10px;
        }
        .history-item .status {
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
            font-weight: 600;
        }
        .status-downloaded { background: #d1fae5; color: #065f46; }
        .status-failed { background: #fee2e2; color: #991b1b; }
        .quick-links {
            margin: 20px 0;
            padding: 15px;
            background: #f1f5f9;
            border-radius: 10px;
        }
        .quick-links .label {
            color: #666;
            font-size: 12px;
            margin-bottom: 8px;
        }
        .quick-links .links {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }
        .quick-links .links button {
            padding: 5px 15px;
            border: 1px solid #cbd5e1;
            border-radius: 6px;
            background: white;
            cursor: pointer;
            font-size: 12px;
        }
        .quick-links .links button:hover {
            background: #667eea;
            color: white;
            border-color: #667eea;
        }
        .badge {
            display: inline-block;
            background: #10b981;
            color: white;
            padding: 2px 10px;
            border-radius: 20px;
            font-size: 12px;
        }
        @media (max-width: 600px) {
            .container { padding: 15px; }
            .input-group { flex-direction: column; }
            .input-group input { width: 100%; }
            .input-group select { width: 100%; }
            .btn { width: 100%; }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎬 Video Downloader API</h1>
        <p class="subtitle">Download videos from any site. Supports 1000+ platforms!</p>
        
        <div class="quick-links">
            <div class="label">📌 Quick Test Links</div>
            <div class="links">
                <button onclick="testURL('https://www.youtube.com/watch?v=dQw4w9WgXcQ')">Rick Astley</button>
                <button onclick="testURL('https://www.youtube.com/watch?v=jNQXAC9IVRw')">Me at the zoo</button>
                <button onclick="testURL('https://vimeo.com/76979871')">Vimeo Test</button>
                <button onclick="document.getElementById('url').value=''">Clear</button>
            </div>
        </div>

        <div class="input-group">
            <input type="text" id="url" placeholder="Paste video URL here..." />
            <select id="quality">
                <option value="best">Best Quality</option>
                <option value="bestvideo">Best Video Only</option>
                <option value="bestaudio">Audio Only (MP3)</option>
                <option value="worst">Lowest Quality</option>
            </select>
            <button class="btn btn-primary" id="downloadBtn" onclick="downloadVideo()">📥 Download</button>
        </div>

        <div id="status"></div>

        <div class="progress-bar" id="progressBar">
            <div class="progress" id="progress"></div>
        </div>

        <div class="video-info" id="videoInfo">
            <h3>🎬 Video Information</h3>
            <div class="detail" id="videoTitle"></div>
            <div class="detail" id="videoDetails"></div>
            <div class="detail" id="videoSize"></div>
        </div>

        <div class="history" id="historySection">
            <h3>📜 Download History <span class="badge" id="historyCount">0</span></h3>
            <div id="historyList"></div>
        </div>
    </div>

    <script>
        let isDownloading = false;

        function testURL(url) {
            document.getElementById('url').value = url;
            downloadVideo();
        }

        async function downloadVideo() {
            if (isDownloading) return;
            
            const url = document.getElementById('url').value.trim();
            const quality = document.getElementById('quality').value;
            
            if (!url) {
                showStatus('Please enter a video URL', 'error');
                return;
            }

            // Validate URL
            if (!url.startsWith('http://') && !url.startsWith('https://')) {
                showStatus('Please enter a valid URL (starts with http:// or https://)', 'error');
                return;
            }

            isDownloading = true;
            document.getElementById('downloadBtn').disabled = true;
            document.getElementById('downloadBtn').textContent = '⏳ Downloading...';
            
            showStatus('🔄 Fetching video information...', 'loading');
            document.getElementById('progressBar').style.display = 'block';
            document.getElementById('videoInfo').style.display = 'none';

            try {
                // Get video info first
                const infoResponse = await fetch('/info', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ url: url })
                });

                if (!infoResponse.ok) {
                    const error = await infoResponse.json();
                    throw new Error(error.error || 'Failed to get video info');
                }

                const info = await infoResponse.json();
                document.getElementById('videoInfo').style.display = 'block';
                document.getElementById('videoTitle').innerHTML = `📹 <strong>${info.title}</strong>`;
                document.getElementById('videoDetails').textContent = `🌐 ${info.website} • ${info.duration || 'Unknown duration'}`;
                document.getElementById('videoSize').textContent = `📦 ${info.size || 'Size unknown'}`;

                // Start download
                showStatus('📥 Downloading... Please wait', 'loading');
                setProgress(30);

                const downloadResponse = await fetch('/download', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ 
                        url: url, 
                        quality: quality,
                        download_id: info.download_id 
                    })
                });

                if (!downloadResponse.ok) {
                    const error = await downloadResponse.json();
                    throw new Error(error.error || 'Download failed');
                }

                const result = await downloadResponse.json();
                setProgress(100);
                
                if (result.success) {
                    showStatus(`✅ Download complete! Video saved: ${result.filename}`, 'success');
                    document.getElementById('videoSize').textContent = `📦 ${result.size || 'Unknown size'} • ✅ Downloaded`;
                    
                    // Add to history
                    addHistoryItem(result.filename, result.url || url, 'success');
                    
                    // Provide download link
                    const downloadLink = document.createElement('a');
                    downloadLink.href = `/file/${result.filename}`;
                    downloadLink.download = result.filename;
                    downloadLink.style.display = 'none';
                    document.body.appendChild(downloadLink);
                    downloadLink.click();
                    document.body.removeChild(downloadLink);
                    
                    setTimeout(() => {
                        showStatus(`✅ Download complete! Video saved to Chrome Downloads`, 'success');
                    }, 1000);
                } else {
                    throw new Error(result.error || 'Download failed');
                }

            } catch (error) {
                showStatus(`❌ Error: ${error.message}`, 'error');
                addHistoryItem(url, url, 'failed');
            } finally {
                isDownloading = false;
                document.getElementById('downloadBtn').disabled = false;
                document.getElementById('downloadBtn').textContent = '📥 Download';
                setTimeout(() => {
                    document.getElementById('progressBar').style.display = 'none';
                }, 3000);
            }
        }

        function showStatus(message, type) {
            const status = document.getElementById('status');
            status.textContent = message;
            status.className = type;
            status.style.display = 'block';
        }

        function setProgress(value) {
            document.getElementById('progress').style.width = value + '%';
        }

        function addHistoryItem(title, url, status) {
            const list = document.getElementById('historyList');
            const item = document.createElement('div');
            item.className = 'history-item';
            const date = new Date().toLocaleTimeString();
            const statusClass = status === 'success' ? 'status-downloaded' : 'status-failed';
            const statusText = status === 'success' ? '✅ Downloaded' : '❌ Failed';
            
            item.innerHTML = `
                <span class="title" title="${title}">${title.length > 40 ? title.substring(0, 40) + '...' : title}</span>
                <span class="date">${date}</span>
                <span class="status ${statusClass}">${statusText}</span>
            `;
            list.insertBefore(item, list.firstChild);
            
            const count = document.getElementById('historyCount');
            count.textContent = parseInt(count.textContent) + 1;
        }

        // Load history
        async function loadHistory() {
            try {
                const response = await fetch('/history');
                const history = await response.json();
                const list = document.getElementById('historyList');
                history.forEach(item => {
                    const div = document.createElement('div');
                    div.className = 'history-item';
                    const statusClass = item.success ? 'status-downloaded' : 'status-failed';
                    const statusText = item.success ? '✅ Downloaded' : '❌ Failed';
                    div.innerHTML = `
                        <span class="title" title="${item.filename}">${item.filename.length > 40 ? item.filename.substring(0, 40) + '...' : item.filename}</span>
                        <span class="date">${item.time}</span>
                        <span class="status ${statusClass}">${statusText}</span>
                    `;
                    list.appendChild(div);
                });
                document.getElementById('historyCount').textContent = history.length;
            } catch(e) {}
        }

        // Enter key support
        document.getElementById('url').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                downloadVideo();
            }
        });

        // Load history on page load
        loadHistory();
    </script>
</body>
</html>
"""

# ==================== API ROUTES ====================

@app.route('/')
def index():
    """Serve the main interface"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/info', methods=['POST'])
def get_video_info():
    """Get video information without downloading"""
    data = request.json
    url = data.get('url')
    
    if not url:
        return jsonify({'error': 'No URL provided'}), 400
    
    try:
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            # Detect website
            website = "Unknown"
            if 'youtube.com' in url or 'youtu.be' in url:
                website = "YouTube"
            elif 'vimeo.com' in url:
                website = "Vimeo"
            elif 'facebook.com' in url:
                website = "Facebook"
            elif 'instagram.com' in url:
                website = "Instagram"
            elif 'tiktok.com' in url:
                website = "TikTok"
            elif 'twitter.com' in url:
                website = "Twitter/X"
            
            # Get duration
            duration = info.get('duration')
            if duration:
                minutes = duration // 60
                seconds = duration % 60
                duration_str = f"{minutes}m {seconds}s"
            else:
                duration_str = "Unknown"
            
            # Get file size (estimate)
            size = info.get('filesize_approx') or info.get('filesize')
            if size:
                if size > 1024 * 1024 * 1024:
                    size_str = f"{size / (1024*1024*1024):.2f} GB"
                elif size > 1024 * 1024:
                    size_str = f"{size / (1024*1024):.2f} MB"
                else:
                    size_str = f"{size / 1024:.2f} KB"
            else:
                size_str = "Unknown"
            
            return jsonify({
                'title': info.get('title', 'Unknown'),
                'website': website,
                'duration': duration_str,
                'size': size_str,
                'download_id': str(uuid.uuid4()),
                'thumbnail': info.get('thumbnail'),
            })
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/download', methods=['POST'])
def download_video():
    """Download the video"""
    data = request.json
    url = data.get('url')
    quality = data.get('quality', 'best')
    download_id = data.get('download_id', str(uuid.uuid4()))
    
    if not url:
        return jsonify({'error': 'No URL provided'}), 400
    
    try:
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"video_{timestamp}.mp4"
        
        ydl_opts = {
            'outtmpl': os.path.join(DOWNLOADS_DIR, '%(title)s_%(id)s.%(ext)s'),
            'format': quality,
            'quiet': False,
            'no_warnings': True,
            'ignoreerrors': True,
            'retries': 5,
            'socket_timeout': 60,
            'headers': {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
        }
        
        # Handle audio-only
        if quality == 'bestaudio':
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            })
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            
            # Get the actual filename
            downloaded_file = ydl.prepare_filename(info)
            if quality == 'bestaudio':
                downloaded_file = downloaded_file.rsplit('.', 1)[0] + '.mp3'
            
            # Get file size
            size = os.path.getsize(downloaded_file) if os.path.exists(downloaded_file) else 0
            
            # Save to history
            history_entry = {
                'filename': os.path.basename(downloaded_file),
                'url': url,
                'time': datetime.now().strftime("%H:%M:%S"),
                'success': True,
                'size': f"{size / (1024*1024):.2f} MB" if size > 0 else "Unknown"
            }
            download_history.insert(0, history_entry)
            save_history()
            
            return jsonify({
                'success': True,
                'filename': os.path.basename(downloaded_file),
                'size': f"{size / (1024*1024):.2f} MB" if size > 0 else "Unknown",
                'url': url
            })
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/file/<filename>')
def download_file(filename):
    """Download the file directly"""
    try:
        filepath = os.path.join(DOWNLOADS_DIR, filename)
        if os.path.exists(filepath):
            return send_file(filepath, as_attachment=True)
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/history')
def get_history():
    """Get download history"""
    return jsonify(download_history[:20])

@app.route('/status')
def status():
    """Check server status"""
    return jsonify({
        'status': 'running',
        'downloads_dir': DOWNLOADS_DIR,
        'history_count': len(download_history)
    })

# ==================== MAIN ====================

if __name__ == '__main__':
    print("""
    🎬 Video Downloader API Server
    =============================
    
    Access the interface at:
    → http://localhost:8080
    → http://127.0.0.1:8080
    
    On your phone, open Chrome and visit the URL above.
    
    Supported sites: 1000+ including YouTube, Facebook, 
    Instagram, TikTok, Twitter, Vimeo, and more!
    
    Press Ctrl+C to stop the server
    =============================
    """)
    
    app.run(host='0.0.0.0', port=8080, debug=False, threaded=True)
