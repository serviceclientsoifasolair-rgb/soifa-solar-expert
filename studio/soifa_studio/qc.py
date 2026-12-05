"""Contrôle qualité automatique d'un export vidéo. Usage : python3 -m soifa_studio.qc VIDEO.mp4 [--format 9x16]"""
import json, re, subprocess, sys
FORMATS = {'9x16': (1080, 1920), '16x9': (1920, 1080), '1x1': (1080, 1080), '4x5': (1080, 1350)}
def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)
def probe(f):
    r = json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', f]).stdout)
    v = next(s for s in r['streams'] if s['codec_type'] == 'video'); a = next((s for s in r['streams'] if s['codec_type'] == 'audio'), None)
    num, den = map(int, v['r_frame_rate'].split('/'))
    return {'largeur': v['width'], 'hauteur': v['height'], 'ips': round(num / den, 2), 'codec': v['codec_name'], 'pix_fmt': v.get('pix_fmt'),
            'duree': round(float(r['format']['duration']), 2), 'audio': bool(a), 'audio_codec': a and a['codec_name'], 'audio_hz': a and int(a['sample_rate'])}
def loudness(f):
    e = run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'loudnorm=print_format=json', '-f', 'null', '-']).stderr
    j = json.loads(e[e.rindex('{'):e.rindex('}') + 1]); return {'lufs': float(j['input_i']), 'crete_dbtp': float(j['input_tp'])}
def decode_ok(f):
    e = run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'null', '-']).stderr.strip(); return (e == ''), e[:300]
def black_and_freeze(f):
    e = run(['ffmpeg', '-hide_banner', '-i', f, '-vf', 'blackdetect=d=0.5:pix_th=0.06,freezedetect=n=0.001:d=3', '-an', '-f', 'null', '-']).stderr
    noirs = re.findall(r'black_start:([\d.]+) black_end:([\d.]+)', e); figes = re.findall(r'freeze_start: ([\d.]+)', e)
    return [(float(a), float(b)) for a, b in noirs], [float(x) for x in figes]
def planche(f, out, n=12):
    d = probe(f)['duree']; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf', f'fps={n}/{d},scale=270:-2,tile={min(n, 6)}x{(n + 5) // 6}', '-frames:v', '1', out], check=True)
def controle(f, fmt='9x16', cible_lufs=-16.0, planche_out=None):
    p = probe(f); ok, err = decode_ok(f); res = {'fichier': f, **p, 'decodage_complet': ok, 'erreurs': err, 'problemes': []}
    if fmt in FORMATS and (p['largeur'], p['hauteur']) != FORMATS[fmt]: res['problemes'].append(f"résolution {p['largeur']}x{p['hauteur']} ≠ {FORMATS[fmt]}")
    if p['ips'] not in (25, 30, 60): res['problemes'].append(f"cadence inhabituelle {p['ips']}")
    if p['pix_fmt'] != 'yuv420p': res['problemes'].append(f"pix_fmt {p['pix_fmt']} (yuv420p attendu pour les réseaux sociaux)")
    if not ok: res['problemes'].append('erreurs de décodage')
    if p['audio']:
        l = loudness(f); res.update(l)
        if abs(l['lufs'] - cible_lufs) > 1.0: res['problemes'].append(f"sonie {l['lufs']} LUFS (cible {cible_lufs})")
        if l['crete_dbtp'] > -1.0: res['problemes'].append(f"crête {l['crete_dbtp']} dBTP > -1")
    else: res['problemes'].append("pas de piste audio")
    noirs, figes = black_and_freeze(f); res['passages_noirs'] = noirs; res['images_figees_3s'] = figes
    if [n for n in noirs if n[0] > .5]: res['problemes'].append(f'passages noirs : {noirs}')
    if planche_out: planche(f, planche_out); res['planche'] = planche_out
    res['verdict'] = 'OK' if not res['problemes'] else 'À CORRIGER'
    return res
if __name__ == '__main__':
    fmt = sys.argv[sys.argv.index('--format') + 1] if '--format' in sys.argv else '9x16'
    print(json.dumps(controle(sys.argv[1], fmt, planche_out=sys.argv[1].rsplit('.', 1)[0] + '_planche.png'), ensure_ascii=False, indent=2))
