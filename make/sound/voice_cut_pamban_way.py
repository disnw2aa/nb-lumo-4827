"""python3 cut_pamban.py raw.wav out.wav : the Pamban bridge cut (22 Dec 2026). Pause over .44 s -> .24 s, .2-.44 s -> .13 s, 5 ms fades. First 5 s untouched, .1 s gap in front, volume never changed."""
import sys,subprocess,re,numpy as np,soundfile as sf
src,dst=sys.argv[1:3];a,sr=sf.read(src,dtype='float32');a=a if a.ndim==1 else a.mean(1);L=len(a)/sr
o=subprocess.run(['ffmpeg','-hide_banner','-i',src,'-af','silencedetect=noise=-38dB:d=0.2','-f','null','-'],capture_output=True,text=True).stderr
S=[max(0,float(x)) for x in re.findall(r'silence_start: ([\-\d.]+)',o)];E=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',o)]
if len(E)<len(S):E.append(L)
f=int(.005*sr);out=[np.zeros(int(.1*sr),np.float32)];p=0;k=0;st=[]
for x,y in zip(S,E):
    d=y-x
    if x<5:continue
    end=y>=L-.05;keep=min(d,.25 if end else .24 if d>.44 else .13);q=a[int(p*sr):int((x+keep*.6)*sr)].copy()
    if k:q[:f]*=np.linspace(0,1,f)
    q[-f:]*=np.linspace(1,0,f);out.append(q);p=y-keep*.4;k+=1;st.append(d)
    if end:p=L
t=a[int(p*sr):].copy()
if len(t)>2*f:
    if k:t[:f]*=np.linspace(0,1,f)
    out.append(t)
b=np.concatenate(out);sf.write(dst,b,sr,subtype='PCM_24');print(f'raw {L:.2f} -> {len(b)/sr:.2f} s, {k} pauses cut, longest {max(st or [0]):.2f} s, first cut after {next((x for x in S if x>=5),0):.2f} s')
