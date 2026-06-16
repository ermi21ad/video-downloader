#!/bin/bash

echo "📱 ANDROID 12+ GALLERY FIX"
echo "==========================="

# Your video location (works on Android 12+)
VIDEO_DIR="$HOME/storage/shared/Pictures/DownloadedVideos"

# Check if video exists
if [ ! -d "$VIDEO_DIR" ] || [ -z "$(ls -A $VIDEO_DIR 2>/dev/null)" ]; then
    echo "❌ No videos found in $VIDEO_DIR"
    exit 1
fi

echo "📹 Found videos in Pictures/DownloadedVideos"
echo ""

# Method 1: Remove and recreate .nomedia (forces rescan)
echo "📸 Method 1: Resetting media scanner..."
touch "$VIDEO_DIR/.nomedia"
sleep 2
rm "$VIDEO_DIR/.nomedia"
sleep 1

# Method 2: Scan with termux-media-scan
echo "📸 Method 2: Scanning media files..."
termux-media-scan "$VIDEO_DIR"/*.mp4 2>/dev/null
sleep 1

# Method 3: Copy to DCIM (Camera folder - always works)
echo "📸 Method 3: Copying to DCIM..."
mkdir -p "$HOME/storage/shared/DCIM/DownloadedVideos"
cp "$VIDEO_DIR"/*.mp4 "$HOME/storage/shared/DCIM/DownloadedVideos/"
termux-media-scan "$HOME/storage/shared/DCIM/DownloadedVideos"/*.mp4 2>/dev/null

# Method 4: Copy to Movies folder
echo "📸 Method 4: Copying to Movies..."
mkdir -p "$HOME/storage/shared/Movies/DownloadedVideos"
cp "$VIDEO_DIR"/*.mp4 "$HOME/storage/shared/Movies/DownloadedVideos/"
termux-media-scan "$HOME/storage/shared/Movies/DownloadedVideos"/*.mp4 2>/dev/null

echo ""
echo "✅ ALL METHODS COMPLETED!"
echo ""
echo "📱 NOW CHECK YOUR GALLERY:"
echo "   1. CLOSE Gallery app (swipe it away)"
echo "   2. REOPEN Gallery app"
echo "   3. Look for 'DownloadedVideos' album"
echo "   4. Check 'All Videos' or 'Recent'"
echo ""
echo "📂 Video locations accessible on Android 12+:"
echo "   • ~/storage/shared/Pictures/DownloadedVideos/"
echo "   • ~/storage/shared/DCIM/DownloadedVideos/"
echo "   • ~/storage/shared/Movies/DownloadedVideos/"
echo ""
echo "💡 If still not visible:"
echo "   - Wait 30 seconds (Android scans in background)"
echo "   - Restart your phone"
echo "   - Use the video player's 'Save' button when opening"
