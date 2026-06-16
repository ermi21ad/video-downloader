# 🎬 Universal Video Downloader API

A powerful video downloader that runs as a local web server on Termux (Android) or any system with Python. Download videos from **1000+ websites** including YouTube, Facebook, Instagram, TikTok, Twitter, Vimeo, and more!

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.8+-green)
![Platform](https://img.shields.io/badge/platform-Android%20%7C%20Linux%20%7C%20macOS-lightgrey)
![License](https://img.shields.io/badge/license-MIT-orange)

---

## ✨ Features

- 🌐 **Supports 1000+ Sites** - YouTube, Facebook, Instagram, TikTok, Twitter, Vimeo, and more
- 📱 **Android 12+ Compatible** - Works seamlessly with Android's storage restrictions
- 🎨 **Beautiful Web Interface** - Clean, responsive UI accessible from any browser
- 📥 **Chrome Download Manager** - Videos save directly through Chrome's download manager
- 🎵 **Audio Extraction** - Download MP3 audio from any video
- 📊 **Download History** - Track all your downloads
- 🚀 **Quick Test Links** - Test with sample videos instantly
- 📱 **Mobile-Friendly** - Optimized for phone browsers
- 🔒 **Local Server** - Runs on your device, no data sent to external servers

---

## 📋 Supported Sites

| Category | Platforms |
|----------|-----------|
| **Video Platforms** | YouTube, Vimeo, Dailymotion, TikTok, Vine |
| **Social Media** | Facebook, Instagram, Twitter/X, Reddit, Tumblr |
| **Live Streaming** | Twitch, YouTube Live, Facebook Live |
| **Audio Platforms** | SoundCloud, Bandcamp, Mixcloud |
| **News & Education** | BBC, CNN, TED Talks, Udemy, Coursera |
| **And 1000+ more!** | Full list: [yt-dlp Supported Sites](https://github.com/yt-dlp/yt-dlp/blob/master/supportedsites.md) |

---

## 📱 Demo

![Interface Screenshot](https://via.placeholder.com/800x400.png?text=Video+Downloader+API+Interface)

---

## 🛠️ Installation

### Prerequisites

- **Termux** (for Android) or **Python 3.8+** (for other platforms)
- Internet connection
- ~200MB free storage space

### Step 1: Install Dependencies

#### On Termux (Android):
```bash
pkg update && pkg upgrade
pkg install python ffmpeg
pip install flask flask-cors yt-dlp
