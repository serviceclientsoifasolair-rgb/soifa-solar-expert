#!/bin/bash
# Assemble vidéo + mix, exporte les MP3 et copie dans livraison/
cd "$(dirname "$0")"; L=../../livraison/deux_maisons_trois_kits; mkdir -p $L
ffmpeg -v error -y -i parts/video_muette.mp4 -i audio/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest $L/VIDEO_DEUX_MAISONS_TROIS_KITS_FINAL.mp4
ffmpeg -v error -y -i audio/voix.wav -c:a libmp3lame -b:a 192k $L/VOIX_OFF_DEUX_MAISONS_TROIS_KITS.mp3
ffmpeg -v error -y -i audio/musique.wav -c:a libmp3lame -b:a 192k $L/MUSIQUE_DEUX_MAISONS_TROIS_KITS.mp3
ls -la $L
