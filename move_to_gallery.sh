#!/bin/bash

VIDEO_DIR="$HOME/video-downloader/downloads"
GALLERY_DIR="$HOME/storage/shared/Pictures/DownloadedVideos"

# Create gallery folder
mkdir -p "$GALLERY_DIR"

echo "📹 Moving videos to Gallery..."
echo "================================"

# Count files
count=$(ls -1 "$VIDEO_DIR"/*.mp4 2>/dev/null | wc -l)

if [ "$count" -eq 0 ]; then
    echo "❌ No videos found in downloads folder"
    exit 1
fi

echo "📦 Found $count video(s)"

# Move each video
for video in "$VIDEO_DIR"/*.mp4; do
    filename=$(basename "$video")
    echo "📤 Moving: $filename"
    mv "$video" "$GALLERY_DIR/"
done

echo "✅ All videos moved to Gallery!"
echo "📁 Location: Internal Storage/Pictures/DownloadedVideos/"
echo ""
echo "📱 Open your Gallery app to view them"

# List moved files
echo ""
echo "📋 Moved files:"
ls -lh "$GALLERY_DIR"/*.mp4
