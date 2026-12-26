# voice cut of the train video (22 Dec): pauses stay natural (up to .42 s), soft 4 ms fade at each cut. First 5 s stay as sent, .1 s in front.
import soundfile as sf,numpy as np,json
a,sr=sf.read('../raw.wav',dtype='float32')
w=int(.01*sr);e=np.array([np.sqrt((a[i:i+w]**2).mean()) for i in range(0,len(a)-w,w)]);q=e<.0125
out=[np.zeros(int(.1*sr),np.float32)];i=0;pos=0;n=len(q);cuts=[]
while i<n:
    if q[i]:
        j=i
        while j<n and q[j]:j+=1
        d=(j-i)*.01;keep=min(d,.42)
        if d>keep+.005 and i*.01>=5:
            c=int((i*.01+keep/2)*sr);r=int((j*.01-keep/2)*sr);f=int(.004*sr)
            if j>=n:c=min(len(a),int((i*.01+.25)*sr));r=len(a)
            s=a[pos:c].copy();s[-f:]*=np.linspace(1,0,f);out.append(s);cuts.append((c/sr,r/sr));pos=r
        i=j
    else:i+=1
t=a[pos:].copy();
if len(t):t[:int(.004*sr)]*=np.linspace(0,1,int(.004*sr))[:len(t)]
out.append(t);o=np.concatenate(out);sf.write('../voice_train.wav',o,sr);print('raw',len(a)/sr,'new',round(len(o)/sr,2),'cuts',len(cuts),'total cut',round(sum(r-c for c,r in cuts),2))
json.dump(cuts,open('cuts_train.json','w'))
