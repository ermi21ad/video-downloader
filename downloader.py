#!/usr/bin/env python3
"""
Video Downloader for Termux
Supports 1000+ sites including YouTube, Facebook, Instagram, etc.
"""

import yt_dlp
import os
import sys
import json
import logging
from datetime import datetime

# ==================== CONFIGURATION ====================

CONFIG_FILE = "config/settings.json"
LOG_FILE = "logs/download.log"
DOWNLOADS_DIR = "downloads"

# ==================== LOGGING SETUP ====================

def setup_logging():
    """Initialize logging system"""
    os.makedirs("logs", exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(LOG_FILE),
            logging.StreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logging()

# ==================== LOAD CONFIG ====================

def load_config():
    """Load settings from JSON file"""
    try:
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.warning(f"Config file not found. Using defaults.")
        return {
            "default_output": "./downloads",
            "default_quality": "best",
            "max_retries": 3,
            "timeout": 30
        }
    except json.JSONDecodeError:
        logger.error("Invalid JSON in config file. Using defaults.")
        return {}

config = load_config()

# ==================== CORE DOWNLOAD FUNCTION ====================

def download_video(url, quality=None, output_dir=None):
    """
    Download video from any supported URL
    
    Args:
        url (str): Video URL to download
        quality (str): 'best', 'worst', 'bestaudio', or 'bestvideo'
        output_dir (str): Where to save the file
    
    Returns:
        bool: True if successful, False otherwise
    """
    
    # Set defaults from config
    if output_dir is None:
        output_dir = config.get("default_output", "./downloads")
    
    if quality is None:
        quality = config.get("default_quality", "best")
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Download options
    ydl_opts = {
        'outtmpl': f'{output_dir}/%(title)s.%(ext)s',
        'format': quality,
        'quiet': False,
        'no_warnings': False,
        'ignoreerrors': True,
        'retries': config.get("max_retries", 3),
        'socket_timeout': config.get("timeout", 30),
        'headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    }
    
    try:
        logger.info(f"📥 Starting download: {url}")
        logger.info(f"📁 Output directory: {output_dir}")
        logger.info(f"🎯 Quality: {quality}")
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
            
        logger.info("✅ Download completed successfully!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Download failed: {str(e)}")
        return False

# ==================== AUDIO-ONLY DOWNLOAD ====================

def download_audio(url, output_dir=None):
    """
    Download audio only as MP3
    
    Args:
        url (str): Video URL
        output_dir (str): Where to save the file
    
    Returns:
        bool: True if successful, False otherwise
    """
    
    if output_dir is None:
        output_dir = config.get("default_output", "./downloads")
    
    os.makedirs(output_dir, exist_ok=True)
    
    ydl_opts = {
        'outtmpl': f'{output_dir}/%(title)s.%(ext)s',
        'format': 'bestaudio/best',
        'quiet': False,
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
        }],
        'headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    }
    
    try:
        logger.info(f"🎵 Downloading audio: {url}")
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
            
        logger.info("✅ Audio download completed!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Audio download failed: {str(e)}")
        return False

# ==================== PLAYLIST DOWNLOAD ====================

def download_playlist(url, quality=None, max_count=None):
    """
    Download entire playlist
    
    Args:
        url (str): Playlist URL
        quality (str): Video quality
        max_count (int): Maximum videos to download
    
    Returns:
        bool: True if successful, False otherwise
    """
    
    output_dir = config.get("default_output", "./downloads")
    os.makedirs(output_dir, exist_ok=True)
    
    ydl_opts = {
        'outtmpl': f'{output_dir}/%(playlist_title)s/%(title)s.%(ext)s',
        'format': quality or config.get("default_quality", "best"),
        'quiet': False,
        'ignoreerrors': True,
        'playlistend': max_count,
        'headers': {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    }
    
    try:
        logger.info(f"📋 Downloading playlist: {url}")
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
            
        logger.info("✅ Playlist download completed!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Playlist download failed: {str(e)}")
        return False

# ==================== URL VALIDATION ====================

def is_valid_url(url):
    """Check if URL is valid"""
    import re
    url_pattern = re.compile(
        r'^(https?://)?'  # http:// or https://
        r'([a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}'  # domain
        r'(/.*)?$'  # path
    )
    return bool(url_pattern.match(url))

# ==================== INTERACTIVE MENU ====================

def show_menu():
    """Display interactive menu"""
    print("\n" + "="*50)
    print("      🎬 VIDEO DOWNLOADER FOR TERMUX")
    print("="*50)
    print("1. Download Video (Best Quality)")
    print("2. Download Video (Specific Quality)")
    print("3. Download Audio Only (MP3)")
    print("4. Download Playlist")
    print("5. Show Supported Sites")
    print("6. View Download History")
    print("7. Exit")
    print("="*50)

def show_supported_sites():
    """Display list of supported sites"""
    sites = config.get("supported_sites", [
        "YouTube", "Vimeo", "Facebook", "Instagram", 
        "Twitter/X", "TikTok", "Reddit", "Twitch",
        "Dailymotion", "BBC", "CNN", "VK", "Rutube",
        "Bilibili", "Niconico", "SoundCloud", "Bandcamp"
    ])
    
    print("\n📺 SUPPORTED SITES:")
    print("-" * 40)
    for i, site in enumerate(sites, 1):
        print(f"  {i:2}. {site}")
    print("-" * 40)
    print("  Plus 1000+ more sites!\n")

def view_history():
    """Display download history from log file"""
    if not os.path.exists(LOG_FILE):
        print("\n📭 No download history found.\n")
        return
    
    print("\n📜 RECENT DOWNLOADS:")
    print("-" * 50)
    
    with open(LOG_FILE, 'r') as f:
        lines = f.readlines()
        # Show last 10 entries
        for line in lines[-10:]:
            if "Downloading" in line or "completed" in line:
                print(f"  {line.strip()}")
    
    print("-" * 50)
    print(f"  Full log: {LOG_FILE}\n")

# ==================== MAIN PROGRAM ====================

def main():
    """Main program loop"""
    
    # Check if URL provided as command line argument
    if len(sys.argv) > 1:
        url = sys.argv[1]
        if is_valid_url(url):
            download_video(url)
            return
    
    # Interactive mode
    while True:
        show_menu()
        choice = input("\nEnter your choice (1-7): ").strip()
        
        if choice == '1':
            url = input("Enter video URL: ").strip()
            if is_valid_url(url):
                download_video(url)
            else:
                print("❌ Invalid URL. Please try again.")
                
        elif choice == '2':
            url = input("Enter video URL: ").strip()
            if is_valid_url(url):
                print("\nQuality options:")
                print("  best    - Best quality")
                print("  worst   - Lowest quality")
                print("  bestvideo - Best video only")
                print("  bestaudio - Audio only")
                quality = input("Enter quality: ").strip() or "best"
                download_video(url, quality)
            else:
                print("❌ Invalid URL.")
                
        elif choice == '3':
            url = input("Enter video URL: ").strip()
            if is_valid_url(url):
                download_audio(url)
            else:
                print("❌ Invalid URL.")
                
        elif choice == '4':
            url = input("Enter playlist URL: ").strip()
            if is_valid_url(url):
                max_count = input("Max videos to download (press Enter for all): ").strip()
                max_count = int(max_count) if max_count else None
                download_playlist(url, max_count=max_count)
            else:
                print("❌ Invalid URL.")
                
        elif choice == '5':
            show_supported_sites()
            
        elif choice == '6':
            view_history()
            
        elif choice == '7':
            print("\n👋 Goodbye!\n")
            break
            
        else:
            print("❌ Invalid choice. Please enter 1-7.")

# ==================== ENTRY POINT ====================

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Download cancelled by user.")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        sys.exit(1)
