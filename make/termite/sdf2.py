import numpy as np,json,struct
src=open('sdf.py').read()
from scipy.ndimage import gaussian_filter,zoom,map_coordinates
from skimage.measure import marching_cubes
import fast_simplification as fs
rng=np.random.default_rng(9)
def grid(b,H):
    A=[np.arange(l,h,H) for l,h in b];return A,np.meshgrid(*A,indexing='ij',sparse=True)
def noise(A,H,sc):
    n=[int(np.ceil(len(a)*H/s))+3 for a,s in zip(A,sc)];g=gaussian_filter(rng.standard_normal(n),.6);g/=g.std();P=np.meshgrid(*[np.arange(len(a))*H/s+.5 for a,s in zip(A,sc)],indexing='ij');return map_coordinates(g,P,order=3,mode='nearest')
def mc(F,A,H,tri):
    F=np.pad(F.astype(np.float32),1,constant_values=1.);v,f,_,_=marching_cubes(F,0.);o=np.array([a[0] for a in A]);v=(v-1)*H+o
    v,f=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_reduction=max(0,1-tri/len(f)),agg=4);fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);N=np.zeros_like(v)
    for k in range(3):np.add.at(N,f[:,k],fn)
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;s=lambda p:map_coordinates(F[1:-1,1:-1,1:-1],((p-o)/H).T,order=1,mode='nearest')
    if np.median(s(v+N*H)-s(v-N*H))<0:N=-N;f=f[:,::-1]
    return v,N,f
out={}
# fungus comb: folded sponge
A,(x,y,z)=grid([(-1.15,1.15),(-.15,.95),(-1.15,1.15)],.02)
n=noise(A,.02,(.4,.4,.4));k=9.;X=x*k+n*.9;Y=y*k*.62+n*.7;Z=z*k+n*.8
gy=np.sin(X)*np.cos(Y)+np.sin(Y)*np.cos(Z)+np.sin(Z)*np.cos(X);e=(np.sqrt((x/1.02)**2+(z/1.02)**2+(np.maximum(y,0)/.80)**2)-1)*.8+.03*n
F=np.maximum(np.maximum((abs(gy)-.52)/k*1.1,e),-y-.02);v,N,f=mc(F,A,.02,42000)
r=np.sqrt(v[:,0]**2+v[:,2]**2);d=np.clip((np.sqrt((v[:,0]/1.02)**2+(v[:,2]/1.02)**2+(np.maximum(v[:,1],0)/.8)**2)-.45)/.5,0,1)
col=np.array([.62,.44,.27])*(.45+.65*d)[:,None];out['comb']=(v,N,col,f)
o=np.where((d>.80)&(N[:,1]>.05)&(v[:,1]>.1))[0];rng.shuffle(o);S=[]
for i in o:
    if all(np.sum((v[i]-v[j])**2)>.055**2 for j in S):S.append(i)
    if len(S)>=420:break
nod=np.concatenate([v[S],N[S]],1).round(3).tolist();print('nodules',len(nod))
# wall with a hole, termite = 1 unit
A,(x,y,z)=grid([(-8,8),(-11,11),(-3.2,.9)],.085);n1=noise(A,.085,(2.2,3.6,2.2));n2=noise(A,.085,(.7,1.0,.7));n3=noise(A,.085,(.28,.30,.28))
s=z-.30*n1-.11*n2-.05*n3-.32*np.cos(x*.75);a=np.arctan2(y,x);R=1.75+.22*np.sin(a*3+.6)+.13*np.sin(a*5+2)+.12*n2;h=(np.sqrt(x*x+y*y)-R)*.8
hol=np.maximum(s,-h);F=np.maximum(hol,-(z+2.9));cav=(np.sqrt((x/5.5)**2+(y/6)**2+((z+2.6)/1.5)**2)-1)*1.5+.1*n2;F=np.maximum(F,-cav)
v,N,f=mc(F,A,.085,52000);rr=np.sqrt(v[:,0]**2+v[:,1]**2);ins=(v[:,2]<-.35)&(rr<6);c=np.ones((len(v),3));c[ins]=[.58,.46,.40];e=np.exp(-((rr-1.9)/.35)**2)*(v[:,2]>-1.2);c*=(1+.35*e)[:,None];out['wall']=(v,N,c,f)
H=1
def pack(items,path,extra):
    B=b'';HD={'_':extra}
    for n,(v,N,c,f) in items.items():
        lo=v.min(0);sz=(v.max(0)-lo);q=np.round((v-lo)/sz*65535).astype(np.uint16);nn=np.round(N*127).astype(np.int8);cc=np.round(np.clip(c/1.4,0,1)*255).astype(np.uint8);I=f.astype(np.uint32)
        HD[n]=dict(o=len(B),n=len(v),i=int(I.size),lo=lo.tolist(),sz=sz.tolist());B+=np.concatenate([q,q[:,:1]*0],1).astype(np.uint16).tobytes()+np.concatenate([nn,nn[:,:1]*0],1).tobytes()+np.concatenate([cc,cc[:,:1]*0],1).tobytes()+I.tobytes();print(n,len(v),len(I)//1 if I.ndim==1 else len(I))
    h=json.dumps(HD).encode();h+=b' '*((4-len(h)%4)%4);open(path,'wb').write(struct.pack('<I',len(h))+h+B);print(path,len(B)/1e6)
b=open('/home/claude/sn/mound.bin','rb').read();L=struct.unpack('<I',b[:4])[0];HD=json.loads(b[4:4+L]);D=b[4+L:]
for k,(o,nv,ni) in HD.items():
    a=np.frombuffer(D,np.float32,nv*9,o).reshape(-1,9);I=np.frombuffer(D,np.uint32,ni,o+nv*36).reshape(-1,3);out[k]=(a[:,:3],a[:,3:6],a[:,6:],I)
pack(out,'/home/claude/sn/mound2.bin',dict(nod=nod))
