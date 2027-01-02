"""Word times of a voice with TinyASR (Telegram, Apache 2.0): main tool since 2027-01-02. Whisper stays as the fallback.
   python3 tiny_words.py voice.wav words.json [--script script.txt] [--lang ta]      words.json = [[start, end, word], ...]
   in code:  W = words(path, script_text, lang)          raises TinyFail when it does not work or has a big gap: then use the old tool
             A = fit(W, script_words)                    the known script words with their times and a sureness 0..1
The voice is cut at the pauses into pieces of about 14 s (with a whole voice at once it skipped lines); the script is given as a hint."""
import gzip, hashlib, json, os, re, subprocess, sys, tempfile, time, urllib.request
import numpy as np
HOME = os.path.expanduser(os.environ.get('TINYASR_HOME', '~/.cache/tinyasr')); SR = 16000
STORE = 'https://raw.githubusercontent.com/disnw2aa/nb-lumo-4827/HEAD/make/stt/'; SRC = 'https://github.com/dkaraush/tinyasr'; PIN = '82df8aaa266baacd80f54f80459028dd24e55b31'
PACK = {'ta': 'ta-te-kn-ml'}
EARLY = (.155, .135)
SUM = {'asr': 'f00f25e36f8c93b2fa5dc013551082da6084efc23154eab9f60aaf35500659e4', 'vad': 'f6f4407b41e05e277e7f5cfd9b9ae957b1dfe763c6076a934734c0b448e09b31', 'exe': 'b394c664d00f9d4e5f9e04faf2d4a6f7ca5f85bf387f984f9ea8cabaef1eb9b7'}     # only these exact files are used
class TinyFail(Exception): pass

def _get(url, to):
    t = to + '.part'; urllib.request.urlretrieve(url, t); os.replace(t, to)
def _same(f, k): return os.path.exists(f) and hashlib.sha256(open(f, 'rb').read()).hexdigest() == SUM[k]
def setup(lang='ta'):
    """program, language model and voice detector: kept in ~/.cache/tinyasr, loaded once"""
    if lang not in PACK: raise TinyFail(f'no TinyASR model kept for {lang}')
    if os.environ.get('STT') == 'whisper': raise TinyFail('switched off with STT=whisper')
    os.makedirs(HOME, exist_ok=True); P = {k: f'{HOME}/{v}' for k, v in dict(exe='tinyasr_cli', asr=PACK[lang] + '.tzf', vad='silero_vad.onnx').items()}
    try:
        for k, n in (('asr', PACK[lang] + '.tzf.gz'), ('vad', 'silero_vad.onnx.gz')):
            if not os.path.exists(P[k]):
                g = f'{HOME}/{n}'
                try: _get(STORE + n, g)
                except Exception: _get(f'https://raw.githubusercontent.com/dkaraush/tinyasr/{PIN}/models/{n}', g)
                with open(P[k] + '.part', 'wb') as f: f.write(gzip.open(g).read())
                if not _same(P[k] + '.part', k): raise TinyFail('the downloaded model is not the right file')
                os.replace(P[k] + '.part', P[k]); os.remove(g)
        ok = lambda: os.path.exists(P['exe']) and subprocess.run([P['exe'], '--ok'], capture_output=True).returncode == 0
        if not ok():
            try:
                _get(STORE + 'tinyasr_cli', P['exe'])
                if _same(P['exe'], 'exe'): os.chmod(P['exe'], 0o755)
                else: os.remove(P['exe'])
            except Exception: pass
        if not ok():                                  # other computer: build it once (needs cargo and gcc)
            d = tempfile.mkdtemp(); R = lambda *a, **k: subprocess.run(a, check=True, capture_output=True, **k)
            R('git', 'init', '-q', d); R('git', '-C', d, 'fetch', '-q', '--depth', '1', '--filter=blob:limit=1m', SRC, PIN); R('git', '-C', d, 'sparse-checkout', 'set', 'src', 'include'); R('git', '-C', d, 'checkout', '-q', 'FETCH_HEAD')
            R('cargo', 'build', '--release', '--features', 'c-api', cwd=d); _get(STORE + 'tinyasr_cli.c', d + '/cli.c'); R('gcc', '-O2', '-I' + d + '/include', d + '/cli.c', d + '/target/release/libtinyasr.a', '-lpthread', '-ldl', '-lm', '-o', P['exe'])
        if not ok(): raise TinyFail('the program does not start')
    except TinyFail: raise
    except Exception as e: raise TinyFail(f'setup: {e}')
    return P

def load(path): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], check=True, capture_output=True).stdout, np.float32)
def pauses(a, least=.10):
    """(start, end) of every silence"""
    n = max(0, (len(a) - 320) // 80); c = np.concatenate([[0], np.cumsum(a.astype(np.float64) ** 2)]); i = np.arange(n) * 80; e = np.sqrt((c[i + 320] - c[i]) / 320)
    th = max(.004, min(.02, np.percentile(e, 90) * .09)) if n else .02; q = np.concatenate([[0], (e < th).astype(int), [0]]); d = np.diff(q)
    return [(s * 80 / SR + .01, z * 80 / SR + .01) for s, z in zip(np.where(d == 1)[0], np.where(d == -1)[0]) if (z - s) * 80 / SR >= least]

def words(path, script=None, lang='ta', piece=14, quiet=False):
    try: return _words(path, script, lang, piece, quiet)
    except TinyFail: raise
    except Exception as e: raise TinyFail(f'{type(e).__name__}: {e}')
def _words(path, script, lang, piece, quiet):
    P = setup(lang); a = load(path); T = len(a) / SR; G = pauses(a); t0 = time.time()
    if T < .5: raise TinyFail('the voice is empty')
    cuts = [0.]
    for s, e in G:
        if (s + e) / 2 - cuts[-1] >= piece: cuts.append((s + e) / 2)
        elif T - cuts[-1] < piece: break
    while True:                                       # no pause for a long time: cut at the quietest place
        k = next((i for i, (x, y) in enumerate(zip(cuts, cuts[1:] + [T])) if y - x > 2.2 * piece), None)
        if k is None: break
        x = int((cuts[k] + piece * .7) * SR); y = int((cuts[k] + piece * 1.3) * SR); en = [np.abs(a[i:i + 1600]).mean() for i in range(x, y, 800)]; cuts.insert(k + 1, (x + int(np.argmin(en)) * 800 + 800) / SR)
    if len(cuts) > 1 and T - cuts[-1] < 1.5: cuts.pop()
    cuts.append(T); W = []
    with tempfile.TemporaryDirectory() as d:
        job = []
        for i, (x, y) in enumerate(zip(cuts, cuts[1:])):
            pad = np.zeros(int(.3 * SR), np.float32); np.concatenate([pad, a[int(x * SR):int(y * SR)], pad]).tofile(f'{d}/{i}.f32'); h = ''
            if script:                                # the part of the script that is spoken about here
                L = len(script); m = max(350, int(.04 * L)); h = script[max(0, int(L * x / T) - m):int(L * y / T) + m]
            open(f'{d}/{i}.txt', 'w', encoding='utf-8').write(h); job.append(f'{d}/{i}')
        r = subprocess.run([P['exe'], P['asr'], P['vad'], lang, str(os.cpu_count() or 2), *job], capture_output=True, text=True, timeout=120 + 2 * T)
        if r.returncode: raise TinyFail('run: ' + (r.stdout + r.stderr)[-200:])
        for l in r.stdout.splitlines():
            n, js = l.split(' ', 1); x = cuts[int(n)] - .3
            for w in json.loads(js):
                t = re.sub(r"[.,]?'+$", '', w['text'].strip())
                if re.search(r'\w', t): W.append([round(min(T, max(0, w['start'] + x)), 2), round(min(T, max(0, w['end'] + x)), 2), t])
    W.sort(key=lambda w: w[0])
    if not W: raise TinyFail('no words found')
    # TinyASR marks every word a little early, by the same amount with every voice tested (0.14-0.17 s, 3 voices): put it right,
    # then let words begin and end where the voice does
    W = [[min(T, s + EARLY[0]), min(T, max(e + EARLY[1], s + EARLY[0] + .04)), t] for s, e, t in W]; last = 0.
    for k, w in enumerate(W):
        for s, e in G:
            if s - .05 <= w[0] < e and e < w[1]: w[0] = e                              # starts in a pause: where the voice begins
            elif e <= w[0] < e + .12 and last <= s + .1 and w[1] > e + .05: w[0] = e   # just after a pause: the same
            if w[0] < s < w[1] <= e + .05: w[1] = s
        if k and W[k - 1][1] > w[0]: W[k - 1][1] = max(W[k - 1][0] + .02, w[0])
        last = w[1]
    for k, w in enumerate(W):                         # a very short word gets the voice right after it
        y = min([W[k + 1][0] if k + 1 < len(W) else T] + [s for s, e in G if s > w[1] - .02][:1])
        if w[1] - w[0] < .15 and 0 < y - w[1] < .6: w[1] = y
    W = [[round(float(s), 2), round(float(max(e, s + .02)), 2), t] for s, e, t in W]
    # big gap: voice without any word for longer than 2.5 s
    mid = np.array([0.] + [t for w in W for t in (w[0], w[1])] + [T]); big = []
    for x, y in zip(mid, mid[1:]):
        voice = (y - x) - sum(max(0, min(e, y) - max(s, x)) for s, e in G)
        if voice > 2.5: big.append((round(float(x), 1), round(float(y), 1)))
    if big: raise TinyFail(f'big gap, no words at {big[:5]}')
    if not quiet: print(f'TinyASR: {len(W)} words, {len(cuts) - 1} pieces, {time.time() - t0:.0f} s for {T:.0f} s of voice', flush=True)
    return W

# ── the known script on the heard words ──
_ROM = dict(zip('கஙசஞடணதநபமயரலவழளறனஜஷஸஹ', 'k n s n t n t n p m y r l v l l r n s s s h'.split()))
_VOW = dict(zip('அஆஇஈஉஊஎஏஐஒஓஔ', 'a a i i u u e e a o o a'.split())); _SIG = {'\u0bbe': 'a', '\u0bbf': 'i', '\u0bc0': 'i', '\u0bc1': 'u', '\u0bc2': 'u', '\u0bc6': 'e', '\u0bc7': 'e', '\u0bc8': 'a', '\u0bca': 'o', '\u0bcb': 'o', '\u0bcc': 'a', '\u0bcd': ''}
_NUM = {1: 'ஒன்னு', 2: 'ரெண்டு', 3: 'மூணு', 4: 'நாலு', 5: 'அஞ்சு', 6: 'ஆறு', 7: 'ஏழு', 8: 'எட்டு', 9: 'ஒம்போது', 10: 'பத்து', 11: 'பதினொன்னு', 12: 'பன்னெண்டு', 13: 'பதிமூணு', 14: 'பதினாலு', 15: 'பதினஞ்சு', 16: 'பதினாறு', 17: 'பதினேழு', 18: 'பதினெட்டு', 19: 'பத்தொம்பது', 20: 'இருபது', 30: 'முப்பது', 40: 'நாப்பது', 50: 'அம்பது', 60: 'அறுபது', 70: 'எழுபது', 80: 'எம்பது', 90: 'தொண்ணூறு', 100: 'நூறு', 1000: 'ஆயிரம்'}
def _say(n):
    if n in _NUM: return _NUM[n]
    if n < 100: return _NUM[n // 10 * 10] + _NUM[n % 10]
    if n < 1000: return (_say(n // 100) if n >= 200 else '') + _NUM[100] + (_say(n % 100) if n % 100 else '')
    if n < 100000: return (_say(n // 1000) if n >= 2000 else '') + _NUM[1000] + (_say(n % 1000) if n % 1000 else '')
    return ''.join(_say(int(c)) if c != '0' else 'பூஜ்யம்' for c in str(n))
def sound(w):
    """rough sound of a Tamil or English word in a few letters, so that gap and கேப் meet"""
    w = re.sub(r'\d[\d,]*', lambda m: _say(int(m.group().replace(',', ''))) if int(m.group().replace(',', '') or 0) else 'பூஜ்யம்', w.lower()); o = ''
    for i, c in enumerate(w):
        if c in _ROM: o += _ROM[c] + ('' if i + 1 < len(w) and w[i + 1] in _SIG else 'a')
        elif c in _SIG: o += _SIG[c]
        elif c in _VOW: o += _VOW[c]
        elif 'a' <= c <= 'z': o += {'g': 'k', 'c': 'k', 'q': 'k', 'j': 's', 'z': 's', 'x': 'ks', 'd': 't', 'b': 'p', 'f': 'p', 'w': 'v'}.get(c, c)
    return re.sub(r'(.)\1+', r'\1', o) or '?'
def fit(W, script_words):
    """[(start, end, sureness)] for every script word; start None where nothing near it was heard"""
    A = [(c, i) for i, w in enumerate(script_words) for c in sound(w)]; B = []
    for s, e, w in W:
        q = sound(w); B += [(c, s + (e - s) * k / len(q), s + (e - s) * (k + 1) / len(q), k == 0, k == len(q) - 1) for k, c in enumerate(q)]
    n, m = len(A), len(B); ac = np.array([ord(a[0]) for a in A]); bc = np.array([ord(b[0]) for b in B]); band = max(400, int(.06 * m) + 100)
    vow = np.isin(bc, [ord(c) for c in 'aeiou']); S = np.full((n + 1, m + 1), -1e6, np.float32); S[0] = -.55 * np.arange(m + 1); D = np.zeros((n + 1, m + 1), np.int8); D[0] = 2; idx = np.arange(m + 1)
    for i in range(1, n + 1):
        va = chr(ac[i - 1]) in 'aeiou'; eq = np.where(bc == ac[i - 1], .7 if va else 1.2, np.where(vow & va, -.1, -.9)); dg = S[i - 1, :-1] + eq; up = S[i - 1] - .55
        b = up.copy(); b[1:] = np.maximum(dg, up[1:]); lf = np.maximum.accumulate(b + .55 * idx) - .55 * idx; S[i] = lf
        D[i] = np.where(lf > b + 1e-4, 2, 1); D[i, 1:][(lf[1:] <= b[1:] + 1e-4) & (dg >= up[1:])] = 0
    hit = [None] * n; i, j = n, m
    while i > 0 and j > 0:
        d = D[i, j]
        if d == 0:
            if ac[i - 1] == bc[j - 1]: hit[i - 1] = j - 1
            i -= 1; j -= 1
        elif d == 1: i -= 1
        else: j -= 1
    sure = [False] * n; k = 0                          # a letter counts as heard only inside a row of 4 or more that fit: single letters fit anywhere
    while k < n:
        if hit[k] is None: k += 1; continue
        q = k + 1
        while q < n and hit[q] is not None and hit[q] == hit[q - 1] + 1: q += 1
        if q - k >= 4: sure[k:q] = [True] * (q - k)
        k = q
    R = []; g = {}
    for k, (c, w) in enumerate(A): g.setdefault(w, []).append(k)
    ks = [k for k in range(n) if hit[k] is not None]
    if not ks: raise TinyFail('voice and script do not match')
    ts = [B[hit[k]][1] for k in ks]; te = [B[hit[k]][2] for k in ks]
    for w in range(len(script_words)):
        K = g[w]; h = [k for k in K if hit[k] is not None]; sr = sum(sure[k] for k in K) / len(K)
        if not h: R.append((None, None, 0.)); continue
        s = B[hit[h[0]]][1] - .055 * (h[0] - K[0]); e = B[hit[h[-1]]][2] + .055 * (K[-1] - h[-1]); R.append((s, e, sr))
    return R
def heard(R):
    """share of the script that was heard, and the longest run of script words that was not"""
    run = best = 0
    for r in R: run = 0 if r[2] >= .34 else run + 1; best = max(best, run)
    return float(np.mean([r[2] for r in R])), best

def timed(path, script_words, lang='ta', least=.6, longest=9, quiet=False):
    """(start, end, sureness) of every word of the known script. TinyFail when too little of the script, or a long piece of it, was not heard"""
    W = words(path, ' '.join(script_words), lang, quiet=quiet); R = fit(W, script_words); h, run = heard(R)
    if h < least or run > longest: x = TinyFail(f'heard only {h:.0%} of the script, longest missing piece {run} words'); x.heard = h; raise x
    if not quiet and run > 3: print(f'CHECK: {run} script words in a row were not heard', flush=True)
    R = [None if r[0] is None else [r[0], r[1], r[2]] for r in R]; i = 0; end = max(w[1] for w in W)
    while i < len(R):                                 # a few words not heard: share the time between their neighbours
        if R[i]: i += 1; continue
        j = i
        while j < len(R) and not R[j]: j += 1
        x = R[i - 1][1] if i else 0.; y = R[j][0] if j < len(R) else end; L = np.cumsum([0] + [len(sound(w)) for w in script_words[i:j]]); y = max(y, x + .05 * (j - i))
        for k in range(i, j): R[k] = [x + (y - x) * L[k - i] / L[-1], x + (y - x) * L[k - i + 1] / L[-1], 0.]
        i = j
    for a, b in zip(R, R[1:]):
        if b[0] < a[0] + .02: b[0] = a[0] + .02
        if a[1] > b[0]: a[1] = b[0]
    for a in R: a[1] = max(a[1], a[0] + .02)
    if not quiet: print(f'TinyASR: {h:.0%} of the script heard, longest missing piece {run} words', flush=True)
    return [(round(float(a), 3), round(float(b), 3), round(float(c), 3)) for a, b, c in R]

if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(); p.add_argument('voice'); p.add_argument('out'); p.add_argument('--script'); p.add_argument('--lang', default='ta'); a = p.parse_args()
    try: W = words(a.voice, open(a.script, encoding='utf-8').read() if a.script else None, a.lang)
    except TinyFail as e: print('TinyASR FAILED:', e); sys.exit(1)
    json.dump(W, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False)
