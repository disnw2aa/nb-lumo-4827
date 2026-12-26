"""Synthesized reel sound effects (same set as the wind turbine and Moon reels).
usage: python3 sfx.py voice.wav cues.json events.py out.wav
cues.json = [[planned_time, actual_time], ...]; events.py calls put(t, sound, level) / bed(a, b, cutoff, level) / rain(a, b, level) in planned time.
Then: ffmpeg -i out.wav -ar 48000 -b:a 320k out.mp3   (never loudnorm or another automatic loudness tool: the voice keeps the volume of the recording)
Only ONE sound plays at a time: when a new one starts, the one before it fades out. The first 5 seconds have the voice alone (OPENING).
Levels .08-.3 only set the sounds against each other (a softer one stays a little softer). Every sound is brought up until it can be heard, always
under the voice: at most 15% of the voice while it speaks, 30% in pauses. The result is measured again; a sound that a phone could not play loud enough is named."""
import sys, json, numpy as np, soundfile as sf
voice, cuef, events, out = sys.argv[1:5]
v, sr = sf.read(voice, dtype='float32')
if v.ndim > 1: v = v.mean(1)
cues = json.load(open(cuef))
T = lambda p: float(np.interp(p, [c[0] for c in cues], [c[1] for c in cues]))
N = max(len(v), int(cues[-1][1]*sr)); fx = np.zeros(N, np.float32); SOUNDS = []; rng = np.random.default_rng(4)
tt=lambda d: np.arange(int(d*sr))/sr
def lp(x,f):  # one-pole low-pass, f may vary
    a=np.exp(-2*np.pi*np.broadcast_to(f,x.shape)/sr); y=np.empty_like(x); z=0.0
    for i in range(len(x)): z=(1-a[i])*x[i]+a[i]*z; y[i]=z
    return y
noise=lambda d: rng.standard_normal(int(d*sr)).astype(np.float32)
def norm(x): return x/(np.abs(x).max()+1e-9)
def put(p,x,level):
    i=int(T(p)*sr); n=min(len(x),N-i)
    if n>0: SOUNDS.append((i,(norm(x)[:n]*level).astype(np.float32)))
def whoosh(d=.45,f0=300,f1=3500): t=tt(d); n=noise(d); f=f0+(f1-f0)*np.sin(np.pi*t/d); return (lp(n,f)-lp(n,f*.25))*np.sin(np.pi*t/d)**2
def pop(): t=tt(.12); return np.sin(2*np.pi*(380+900*t/.12)*t)*np.exp(-t*30)
body=lambda x,k=2.5: np.tanh(k*x/(np.abs(x).max()+1e-9))   # gives a deep sound tones that a phone speaker can play
def thud(d=.5,f=75): t=tt(d); return body(np.sin(2*np.pi*f*t*(1-.3*t))*np.exp(-t*9)+lp(noise(d),700)*np.exp(-t*18)*2)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*16)
def clunk(): t=tt(.25); return (np.sin(2*np.pi*210*t)+.6*np.sin(2*np.pi*537*t)+.4*np.sin(2*np.pi*1240*t))*np.exp(-t*22)
def click(): t=tt(.05); return np.sin(2*np.pi*1900*t)*np.exp(-t*110)
def chime(notes=(784,988,1175,1568)):
    out=np.zeros(int(1.6*sr),np.float32)
    for k,f in enumerate(notes):
        t=tt(1.6-k*.12); i=int(k*.12*sr); out[i:i+len(t)]+=np.sin(2*np.pi*f*t)*np.exp(-t*4)
    return out
def crash(): 
    d=1.1; t=tt(d); x=lp(noise(d),2500)*np.exp(-t*4)+thud(d,55)*.6
    for s in rng.random(14)*.7: i=int(s*sr); c=clunk(); x[i:i+len(c)]+=c[:len(x)-i]*.3
    return x
def motor(d,f0,f1): t=tt(d); ph=2*np.pi*np.cumsum(f0+(f1-f0)*t/d)/sr; e=np.minimum(1,np.minimum(t/.15,(d-t)/.2)); return (np.sign(np.sin(ph))*.3+np.sin(ph*2.01)*.5+np.sin(ph*.5))*e*(1+.25*np.sin(2*np.pi*23*t))
def creak(): d=.9; t=tt(d); ph=2*np.pi*np.cumsum(160+90*np.sin(2*np.pi*3*t))/sr; return np.tanh(3*np.sin(ph))*(np.sin(2*np.pi*31*t)>.3)*np.sin(np.pi*t/d)
def thunder():
    d=2.6; t=tt(d); crack=noise(d)*np.exp(-t*16); roll=lp(lp(noise(d),130),130); roll=norm(roll)*np.exp(-t*1.4)*(1+.5*np.sin(2*np.pi*3.3*t))
    return crack*.5+body(roll,3)*.8+norm(lp(noise(d),520))*np.exp(-t*2)*.6
def zap(d): t=tt(d); g=(lp(noise(d),60)>0.02).astype(np.float32); return np.sign(np.sin(2*np.pi*110*t))*(noise(d)*.5+.5)*g*np.minimum(1,(d-t)/.3)
def chirp():
    t=tt(.1); c=np.sin(2*np.pi*(3200+1400*np.sin(np.pi*t/.1))*t)*np.sin(np.pi*t/.1); gap=np.zeros(int(.07*sr)); return np.concatenate([c,gap,c,gap,c])
def horn(): t=tt(.22); b=(np.sign(np.sin(2*np.pi*415*t))+np.sign(np.sin(2*np.pi*523*t)))*np.minimum(1,(.22-t)/.03); return np.concatenate([b,np.zeros(int(.08*sr)),b])
def bed(a,b,f,level,wob=.3):
    d=T(b)-T(a); t=tt(d); x=norm(lp(noise(d),f))*(1+wob*np.sin(2*np.pi*.23*t))*np.minimum(1,np.minimum(t/.8,(d-t)/.8)); i=int(T(a)*sr); n=min(len(x),N-i); SOUNDS.append((i,(x[:n]*level).astype(np.float32)))
def rain(a,b,level):
    d=T(b)-T(a); t=tt(d); n=noise(d); x=norm(n-lp(n,1800))*np.minimum(1,np.minimum(t/1.2,(d-t)/1.2)); i=int(T(a)*sr); m=min(len(x),N-i); SOUNDS.append((i,(x[:m]*level).astype(np.float32)))
exec(open(events).read())
vv = np.zeros(N, np.float32); vv[:len(v)] = v   # the voice exactly as it is: same volume, never changed
OPENING = False   # True only when the user asks for sounds in the first 5 seconds
PLACED = []
def one_at_a_time(fx):
    # a sound written straight into fx (such as a pour of the events file) counts as a sound too
    on = np.flatnonzero(np.abs(fx) > 1e-6)
    if len(on):
        cut = np.flatnonzero(np.diff(on) > .05*sr); a = on[np.r_[0, cut+1]]; b = on[np.r_[cut, len(on)-1]]+1
        SOUNDS.extend((int(i), fx[i:j].copy()) for i, j in zip(a, b))
    L = []
    for i, x in sorted(SOUNDS, key=lambda q: q[0]):
        if not OPENING and i < 5*sr: print(f"left out: a sound at {i/sr:.2f} s (first 5 seconds = voice only)"); continue
        if L and i-L[-1][0] < .03*sr:   # two at the same moment: the stronger one stays
            if np.abs(x).max() > np.abs(L[-1][1]).max(): L[-1] = (i, x)
            continue
        L.append((i, x))
    out = np.zeros(N, np.float32); f = int(.06*sr); PLACED.clear()
    for k, (i, x) in enumerate(L):
        n = min(len(x), N-i); y = x[:n].copy()
        if k+1 < len(L) and i+n > L[k+1][0]:
            n = L[k+1][0]-i; y = y[:n]; m = min(f, n); y[n-m:] *= np.linspace(1, 0, m)
        out[i:i+n] = y; PLACED.append((i, i+n))
    print(f"{len(L)} sounds, {60*len(L)/(N/sr):.0f} a minute"+(" : TOO MANY, take out what is not needed (at most about 8 a minute)" if len(L)/(N/sr) > .142 else ""))
    return out
fx = one_at_a_time(fx)*np.abs(v).max()/.85
# The voice always wins: every effect is turned down by itself to a fixed distance under the voice around it. The voice is never changed.
UNDER, GAP, START = 16.5, 10.5, 26.1   # dB below the voice: while it speaks (15%) / in its pauses (30%) / in the first 5 s, only with OPENING (5%)
def under_voice(fx, vv):
    H = int(.02*sr); K = -(-N//H); db = lambda d: 10**(-d/20)
    rms = lambda x: np.sqrt((np.pad(x, (0, K*H-N)).reshape(K, H)**2).mean(1)+1e-12)
    wide = lambda e, n, f: f(np.lib.stride_tricks.sliding_window_view(np.pad(e, n, mode="edge"), 2*n+1), axis=1)
    V = rms(vv); level = np.sqrt((V[V > V.max()*.1]**2).mean())
    near = wide(V, 10, np.max); speak = near > level*.12   # the real voice within 0.2 s, so quiet words count at their own volume
    first = np.arange(K)*.02 < 5; ref = np.where(speak, near, level)
    lim = ref*np.where(first, db(START), np.where(speak, db(UNDER), db(GAP)))
    parts = (("first 5 seconds", first, START), ("while speaking", speak & ~first, UNDER), ("in pauses", ~speak & ~first, GAP))
    F = rms(fx); top = max([np.abs(fx[a:b]).max() for a, b in PLACED] or [1])   # bring every sound up to where it can be heard
    for a, b in PLACED:
        ka, kb = a//H, min(K, -(-b//H)); m = int(F[ka:kb].argmax())+ka; soft = max(.7, (np.abs(fx[a:b]).max()/top)**.35)
        fx[a:b] *= min(12, lim[m]*soft/max(F[m], 1e-6))
    for _ in range(6):   # lower, measure again, lower what is still too loud
        F = rms(fx); over = F > np.maximum(lim*1.005, 2e-6)
        if not over.any(): break
        g = np.minimum(1, lim*.99/wide(F, 2, np.max)); g = wide(wide(g, 7, np.min), 6, np.mean)   # smooth, and never above the limit
        fx = fx*np.interp(np.arange(N), np.arange(K)*H+H/2, g)
    F = rms(fx); over = F > np.maximum(lim*1.005, 2e-6)
    print("effects under the voice, loudest moment: "+", ".join(f"{n} {100*(F/ref)[m].max():.1f}% (limit {100*db(d):.0f}%)" for n, m, d in parts if m.any()))
    hp = fx-lp(fx, 250)   # what a phone speaker can play
    P = rms(hp); weak = []
    for a, b in PLACED:
        ka, kb = a//H, min(K, -(-b//H)); q = float((P/ref)[ka:kb].max())
        if q < .06: weak.append(f"{a/sr:.1f} s ({100*q:.0f}%)")
    print("every sound can be heard" if not weak else "too soft to hear on a phone: "+", ".join(weak)+" -> move it into a pause, choose a brighter sound, or leave it out")
    if over.any(): sys.exit(f"effects too loud for the voice at {np.argmax(over)*.02:.2f} s")
    return fx
fx = under_voice(fx, vv)
mix = vv+fx
while np.abs(mix).max() > max(.99, np.abs(vv).max()+1e-4): fx = fx*.7; mix = vv+fx   # if it gets too loud the effects go down, never the voice
sf.write(out, mix, sr)
