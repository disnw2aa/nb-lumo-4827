import numpy as np;from glb import *
R=np.random.default_rng(9)
def ribbon(P,S,N,w,c,fold=.0):
    n=len(P);V=np.stack([P-S*w[:,None]+N*fold*w[:,None],P,P+S*w[:,None]+N*fold*w[:,None]],1).reshape(-1,3);c=np.asarray(c)
    if c.ndim==1:c=np.repeat(c[None],n,0)
    C=np.repeat(c[:,None],3,1);C[:,1]*=1.12;NN=np.stack([N+S*fold*.9,N,N-S*fold*.9],1).reshape(-1,3);NN/=np.linalg.norm(NN,axis=1,keepdims=True)
    ix=np.arange(n*3).reshape(n,3);F=[]
    for j in(0,1):
        a,b,q,d=ix[:-1,j],ix[:-1,j+1],ix[1:,j],ix[1:,j+1];F+=[np.c_[a,b,q],np.c_[b,d,q]]
    return dict(v=V,f=np.concatenate(F),n=NN,c=C.reshape(-1,3))
def tube(P,r,c,seg=12,rf=None):
    n=len(P);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);U=np.zeros_like(P);u=np.cross(T[0],[.13,.9,.4]);u/=np.linalg.norm(u)
    for i in range(n):u=u-T[i]*(u@T[i]);u/=np.linalg.norm(u);U[i]=u
    W=np.cross(T,U);a=np.linspace(0,2*np.pi,seg+1);d=U[:,None]*np.cos(a)[None,:,None]+W[:,None]*np.sin(a)[None,:,None]
    v=(P[:,None]+d*np.asarray(r).reshape(n,1,1)).reshape(-1,3);ix=np.arange(n*(seg+1)).reshape(n,seg+1);A,B,C,D=ix[:-1,:-1],ix[:-1,1:],ix[1:,:-1],ix[1:,1:]
    f=np.concatenate([np.stack([A,B,C],-1).reshape(-1,3),np.stack([B,D,C],-1).reshape(-1,3)])
    c=np.asarray(c);c=np.repeat(c[None],n,0) if c.ndim==1 else c
    return dict(v=v,f=f,n=d.reshape(-1,3),c=np.repeat(c[:,None],seg+1,1).reshape(-1,3))
# ── palmyra fan leaf, scale 4 (radius about 4.2). stem along +x, fan opens in the xz plane, y up
def leaf(seed,segs=46,Rr=4.2,stem=3.6,dry=0,kn=13):
    r=np.random.default_rng(seed);L=[];t=np.linspace(0,1,14)
    sp=np.stack([t*stem,.25*np.sin(t*np.pi)-.25*t**2,0*t],1);L.append(tube(sp,.13-.05*t,lin('#7d8a45') if not dry else lin('#8a6d43'),8))
    o=sp[-1];pal=['#5f8a4a','#6d9a52','#54803f','#7ba65c'] if not dry else ['#a58452','#8f6f43','#b9986a','#7a5f3a']
    for i in range(segs):
        a=np.radians(-138+276*i/(segs-1));k=np.linspace(0,1,kn);ln=Rr*(1-.22*(abs(a)/2.4)**2)*r.uniform(.93,1.04)
        d=np.array([np.cos(a),0,np.sin(a)]);cup=.35*np.cos(a*1.0)
        dr=np.clip(k-.55,0,1);y=(.16+.10*(i%2))*0+.5*k*(1-k)*cup-1.9*r.uniform(.5,1.35)*dr**2*(1.6+.6*abs(a)/2)
        x=ln*(k-.28*dr**2)
        P=o+d[None]*x[:,None]+np.array([0,1,0])*y[:,None];S=np.array([-np.sin(a),0,np.cos(a)]);sw=r.normal(0,.10)*dr**1.5*2;P=P+S*sw[:,None]
        T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True);N=np.cross(np.repeat(S[None],kn,0),T);N*=np.sign(N[:,1:2]+1e-9);
        half=ln*np.minimum(k,.5)*np.radians(276/(segs-1))/2*1.02;w=np.where(k<=.5,half,half*(1-((k-.5)/.5)**1.4)+.004)
        c=lin(pal[r.integers(0,4)])*r.uniform(.85,1.12);tip=lin('#c2a860') if not dry else c;cc=c[None]*(1-dr[:,None]**2*2.2)+tip[None]*dr[:,None]**2*2.2
        L.append(ribbon(P,np.repeat(S[None],kn,0),N,w,np.clip(cc,0,1),.55))
    return join(L)
parts={'leafA':leaf(1),'leafB':leaf(2,segs=42),'leafD':leaf(3,segs=34,dry=1,Rr=3.4)}
t=np.linspace(0,1,150);H=38;P=np.stack([.6*np.sin(t*2.2),t*H,.3*np.sin(t*3)],1);r=(.82-.22*t)*(1+.05*np.abs(np.sin(t*150*np.pi/3))+R.normal(0,.012,150));r[:12]*=np.linspace(1.35,1.02,12)
c=np.array([lin('#4b423a')*(.72+.5*abs(np.sin(i*np.pi/3))) for i in range(150)]);parts['trunk']=tube(P,r,c,24)
# fruit
f=[]
import trimesh
for i in range(9):
    s=trimesh.creation.icosphere(3,.30);a=i*.8;v=s.vertices*np.array([1,.92,1])+np.array([np.cos(a)*(.55+.1*(i%3)),-(i%3)*.42,np.sin(a)*(.55+.1*(i%3))]);n=normals(v,s.faces);f.append(dict(v=v,f=s.faces,n=n,c=np.repeat((lin('#3a2a2c')*(1+.6*(i%2)))[None],len(v),0)))
parts['fruit']=join(f)
# far tree
FL=[]
for i in range(22):
    q=leaf(40+i,segs=11,Rr=4.2,stem=2.6,dry=i>19,kn=6);a=i*2.4;e=np.radians(68-i*5.4);Rz=np.array([[np.cos(e),-np.sin(e),0],[np.sin(e),np.cos(e),0],[0,0,1]]);Ry=np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]);M=Ry@Rz
    q['v']=q['v']@M.T+[.6*np.sin(2.2),H,.04];q['n']=q['n']@M.T;q['c']=q['c']*.9;FL.append(q)
tt=tube(P[::12],r[::12],c[::12],7);parts['farpalm']=join([tt]+FL)
# ── paddy tuft, scale 4 (about 3.4 high) with ears
L=[]
for i in range(22):
    a=R.uniform(0,6.28);h=R.uniform(2.3,3.7);b=R.uniform(.25,1.25);k=np.linspace(0,1,6);d=np.array([np.cos(a),0,np.sin(a)]);p0=d*R.uniform(0,.22);P2=p0+d*(b*k**2.1)[:,None]+np.array([0,1,0])*(h*(k-.22*(b/1.25)*k**3.2))[:,None];S=np.repeat(np.array([[-np.sin(a),0,np.cos(a)]]),6,0);T=np.gradient(P2,axis=0);N=np.cross(S,T);N/=np.linalg.norm(N,axis=1,keepdims=True);N*=np.sign(N[:,1:2]+1e-6);w=.042*np.interp(k,[0,.3,.8,1],[.6,1,.75,.05]);c0,c1=lin('#3f7a28'),lin(['#7fbf45','#93c94f','#6fae3c'][i%3]);L.append(ribbon(P2,S,N,w,c0*(1-k[:,None])+c1*k[:,None],.45))
parts['tuft']=join(L)
L=[]
for i in range(4):
    a=R.uniform(0,6.28);k=np.linspace(0,1,12);d=np.array([np.cos(a),0,np.sin(a)]);P2=d*(.1+1.05*k**2.3)[:,None]+np.array([0,1,0])*(3.7*(k-.30*k**4.2))[:,None];L.append(tube(P2,.016-.009*k,lin('#9db84a'),5))
    for j in range(26):
        u=.62+.38*j/26;q=np.array([np.interp(u,k,P2[:,m]) for m in range(3)]);s=trimesh.creation.icosphere(0,.040);v=s.vertices*[.62,1.5,.62]+q+R.normal(0,.035,3)-[0,.05,0];L.append(dict(v=v,f=s.faces,n=normals(v,s.faces),c=np.repeat((lin('#c6bd55')*R.uniform(.8,1.2))[None],len(v),0)))
parts['ear']=join(L)
save('palm.glb',parts);print({k:len(p['f']) for k,p in parts.items()})
