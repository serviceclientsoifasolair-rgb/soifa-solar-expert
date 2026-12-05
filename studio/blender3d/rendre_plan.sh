#!/bin/bash
# Rendu d'un plan Blender en 4 processus parallèles puis encodage. Usage : ./rendre_plan.sh hero 120 720x1280 20 sortie.mp4
S=$1; N=$2; RES=$3; SPL=$4; OUT=$5; D=$(mktemp -d); Q=$(( (N+3)/4 ))
for k in 0 1 2 3; do a=$((k*Q+1)); b=$(( (k+1)*Q < N ? (k+1)*Q : N )); OMP_NUM_THREADS=1 python3 scenes.py $S $D --n $N --frames $a-$b --samples $SPL --res $RES > $D/log$k.txt 2>&1 & done
wait
ffmpeg -v error -y -framerate 30 -i $D/f%04d.png -vf "scale=1080:1920:flags=lanczos,unsharp=5:5:0.5" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p $OUT && echo OK $OUT
