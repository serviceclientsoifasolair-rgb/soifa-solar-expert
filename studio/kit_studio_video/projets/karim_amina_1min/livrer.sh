#!/bin/bash
# Assemble vidéo + mix, exporte les MP3 et copie dans livraison/
cd "$(dirname "$0")"; L=../../livraison/karim_amina_1min; mkdir -p $L
ffmpeg -v error -y -i parts/video_muette.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest $L/VIDEO_KARIM_AMINA_1MIN_FINAL.mp4
ffmpeg -v error -y -i audio/voix.wav -c:a libmp3lame -b:a 192k $L/VOIX_OFF_KARIM_AMINA_1MIN.mp3
ffmpeg -v error -y -i audio/musique.wav -c:a libmp3lame -b:a 192k $L/MUSIQUE_KARIM_AMINA_1MIN.mp3
ls -la $L
