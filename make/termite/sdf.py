import numpy as np,json,struct
from scipy.ndimage import gaussian_filter,zoom,map_coordinates
from skimage.measure import marching_cubes
import fast_simplification as fs
H=.0135;X=np.arange(-2.3,2.3001,H);Y=np.arange(-1.62,2.12,H);Z=np.arange(-1.0,1.0001,H)
x,y,z=np.meshgrid(X,Y,Z,indexing='ij',sparse=True)
rng=np.random.default_rng(5)
def noise(sc):
    n=[int(np.ceil(len(a)*H/s))+3 for a,s in zip((X,Y,Z),sc)];g=gaussian_filter(rng.standard_normal(n),.6);g/=g.std();q=zoom(g,[len(a)/(m-2.)*1. for a,m in zip((X,Y,Z),n)],order=3)
    return q[:len(X),:len(Y),:len(Z)].astype(np.float32) if all(s>=len(a) for s,a in zip(q.shape,(X,Y,Z))) else np.pad(q,[(0,max(0,len(a)-s)) for s,a in zip(q.shape,(X,Y,Z))],mode='edge')[:len(X),:len(Y),:len(Z)].astype(np.float32)
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b*(1-h)+a*h-k*h*(1-h)
def cone(a,b,ra,rb,fl=1.,ang=0.):
    a=np.array(a);b=np.array(b);d=b-a;px,py,pz=x-a[0],y-a[1],z-a[2];t=np.clip((px*d[0]+py*d[1]+pz*d[2])/(d@d),0,1);qx,qy,qz=px-t*d[0],py-t*d[1],pz-t*d[2]
    if fl!=1:   # fin: longer in the radial direction
        c,s=np.cos(ang),np.sin(ang);u=(qx*c+qz*s)/fl;v=-qx*s+qz*c;qx,qz=u,v
    return np.sqrt(qx*qx+qy*qy+qz*qz)-(ra+(rb-ra)*t)
PIL=[(0,0,1.90,.27,.085),(-.33,0,1.42,.21,.06),(.35,0,1.22,.21,.06),(-.66,.04,.80,.18,.055),(.68,-.03,.66,.18,.05),(.10,.34,1.50,.20,.06),(-.26,.36,1.05,.19,.055),(.44,.36,.86,.18,.055),(-.02,.62,.72,.18,.05),(-.52,.42,.55,.17,.05),(.14,-.34,1.36,.20,.06),(-.30,-.36,.98,.19,.055),(.46,-.36,.92,.18,.05),(.02,-.62,.62,.18,.05),(-.58,-.38,.60,.17,.05),(.72,.34,.42,.16,.05)]
m=None
for i,(cx,cz,h,r0,r1) in enumerate(PIL):
    a=np.arctan2(cz,cx) if (cx or cz) else .4;R=np.hypot(cx,cz);d=cone((cx,-.12,cz),(cx*.62+.02*np.sin(i*2.3),h-r1,cz*.62),r0,r1,1.35 if i else 1.12,a);m=d if m is None else smin(m,d,.075)
base=(np.sqrt((x/1.12)**2+(z/1.0)**2)-(.80-1.05*np.clip(y,0,.75)))*.62;base=np.maximum(base,-y-.15);m=smin(m,base,.10)
n1=noise((.16,.42,.16));n2=noise((.07,.13,.07));n3=noise((.032,.04,.032))
m=m+.020*n1+.0095*n2+.0045*n3
gr=y+.018*noise((.5,3,.5))+.004*n3
sol=smin(m,gr,.06)
# hollow inside
ch=cone((0,-.35,0),(.0,1.62,0),.150,.060)+.012*n2;c=ch
for i,(cx,cz,h,r0,r1) in enumerate(PIL[1:]):
    if h<.5:continue
    d=cone((cx*.86,.06,cz*.86),(cx*.62,h-.20,cz*.62),.052,.030)+.006*n2;c=np.minimum(c,d)
    for q in(.12,.45,.78):
        yy=.06+(h-.26)*q;k=.86-.24*q;c=np.minimum(c,cone((cx*k,yy,cz*k),(0,yy-.05,0),.026,.030)+.004*n2)
nest=(np.sqrt((x/.66)**2+((y+.66)/.40)**2+(z/.60)**2)-1)*.40+.012*n2;c=smin(c,nest,.05)
CH=[(-1.12,-.52,.20,.12),(1.10,-.46,.19,.12),(-1.28,-.98,.21,.13),(1.30,-.94,.22,.13),(-.72,-1.30,.20,.11),(.78,-1.28,.21,.12),(1.78,-.62,.16,.10),(-1.80,-.72,.17,.10)]
for cx,cy,a,b in CH:c=np.minimum(c,(np.sqrt(((x-cx)/a)**2+((y-cy)/b)**2+(z/a)**2)-1)*b+.006*n2)
roy=(np.sqrt((x/.24)**2+((y+1.30)/.105)**2+(z/.2)**2)-1)*.105;c=np.minimum(c,roy)
TU=[((-.6,-.62),(-1.0,-.54)),((.6,-.6),(1.0,-.48)),((-1.2,-.6),(-1.28,-.88)),((1.18,-.54),(1.28,-.84)),((-1.1,-1.06),(-.85,-1.24)),((1.14,-1.02),(.92,-1.22)),((-.55,-1.31),(-.2,-1.30)),((.6,-1.30),(.2,-1.30)),((0,-1.02),(0,-1.24)),((1.28,-.48),(1.66,-.58)),((-1.3,-.55),(-1.68,-.68)),((-1.16,-.42),(-1.36,-.02)),((1.16,-.36),(1.42,-.02)),((1.8,-.54),(1.95,.02)),((-1.84,-.63),(-2.02,.02))]
for (a,b),(p,q) in TU:c=np.minimum(c,cone((a,b,0),(p,q,0),.036,.032)+.005*n2)
body=np.maximum(sol,-c)
def grab(F,tri,name,cols):
    F=np.pad(F.astype(np.float32),1,constant_values=1.);v,f,n,_=marching_cubes(F,0.);v=(v-1)*H+np.array([X[0],Y[0],Z[0]]);f=f[:,::-1] if 0 else f
    r=max(0,1-tri/len(f));v,f=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_reduction=r,agg=4)
    a=v[f[:,1]]-v[f[:,0]];b=v[f[:,2]]-v[f[:,0]];fn=np.cross(a,b);N=np.zeros_like(v)
    for k in range(3):np.add.at(N,f[:,k],fn)
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
    # outside must point to growing F
    s=lambda G,p:map_coordinates(G,((p-np.array([X[0],Y[0],Z[0]]))/H).T,order=1,mode='nearest')
    g=s(F[1:-1,1:-1,1:-1],v+N*.02)-s(F[1:-1,1:-1,1:-1],v-N*.02)
    if np.median(g)<0:N=-N;f=f[:,::-1]
    col=cols(v,N,s);print(name,len(v),len(f),v.min(0).round(2),v.max(0).round(2));return np.concatenate([v,N,col],1).astype(np.float32),f.astype(np.uint32)
W=np.array
def cols(v,N,s):
    o=np.ones((len(v),3));inner=s(np.minimum(c,9.).astype(np.float32),v);out=s(sol.astype(np.float32),v)
    cut=(abs(v[:,2])<.012)&(abs(N[:,2])>.8);ins=(inner<.02)&~cut&(out<-.02)
    o[:]=W([.93,.93,.93]);o[ins]=W([.80,.62,.52]);o[cut]=W([1.12,1.0,.92])
    d=np.clip(-out/.9,0,1);o[cut]*=(1-.30*d[cut])[:,None]
    # crust: a darker, harder skin line along the edge of the cut
    e=np.clip((inner-.0)/.030,0,1);o[cut]*=(.66+.34*e[cut])[:,None];e2=np.clip(-out/.03,0,1);o[cut]*=(.72+.28*e2[cut])[:,None]
    u=(out>-.02)&~cut;low=np.clip(1-v[:,1]/.25,0,1);o[u]*=(1-.16*low[u])[:,None];return o
P=[]
P.append(('full',)+grab(np.maximum(m,-y-.10),46000,'full',cols))
back=np.maximum(body,z);P.append(('cut',)+grab(back,90000,'cut',cols))
fr=np.maximum(np.maximum(np.maximum(m,-c),-z),-y-.03);P.append(('front',)+grab(fr,36000,'front',cols))
B=b'';HD={}
for n,D,I in P:HD[n]=[len(B),len(D),I.size];B+=D.tobytes()+I.tobytes()
h=json.dumps(HD).encode();h+=b' '*((4-len(h)%4)%4);open('/home/claude/sn/mound.bin','wb').write(struct.pack('<I',len(h))+h+B);print(len(B)/1e6)
