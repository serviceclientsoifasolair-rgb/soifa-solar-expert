"""Chaîne audio officielle (voix → -16 LUFS, musique → -22, effets → -24, ducking, limiteur, final -16 LUFS / -1,5 dBTP).
Usage : python3 -m soifa_studio.audio mix MUSIQUE.wav VOIX.wav EFFETS.wav OUT.wav"""
import subprocess, sys
VOIX = 'highpass=f=75,equalizer=f=3000:t=q:w=1:g=-2,equalizer=f=9500:t=q:w=1:g=-2,deesser=i=0.3,acompressor=threshold=-20dB:ratio=2:attack=8:release=120'
def norm(src, out, lufs, tp=-2.0, extra=''):
    af = (extra + ',' if extra else '') + f'loudnorm=I={lufs}:TP={tp}:LRA=11'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', af, '-ar', '48000', out], check=True); return out
def voix(src, out): return norm(src, out, -16, -2, VOIX)
def couper_silences(src, out):
    f = 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.08,areverse,apad=pad_dur=0.06'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', f, '-ar', '48000', out], check=True); return out
def mix(musique, voix_, effets, out, duree=None):
    fc = ('[1:a]asplit=2[v1][v2];[0:a][v1]sidechaincompress=threshold=0.04:ratio=6:attack=25:release=350[md];'
          '[md][v2][2:a]amix=inputs=3:normalize=0:duration=longest,alimiter=limit=0.8:level=false,loudnorm=I=-16:TP=-1.5:LRA=11'
          + (f',atrim=0:{duree}' if duree else '') + '[out]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', musique, '-i', voix_, '-i', effets, '-filter_complex', fc, '-map', '[out]', '-ar', '48000', out], check=True); return out
if __name__ == '__main__':
    if sys.argv[1] == 'mix': mix(*sys.argv[2:6])
