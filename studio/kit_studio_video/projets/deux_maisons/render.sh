#!/bin/bash
# Rendu en 4 parties parallèles puis assemblage
cd "$(dirname "$0")"
T=$(python3 -c "import film;print(film.TOTAL)")
P=$(python3 -c "print(round($T/4,3))")
for k in 0 1 2 3; do a=$(python3 -c "print(round($k*$P,3))"); b=$(python3 -c "print(round(($k+1)*$P,3) if $k<3 else $T)"); python3 film.py parts/p$k.mp4 $a $b & done
wait
printf "file 'p0.mp4'\nfile 'p1.mp4'\nfile 'p2.mp4'\nfile 'p3.mp4'\n" > parts/list.txt
ffmpeg -v error -y -f concat -safe 0 -i parts/list.txt -c copy parts/video_muette.mp4 && echo OK
