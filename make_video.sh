#!/bin/bash
# Assemble the 8 scenes into the 60 s vertical pilot and make the still sheet.
# Run from the repository root.
set -e
mkdir -p segments
for i in 1 2 3 4 5 6 7 8; do
  ffmpeg -v error -y -loop 1 -i scenes/scene-$i.png \
    -vf "zoompan=z='min(zoom+0.00031,1.07)':d=225:s=1080x1920:fps=30,format=yuv420p" \
    -c:v libx264 -preset medium -crf 20 -t 7.5 segments/seg-$i.mp4
done
printf "file 'seg-1.mp4'\nfile 'seg-2.mp4'\nfile 'seg-3.mp4'\nfile 'seg-4.mp4'\nfile 'seg-5.mp4'\nfile 'seg-6.mp4'\nfile 'seg-7.mp4'\nfile 'seg-8.mp4'\n" > segments/list.txt
ffmpeg -v error -y -f concat -safe 0 -i segments/list.txt -i audio.wav \
  -c:v libx264 -preset medium -crf 20 -c:a aac -b:a 128k -movflags +faststart -t 60 video.mp4
# Sheet of 8 stills, exactly as the kit specifies:
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 video.mp4)
for i in 1 2 3 4 5 6 7 8; do
  T=$(awk -v D="$D" -v i="$i" 'BEGIN { printf "%.3f", D*(2*i-1)/16 }')
  ffmpeg -v error -y -ss "$T" -i video.mp4 -frames:v 1 \
    -vf "scale=248:441:force_original_aspect_ratio=decrease,pad=248:441:(ow-iw)/2:(oh-ih)/2:black" still-$i.png
done
ffmpeg -v error -y -i still-%d.png -vf "tile=4x2:padding=4:color=black" -frames:v 1 -q:v 3 keyframes.jpg
rm -f still-*.png
echo "video.mp4 + keyframes.jpg written"
