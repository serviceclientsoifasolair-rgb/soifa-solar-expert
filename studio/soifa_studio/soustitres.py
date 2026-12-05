"""Sous-titres : découpage ≤ 34 caractères calé sur la durée réelle de chaque phrase → SRT et VTT.
Entrée : liste [(debut_s, duree_s, texte_affiche)] (le timing vient des fichiers de voix, comme VOT dans film.py).
La transcription automatique d'une vidéo existante passe par Speko audio.transcribe (API, coût à valider) :
les modèles Whisper ne sont pas téléchargeables dans cet environnement (hôtes bloqués)."""
MAXC = 34
def decouper(phrases, maxc=MAXC):
    out = []
    for st, du, s in phrases:
        parts, cur = [], ''
        for w in s.split(' '):
            if len(cur) + 1 + len(w) > maxc and cur: parts.append(cur); cur = w
            else: cur = (cur + ' ' + w).strip()
            if cur.endswith(('.', '?', '!', '…', ',', ':')) and len(cur) > 14: parts.append(cur); cur = ''
        if cur: parts.append(cur)
        tot = sum(len(p) + 4 for p in parts); x = st
        for p in parts: d = du * (len(p) + 4) / tot; out.append((x, x + d, p)); x += d
    return out
def _tc(t, sep):
    h, r = divmod(t, 3600); m, s = divmod(r, 60); return f'{int(h):02d}:{int(m):02d}:{int(s):02d}{sep}{int(round((s % 1) * 1000)) % 1000:03d}'
def srt(cues): return '\n'.join(f'{i}\n{_tc(a, ",")} --> {_tc(b, ",")}\n{t}\n' for i, (a, b, t) in enumerate(cues, 1))
def vtt(cues): return 'WEBVTT\n\n' + '\n'.join(f'{_tc(a, ".")} --> {_tc(b, ".")}\n{t}\n' for a, b, t in cues)
def ecrire(phrases, base):
    c = decouper(phrases); open(base + '.srt', 'w').write(srt(c)); open(base + '.vtt', 'w').write(vtt(c)); return c
