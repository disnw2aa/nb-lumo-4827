"""Original New Year tune for the cake Short (made by code, 2026-12-30). python3 music.py voice.wav sfx_mix.wav out.wav
120 bpm, C major pentatonic hook: marimba + plucked bass + soft kick, clap, shaker. Starts after the hook, stops when the cake sinks, comes back big at twelve."""
import sys,numpy as np,soundfile as sf
voice,mixf,out=sys.argv[1:4];v,sr=sf.read(voice,dtype='float32');v=v if v.ndim==1 else v.mean(1);x,_=sf.read(mixf,dtype='float32');N=len(x);r=np.random.default_rng(5)
B=.5;f=lambda m:440*2**((m-69)/12);tt=lambda d:np.arange(int(d*sr))/sr
def add(L,t,y,g):
    i=int(t*sr)
    if i<0 or i>=N:return
    n=min(len(y),N-i);L[i:i+n]+=y[:n]*g
def mar(m,d=.9):t=tt(d);w=f(m);return (np.sin(2*np.pi*w*t)*np.exp(-t*7)+.35*np.sin(2*np.pi*w*4*t)*np.exp(-t*22)+.12*np.sin(2*np.pi*w*9.2*t)*np.exp(-t*50))*np.minimum(1,t/.002)
def bell(m,d=1.2):t=tt(d);w=f(m);return (np.sin(2*np.pi*w*t+1.6*np.exp(-t*6)*np.sin(2*np.pi*w*3.01*t))*np.exp(-t*4.2))*np.minimum(1,t/.002)
def bas(m,d=.42):t=tt(d);w=f(m);return (np.sin(2*np.pi*w*t)+.45*np.sin(4*np.pi*w*t)+.2*np.sin(6*np.pi*w*t))*np.exp(-t*4)*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.03)
def chd(ms,d=.22):
    t=tt(d);return sum((2*((f(m)*t+k*.3)%1)-1) for k,m in enumerate(ms))*np.exp(-t*13)*np.minimum(1,t/.003)
kick=(lambda t:np.sin(2*np.pi*(52*t+9*(1-np.exp(-t*28))))*np.exp(-t*11))(tt(.35))
def nz(d,k,hp):
    y=r.standard_normal(int(d*sr));S=np.fft.rfft(y);q=np.fft.rfftfreq(len(y),1/sr);S*=(q>hp[0])*(q<hp[1]);y=np.fft.irfft(S,len(y));return y/np.abs(y).max()*np.exp(-tt(d)[:len(y)]*k)
clap=nz(.2,24,(900,7000));shk=nz(.07,60,(6000,14000))
CH=[(48,[60,64,67]),(45,[57,60,64]),(41,[57,60,65]),(43,[59,62,67])]            # C Am F G
H1=[(0,76),(.75,79),(1.5,81),(2,79),(3,76),(3.5,74), (4,72),(4.75,76),(5.5,76),(6,74),(7,72), (8,77),(8.75,81),(9.5,84),(10,81),(11,79),(11.5,77), (12,79),(12.75,83),(13.5,86),(14,83),(15,79)]
def tune(L,t0,t1,full=1.,big=0):
    n=int((t1-t0)/B)
    for b in range(n):
        t=t0+b*B;c=CH[(b//4)%4]
        add(L,t,kick,.9*full);add(L,t+B/2,chd(c[1]),.075)
        if b%2:add(L,t,clap,.30*full)
        for k in range(4):add(L,t+k*B/4,shk,(.10,.05,.13,.05)[k]*full)
        for q,m in((0,0),(.5,12),(.75,7)) :add(L,t+q*B,bas(c[0]+m if q!=.75 or b%2 else c[0]),.34)
    for bar in range(0,n,16):
        for q,m in H1:
            if t0+(bar+q)*B<t1-.1:
                add(L,t0+(bar+q)*B,mar(m),.42)
                if big:add(L,t0+(bar+q)*B,bell(m+12),.20);add(L,t0+(bar+q)*B+.003,mar(m-12),.2)
M=np.zeros(N,np.float32)
A=np.zeros(N,np.float32);tune(A,12.85,54.35,.55);e=np.ones(N);T=np.arange(N)/sr;A*=np.interp(T,[12.8,13.6,53.9,54.45],[0,1,1,0]);M+=A
# it sinks: only a low slow pulse
P=np.zeros(N,np.float32)
for k in range(14):add(P,54.9+k*1.0,bas(36,.9),.5);add(P,55.4+k*1.0,mar([63,62,60,62][k%4]),.16)
P*=np.interp(T,[54.9,55.2,67.8,68.5],[0,1,1,0]);M+=P
C=np.zeros(N,np.float32)
for b in range(8):
    c=CH[b%4]
    for k in range(8):add(C,68.55+b*2+k*.25,mar(c[1][[0,1,2,1][k%4]]+12*(k>3)),.22)
    add(C,68.55+b*2,bas(c[0],1.6),.25)
C*=np.interp(T,[68.5,69.2,84.3,85.9],[0,1,1,.0]);M+=C
# rise into twelve
u=tt(2.2);R=nz(2.2,0,(500,9000))*(u/2.2)**2;add(M,86.06,R,.25)
D=np.zeros(N,np.float32);tune(D,88.26,116.2,1.,1);D*=np.interp(T,[88.2,88.27,115.2,116.6],[0,1,1,0]);M+=D
# level: a fixed distance under the voice, a little up in pauses, bigger at twelve
H=int(.02*sr);K=-(-N//H);rms=lambda y:np.sqrt((np.pad(y,(0,K*H-N)).reshape(K,H)**2).mean(1)+1e-12);vv=np.zeros(N,np.float32);vv[:min(N,len(v))]=v[:N]
V=rms(vv);lvl=np.sqrt((V[V>V.max()*.1]**2).mean());w=np.lib.stride_tricks.sliding_window_view(np.pad(V,12,mode='edge'),25,axis=0).max(1);speak=(w>lvl*.15).astype(float);k=np.ones(15)/15
S=np.convolve(np.pad(speak,7,mode='edge'),k,'valid');tk=np.arange(K)*.02;base=np.interp(tk,[88.2,88.3,90.0,90.6],[1,1.5,1.5,1]);g=(.15*S+.26*(1-S))*base
Mr=np.sqrt((M[M!=0]**2).mean());M=M/Mr*lvl*np.interp(np.arange(N),np.arange(K)*H+H/2,g);M=np.tanh(M/(.6*lvl))*(.6*lvl)
fx=np.abs(x-vv)>1e-4;en=np.convolve(rms(np.where(fx,x-vv,0)),np.ones(9)/9,'same');du=np.where(en>1e-4,.45,1.);du=np.convolve(np.pad(du,7,mode='edge'),k,'valid');M*=np.interp(np.arange(N),np.arange(K)*H+H/2,du)
M[:int(5.6*sr)]=0
# soft entry from 5.6 s: the hook melody alone
lim=np.maximum(.985,np.abs(x));M=np.clip(M,-lim-x,lim-x);o=x+M;sf.write(out,o.astype(np.float32),sr)
q=rms(M);print('music/voice while speaking %.1f%%, pauses %.1f%%, at twelve %.1f%%, peak %.2f, first 5.6 s silent %s'%(100*np.sqrt((q[(S>.9)&(q>1e-5)]**2).mean())/lvl,100*np.sqrt((q[(S<.1)&(q>1e-5)]**2).mean())/lvl,100*q[(tk>88.3)&(tk<90)].mean()/lvl,np.abs(o).max(),not M[:int(5.6*sr)].any()))
