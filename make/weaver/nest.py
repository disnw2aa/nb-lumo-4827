import numpy as np;from glb import *;from skimage.measure import marching_cubes
R=np.random.default_rng(4)
def rc(p,a,b,r0,r1):
    a=np.array(a,float);b=np.array(b,float);ba=b-a;t=np.clip(((p-a)@ba)/(ba@ba),0,1);return np.linalg.norm(p-a-t[...,None]*ba,axis=-1)-(r0+(r1-r0)*t)
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def outer(p):
    d=rc(p,(0,2.0,0),(0,.95,0),.035,.10);d=smin(d,rc(p,(0,.95,0),(0,.12,0),.10,.40),.10)
    d=smin(d,rc(p,(-.18,.02,0),(-.23,-.17,0),.37,.33),.10);d=smin(d,rc(p,(.17,.04,0),(.27,-.42,0),.34,.20),.10)
    return smin(d,rc(p,(.27,-.42,0),(.31,-1.75,0),.19,.165),.08)
def lip(p):return rc(p,(-.01,.02,0),(.01,-.7,0),.040,.055)-0
def wallp(p):
    # the little wall: a sheet across the whole width (z)
    q=p.copy();q[...,2]=0;return lip(q)
def inner(p):
    d=rc(p,(-.235,-.10,0),(-.24,-.17,0),.275,.265);d=smin(d,rc(p,(-.17,.12,0),(.14,.13,0),.245,.235),.08)
    e=smin(rc(p,(.17,.06,0),(.265,-.40,0),.255,.145),rc(p,(.265,-.40,0),(.313,-2.2,0),.138,.13),.06)
    return np.maximum(smin(d,e,.04),-wallp(p))
def helm(p): # half-built nest: dome
    return outer(p)
def grad(f,p,e=.004):
    g=np.stack([f(p+np.eye(3)[i]*e)-f(p-np.eye(3)[i]*e) for i in range(3)],-1);return g/np.maximum(1e-9,np.linalg.norm(g,axis=-1,keepdims=True))
def proj(f,p,o=0,n=3):
    for _ in range(n):p=p-grad(f,p)*(f(p)-o)[:,None]
    return p
def surf(f,lo,hi,h,keep=None,flip=False):
    X=[np.arange(l,u,h) for l,u in zip(lo,hi)];G=np.stack(np.meshgrid(*X,indexing='ij'),-1);D=f(G)
    v,t,_,_=marching_cubes(D,0);v=v*h+np.array(lo)
    if keep is not None:t=t[keep(v[t].mean(1))]
    n=grad(f,v)
    fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);bad=(fn*n[t[:,0]]).sum(1)<0;t[bad]=t[bad][:,::-1]
    if flip:n=-n;t=t[:,::-1]
    return v,t,n
G=['#cdb35c','#d9bf6a','#d0a858','#e3cc7c','#c4a24e','#cfaa52','#ae8f48','#ead795','#a89a4c','#c09a4e']
B=['#b08a4c','#c49d5a','#9a7740','#d2b06c','#8a6a3a','#bb9550','#a58348']
def fibres(f,v,t,N,L,W,off,pal,dirf,wob=.5,seg=9,loose=.05,sgn=1,lift=.010):
    a=np.linalg.norm(np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]),axis=1);i=R.choice(len(t),N,p=a/a.sum());u=R.random((N,2));m=u.sum(1)>1;u[m]=1-u[m]
    p=v[t[i,0]]+u[:,:1]*(v[t[i,1]]-v[t[i,0]])+u[:,1:]*(v[t[i,2]]-v[t[i,0]])
    ln=L*R.uniform(.5,1.5,N);ds=ln/seg;bend=R.normal(0,wob,N)*2.2;ang=dirf(p)+0
    h=off+R.uniform(0,lift,N);lo=R.random(N)<loose
    P=[];Nn=[];ph=R.uniform(0,6.28,N)
    for s in range(seg+1):
        n=grad(f,p);up=np.array([0,1.,0]);e1=np.cross(up,n);e1/=np.maximum(1e-6,np.linalg.norm(e1,axis=1,keepdims=True));e2=np.cross(n,e1)
        k=s/seg;hh=h*np.sin(np.pi*np.clip(k*1.0,0.04,.96))**.5+.004*np.sin(ph+s*1.9)
        ex=np.where(lo,np.maximum(0,k-.55)**1.5*.32,0)
        P.append(p+n*sgn*(hh+ex)[:,None]);Nn.append(n*sgn)
        d=e1*np.cos(ang)[:,None]+e2*np.sin(ang)[:,None];p=p+d*ds[:,None];p=p-grad(f,p)*(f(p))[:,None];ang=ang+bend*ds
    P=np.stack(P,1);Nn=np.stack(Nn,1);tg=np.gradient(P,axis=1);tg/=np.maximum(1e-9,np.linalg.norm(tg,axis=2,keepdims=True));sd=np.cross(tg,Nn);sd/=np.maximum(1e-9,np.linalg.norm(sd,axis=2,keepdims=True))
    w=(W*R.uniform(.55,1.35,N))[:,None,None]*np.interp(np.linspace(0,1,seg+1),[0,.12,.8,1],[.45,1,.9,.12])[None,:,None]
    c=np.array([lin(q) for q in pal])[R.integers(0,len(pal),N)]*R.uniform(.72,1.22,(N,1));c=np.repeat(c[:,None],seg+1,1)*np.linspace(.9,1.08,seg+1)[None,:,None]
    # ridge in the middle: three points across
    V=np.stack([P-sd*w,P+sd*w],2);NN=np.stack([Nn-sd*.75,Nn+sd*.75],2);C=np.stack([c*.92,c*1.04],2)
    n0=N*(seg+1)*2;ix=np.arange(n0).reshape(N,seg+1,2);F=[]
    for j in(0,):
        a,b,cc,d=ix[:,:-1,j],ix[:,:-1,j+1],ix[:,1:,j],ix[:,1:,j+1];F+=[np.stack([a,cc,b],-1).reshape(-1,3),np.stack([b,cc,d],-1).reshape(-1,3)]
    return dict(v=V.reshape(-1,3),f=np.concatenate(F),n=NN.reshape(-1,3)/np.linalg.norm(NN.reshape(-1,3),axis=1,keepdims=True),c=C.reshape(-1,3),mid=None)
def dirs(p): # mostly round the nest, some criss-cross; along the stalk and tube they also run down
    N=len(p);r=R.random(N);a=np.where(r<.5,R.normal(0,.35,N),np.where(r<.78,R.normal(.9,.25,N),R.normal(-.9,.25,N)));dn=(p[:,1]>.55);a=np.where(dn&(R.random(N)<.65),-1.45+R.normal(0,.2,N),a);return a+np.where(R.random(N)<.5,np.pi,0)
def cutf(d,keep):
    c=d['v'][d['f']].mean(1);return {k:(d[k][keep(c)] if k=='f' else d[k]) for k in d if d[k] is not None}
def compact(d):
    u,i=np.unique(d['f'],return_inverse=True);return {k:(i.reshape(-1,3) if k=='f' else d[k][u]) for k in d if d[k] is not None}
def fcol(v,h):return np.repeat(lin(h)[None],len(v),0)
lo,hi=(-.7,-2.0,-.5),(.65,2.1,.5);op=lambda c:c[:,1]>-1.76
v,t,n=surf(outer,lo,hi,.045,op);base=dict(v=v-n*.012,f=t,n=n,c=fcol(v,'#8a6c30'))
# loose fringe at the mouth of the tube is made by fibres running down
full=fibres(outer,v,t,12500,.44,.0066,.003,G,dirs,seg=6,loose=.022)
s=v[t].mean(1);tb=t[s[:,1]<-1.45];fr=fibres(outer,v,tb,420,.30,.0075,.004,G,lambda p:np.full(len(p),-np.pi/2)+R.normal(0,.3,len(p)),loose=.4)
full=join([compact({k:x[k] for k in x if x[k] is not None}) for x in(full,fr)])
MOUTH=1;full=cutf(full,lambda c:(c[:,1]>-1.84)&~((c[:,1]<-1.70)&(np.hypot(c[:,0]-.31,c[:,2])<.135)))
vi,ti,ni=surf(inner,lo,hi,.036,lambda c:c[:,1]>-1.80,True);ib=dict(v=vi-ni*0+ni*-.006,f=ti,n=ni,c=fcol(vi,'#5a4420'))
inn=fibres(inner,vi,ti,5200,.32,.0068,.002,B,dirs,sgn=-1,seg=5)
back=lambda c:c[:,2]<0.0
parts=dict(nest_base=base,nest_fib=full,nest_in=ib,
 cut_base=compact(cutf(base,back)),cut_fib=compact(cutf(full,back)),cut_in=compact(cutf(ib,back)),cut_infib=compact(cutf(inn,back)))
far=fibres(outer,v,t,1300,.40,.017,.004,G,dirs,seg=5);fv,ft,fn=surf(outer,lo,hi,.06,op);parts['far']=join([dict(v=fv,f=ft,n=fn,c=fcol(fv,'#8a7636')),{k:far[k] for k in far if far[k] is not None}])
# half-built "helmet" with its strap
def lowe(c):return c[:,1]>-.02+.05*np.sin(np.arctan2(c[:,2],c[:,0])*5)
hv,ht,hn=surf(outer,lo,hi,.045,lowe);def_in=lambda p:np.maximum(smin(rc(p,(-.2,.0,0),(.17,.0,0),.31,.29),rc(p,(0,.1,0),(0,.6,0),.30,.04),.08),-9)
iv,it,in_=surf(def_in,lo,hi,.03,lambda c:c[:,1]>.0,True)
hf=fibres(outer,hv,ht,7600,.42,.0066,.003,G+['#7f9a40','#93aa50'],dirs,seg=6,loose=.03);hf=cutf(hf,lambda c:c[:,1]>-.075+.03*np.sin(c[:,0]*40+c[:,2]*31));hi_=fibres(def_in,iv,it,2200,.25,.0075,.002,B,dirs,sgn=-1)
def strap(p):
    d=1e9
    A=[np.array([0,.02-.50*np.cos(a)*1.1,.375*np.sin(a)]) for a in np.linspace(-np.pi/2,np.pi/2,11)]
    for a,b in zip(A,A[1:]):
        q=rc(p,a,b,.030,.030);d=q if np.isscalar(d) else smin(d,q,.02)
    return d
sv,st,sn=surf(strap,(-.15,-.65,-.5),(.15,.15,.5),.022);sf=fibres(strap,sv,st,650,.2,.007,.003,G,lambda p:np.where(R.random(len(p))<.7,R.normal(0,.35,len(p)),1.2),loose=.05)
cl=lambda d:{k:d[k] for k in d if d[k] is not None}
# ── one nest that can be woven strip by strip: every strip has a time (key) 0..2
def ringf(p):
    A=[np.array([0,.02+(.84 if np.cos(a)>0 else .42)*np.cos(a),.372*np.sin(a)]) for a in np.linspace(0,2*np.pi,33)];d=None
    for a,b in zip(A,A[1:]):
        q=rc(p,a,b,.030,.030);d=q if d is None else smin(d,q,.02)
    return d
def key(c):
    x,y=c[:,0],c[:,1];k=.30+.70*np.clip((np.abs(x)-.0)/.52,0,1);k=np.where(y>.86,.02+.10*(2.05-y)/1.2,k)
    lim=-.02+.05*np.sin(np.arctan2(c[:,2],x)*5);lo_=1.02+.5*np.clip((lim-y)/.48,0,1);lo_=np.where(y<-.5,1.52+.46*np.clip((-.5-y)/1.35,0,1),lo_)
    return np.where(y<lim,lo_,k)
def rkey(c):return .125+.165*np.clip((.86-c[:,1])/1.28,0,1)
P_=[]
def addk(d,k):d=cl(d);P_.append((d,k))
def cen(d):return d['v'][d['f']].mean(1)
def fkey(d,N,seg,fn,jit=.03):  # one key for a whole strip
    nv=(seg+1)*2;c=d['v'].reshape(N,nv,3)[:,nv//2-1];k=fn(c)+R.uniform(0,jit,N);fi=d['f'][:,0]//nv;return k[fi]
N1=9000;b1=fibres(outer,v,t,N1,.42,.0068,.003,G+['#7f9a40','#93aa50'],dirs,seg=6,loose=.03);kk=fkey(b1,N1,6,key)
okm=(cen(b1)[:,1]>-1.84)&~((cen(b1)[:,1]<-1.70)&(np.hypot(cen(b1)[:,0]-.31,cen(b1)[:,2])<.135));b1=cl(b1);b1['f']=b1['f'][okm];addk(b1,kk[okm])
bs=dict(v=v-n*.012,f=t,n=n,c=fcol(v,'#8a6c30'));addk(bs,key(cen(bs))+.045)
rv,rt,rn=surf(ringf,(-.12,-.52,-.5),(.12,1.0,.5),.022);rs=dict(v=rv-rn*.005,f=rt,n=rn,c=fcol(rv,'#8a6c30'));addk(rs,rkey(cen(rs))+.012)
N2=1100;rf=fibres(ringf,rv,rt,N2,.30,.0066,.003,G,lambda p:np.where(R.random(len(p))<.6,R.normal(0,.4,len(p)),1.3+R.normal(0,.3,len(p))),seg=6,loose=.04);addk(rf,fkey(rf,N2,6,rkey,.01))
iv,it,in_=surf(def_in,lo,hi,.045,lambda c:c[:,1]>.0,True);ii_=dict(v=iv-in_*.006,f=it,n=in_,c=fcol(iv,'#4b3a1c'));addk(ii_,key(cen(ii_))+.05)
N3=1700;f3=fibres(def_in,iv,it,N3,.25,.0085,.002,B,dirs,sgn=-1,seg=5);addk(f3,fkey(f3,N3,5,lambda c:np.maximum(.31,key(c)))+.03)
J=join([{**d,'k':k} if 0 else d for d,k in P_]);K=np.concatenate([k for _,k in P_]);o_=np.argsort(K,kind='stable');F=J['f'][o_].astype('<u4');K=K[o_]
S=np.searchsorted(K,np.linspace(0,2.1,421)).astype('<u4')  # how many triangles are there at each time
pv=np.round(J['v']*15000).astype('<i2');nv_=np.round(J['n']*127).astype('i1');cv_=np.round(np.clip(J['c'],0,1)**.5*255).astype('u1');n0=len(pv)
import struct as st
open('bld.bin','wb').write(st.pack('<4I',n0,len(F),len(S),0)+np.c_[pv,np.zeros(n0,'<i2')].astype('<i2').tobytes()+np.c_[nv_,np.zeros(n0,'i1')].astype('i1').tobytes()+np.c_[cv_,np.full(n0,255)].astype('u1').tobytes()+F.tobytes()+S.tobytes())
print('build',n0,len(F))
# inside of the door: strips all round, seen from below
mt=ti[vi[ti].mean(1)[:,1]<-.95];mo=fibres(inner,vi,mt,1500,.24,.0068,.002,B,dirs,sgn=-1,seg=5);mo=cutf(mo,lambda c:c[:,1]<-1.0);parts['mouth_in']=compact(mo)
# face of the cut wall: layered straw in the plane z=0
h=.008;X,Y=np.meshgrid(np.arange(-.66,.62,h),np.arange(-1.76,2.05,h),indexing='ij');p=np.stack([X,Y,0*X],-1);q=p+np.array([h/2,h/2,0]);ok=(outer(q)<.004)&(inner(q)>-.004);i,j=np.where(ok);nx,ny=X.shape;ii=i*ny+j;ok2=(i<nx-1)&(j<ny-1);ii=ii[ok2]
do=outer(p)[...,None];ly=.62+.38*np.sin(do*260+3*np.sin(Y*9)[...,None]+2*np.sin(X*13)[...,None]);c=(lin('#dcb869')*ly).reshape(-1,3)
F=np.concatenate([np.c_[ii,ii+ny,ii+1],np.c_[ii+1,ii+ny,ii+ny+1]]);fc=compact(dict(v=p.reshape(-1,3),f=F,n=np.repeat([[0,0,1.]],nx*ny,0),c=c))
pp=p[ok];k=R.integers(0,len(pp),2600);P0=pp[k];g=grad(outer,P0);g[:,2]=0;g/=np.linalg.norm(g,axis=1,keepdims=True);t2=np.c_[-g[:,1],g[:,0],0*g[:,0]];L_=R.uniform(.03,.11,2600)[:,None];w=R.uniform(.0025,.006,2600)[:,None];z=R.uniform(.002,.016,2600)[:,None]*np.array([[0,0,1.]])
bow=g*L_*.0;V=np.stack([P0-t2*L_-g*w+z,P0-t2*L_+g*w+z,P0+t2*L_-g*w*.4+z,P0+t2*L_+g*w*.4+z],1);m=(inner(V[:,2]*[1,1,0])>0)&(inner(V[:,0]*[1,1,0])>0)&(outer(V[:,2]*[1,1,0])<.01)&(outer(V[:,0]*[1,1,0])<.01);V=V[m];n=len(V);a=np.arange(n)*4
cc=np.repeat((np.array([lin(x) for x in ['#e3c986','#c9a65c','#a88546','#f0dca0','#8f6f38']])[R.integers(0,5,n)])[:,None],4,1).reshape(-1,3)
parts['cut_face']=join([fc,dict(v=V.reshape(-1,3),f=np.r_[np.c_[a,a+1,a+2],np.c_[a+1,a+3,a+2]],n=np.repeat([[0,0,1.]],n*4,0),c=cc)])
save('nest.glb',parts);print({k:len(p['f']) for k,p in parts.items()})
