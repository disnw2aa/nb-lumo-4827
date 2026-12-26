import sys
sys.argv=['x']
exec(open('duck2.py').read().split("S=bpy.context.scene")[0])
import json,cv2
bm=bmesh.new();bm.from_mesh(me);uvl=bm.loops.layers.uv.active
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5)
def kill(v):
    x,y,z=v.co
    if z<-.071 and min(hypot(x-.031,y-.012),hypot(x+.031,y-.012))<.0165:return 1
    if z<-.088 and y<.07:return 1
    return z<-.1055 and y<.1
bmesh.ops.delete(bm,geom=[v for v in bm.verts if kill(v)],context='VERTS')
seen=set();best=[]
for v in bm.verts:
    if v in seen:continue
    st=[v];seen.add(v);c=[]
    while st:
        a=st.pop();c.append(a)
        for e in a.link_edges:
            b=e.other_vert(a)
            if b not in seen:seen.add(b);st.append(b)
    if len(c)>len(best):best=c
bs=set(best);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in bs],context='VERTS')
r=bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=400);bmesh.ops.triangulate(bm,faces=bm.faces[:])
bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if v.co.z<-.066 and v.co.y<.07],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bm.to_mesh(me);bm.free();print('faces',len(me.polygons))
# position map in uv space
W=1024;pm=np.zeros((W,W,3),np.float32);mk=np.zeros((W,W),np.uint8)
co=np.array([v.co[:] for v in me.vertices]);uv=np.array([l.uv[:] for l in me.uv_layers.active.data]);lv=np.array([l.vertex_index for l in me.loops]).reshape(-1,3);uv=uv.reshape(-1,3,2)
U=uv.copy();U[...,1]=1-U[...,1];U=U*W-.5
for f in range(len(lv)):
    t=U[f];x0,y0=np.floor(t.min(0)-1).astype(int).clip(0,W-1);x1,y1=np.ceil(t.max(0)+1).astype(int).clip(0,W-1)
    if x1-x0>120 or y1-y0>120:continue
    X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));a,b,c=t;d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
    if abs(d)<1e-9:continue
    v=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d;w=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d;u=1-v-w
    m=(u>-.15)&(v>-.15)&(w>-.15);q=u[...,None]*co[lv[f,0]]+v[...,None]*co[lv[f,1]]+w[...,None]*co[lv[f,2]]
    pm[y0:y1+1,x0:x1+1][m]=q[m];mk[y0:y1+1,x0:x1+1][m]=1
t0=cv2.imread('tex0.png').astype(np.float32)/255  # bgr
x,y,z=pm[...,0],pm[...,1],pm[...,2]
lum=t0@np.array([.11,.59,.3],np.float32)
def mb(a,s):return cv2.GaussianBlur(a*mk,(0,0),s)/np.maximum(cv2.GaussianBlur(mk.astype(np.float32),(0,0),s),1e-3)
det=np.clip(lum/np.maximum(mb(lum,6),.03),.72,1.3)
sat=(t0[...,2]-t0[...,0])  # r-b
front=(y<-.092)&(z>.12)
bill=(front&(sat<.03)&(z<.184)).astype(np.float32);bill[(y<-.103)&(z>.12)]=1
bill=cv2.GaussianBlur(cv2.morphologyEx(bill,cv2.MORPH_CLOSE,np.ones((7,7))),(0,0),1.2)*mk
eye=(((x-.0162)**2+(y+.0893)**2+(z-.1946)**2<.0058**2)|((x+.0224)**2+(y+.0816)**2+(z-.1946)**2<.0058**2));eye=cv2.GaussianBlur(eye.astype(np.float32),(0,0),1.0)
from numpy import sin as S_
def fbm(a,b,c):
    n=0
    for k,(f,g) in enumerate([(37,.5),(83,.3),(171,.2)]):n=n+g*np.sin(a*f*2.1+3*np.sin(b*f*1.3+k))*np.sin(c*f*1.7+2*np.sin(a*f+k*2)+b*f)
    return n
nz=fbm(x,y,z)
# feather scallops: rows along the body axis
ax_=(y*.82-z*.57);ac=np.arctan2(x,z*.82+y*.57+.02)
row=ax_/.0135;i=np.floor(row);fr=row-i;cc=ac*4.2+.5*(i%2);fc=cc-np.floor(cc)-.5
edge=fr+ (np.abs(fc)*1.5)**2*.55;sc=np.exp(-((edge-.93)/.13)**2)
bodyM=np.clip((.085-z)/.02,0,1)*np.clip((y+.075)/.03,0,1)
def bgr(r,g,b):return np.array([b,g,r],np.float32)
patch=None
em=cv2.erode(1-mk,np.ones((44,44)));ys,xs=np.where(em>0);print('free',len(ys));PY,PX=(ys[len(ys)//2],xs[len(ys)//2])
def make(n,base,edgec,billc,legc,head=None,k=.55,sk=.0):
    d=(det**k)[...,None];c=base(x,y,z)*d
    e=(sc*bodyM*sk)[...,None];c=c*(1-e)+edgec*e
    b=(bill)[...,None];bd=(np.clip(lum/ .62,.25,1.12)**.8)[...,None]
    c=c*(1-b)+billc*bd*b
    e=eye[...,None];c=c*(1-e)+t0*.75*e
    c=np.where(mk[...,None]>0,c,0);dm=cv2.dilate(mk,np.ones((3,3)))
    o=c.copy();m=mk.copy()
    for _ in range(12):
        k3=np.ones((3,3),np.float32);s=cv2.filter2D(o*m[...,None].astype(np.float32),-1,k3);w=cv2.filter2D(m.astype(np.float32),-1,k3);g=(m==0)&(w>0);o[g]=(s/np.maximum(w,1)[...,None])[g];m[g]=1
    o[PY-20:PY+20,PX-20:PX+20]=legc
    cv2.imwrite(n+'.png',(np.clip(o,0,1)*255).astype(np.uint8));cv2.imwrite(n+'.webp',(np.clip(o,0,1)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
one=np.ones((W,W,1),np.float32)
def white(x,y,z):
    a=np.clip((z+.09)/.10,0,1)[...,None];return bgr(.86,.80,.68)*(1-a)+bgr(.93,.915,.87)*a*(1+.03*nz[...,None])
def brown(x,y,z):
    a=np.clip((z-.09)/.03,0,1)[...,None];b=bgr(.50,.36,.215)*(1+.22*nz[...,None]);h=bgr(.30,.20,.115)*(1+.1*nz[...,None]);return b*(1-a)+h*a
def yellow(x,y,z):
    a=np.clip((z+.02)/.2,0,1)[...,None];return (bgr(1.0,.84,.44)*(1-a)+bgr(1.0,.75,.22)*a)*(1+.05*nz[...,None])
make('d_white',white,bgr(.72,.68,.58),bgr(1.0,.60,.14),bgr(.95,.50,.10),k=.42,sk=.34)
make('d_brown',brown,bgr(.76,.60,.40),bgr(.36,.36,.27),bgr(.72,.40,.13),k=.8,sk=.62)
make('d_yellow',yellow,bgr(1,.9,.5),bgr(.93,.60,.32),bgr(.90,.52,.20),k=.25)
# decimate
def export(n,tris,warp=None,scale=1):
    o2=o.copy();o2.data=me.copy();bpy.context.collection.objects.link(o2)
    md=o2.modifiers.new('d','DECIMATE');md.ratio=min(1,tris/len(me.polygons));md.use_symmetry=False
    m=bpy.data.meshes.new_from_object(o2.evaluated_get(bpy.context.evaluated_depsgraph_get()));m.calc_loop_triangles()
    P=np.array([v.co[:] for v in m.vertices]);V=[];F=[];key={}
    uvd=m.uv_layers.active.data
    for t in m.loop_triangles:
        f=[]
        for li in t.loops:
            vi=m.loops[li].vertex_index;u=uvd[li].uv;k=(vi,round(u[0],5),round(u[1],5))
            if k not in key:key[k]=len(V);V.append((P[vi],(u[0],1-u[1]),vi))
            f.append(key[k])
        F.append(f)
    # weights: 0 body 1 n1 2 n2 3 head 4 tail 5 shinL 6 footL 7 shinR 8 footR
    s=lambda a,b,t:(lambda q:q*q*(3-2*q))(min(1,max(0,(t-a)/(b-a))))
    J=dict(body=(0,.02,-.02),n1=(.001,-.056,.082),n2=(.002,-.056,.113),head=(.004,-.052,.158),tail=(0,.082,-.05))
    vp=[];sk=[];wt=[]
    for p,u,vi in V:
        x,y,z=p
        h=s(.140,.172,z+max(0,-.075-y)*2.2);b2=s(.100,.128,z)*(1-h);b1=s(.066,.098,z-max(0,y+.03)*.9)*(1-h-b2)
        if y<-.09 and z>.13:h,b2,b1=1,0,0
        tl=s(.078,.105,y)*s(.0,-.05,z)
        w=[(0,max(0,1-h-b2-b1-tl)),(1,b1),(2,b2),(3,h)]
        if tl>0:w=[(0,1-tl),(4,tl)]
        w=sorted(w,key=lambda q:-q[1])[:4];w+=[(0,0)]*(4-len(w));T=sum(q[1] for q in w)
        vp.append(p);sk.append([q[0] for q in w]);wt.append([q[1]/T for q in w])
    uvs=[u for _,u,_ in V];vid=[v for *_,v in V]
    lu=((PX+.5)/W,(PY+.5)/W)
    def add(pts,faces,bw):
        n0=len(vp)
        for p,w in zip(pts,bw):vp.append(np.array(p));uvs.append(lu);sk.append([w[0],w[1],0,0]);wt.append([1-w[2],w[2],0,0]);vid.append(10**6+len(vp))
        for f in faces:F.append([n0+a for a in f])
    for sd,bs,bf in((1,5,6),(-1,7,8)):
        X=.031*sd;Y0=.012;pts=[];fc=[];bw=[];N=14;prof=[(-.045,.0135,.0),(-.062,.0120,.0),(-.070,.0080,.001),(-.080,.0052,.002),(-.092,.0046,.003),(-.100,.0050,.002),(-.1055,.0052,.0)]
        for i,(zz,r,yy) in enumerate(prof):
            for j in range(N):
                a=2*pi*j/N;pts.append((X+cos(a)*r,Y0+yy+sin(a)*r*1.12,zz));k=s(-.098,-.1045,zz);bw.append((bs,bf,k))
        for i in range(len(prof)-1):
            for j in range(N):
                a=i*N+j;b=i*N+(j+1)%N;fc+=[[a,a+N,b],[b,a+N,b+N]]
        add(pts,fc,bw)
        # webbed foot: fan with 3 toes
        pts=[(X,Y0+.006,-.1035),(X,Y0+.006,-.1080)];bw=[(bf,bf,0)]*2;fc=[];M=36;R=5
        def rad(u):return .030+.017*max(abs(cos(u*pi*1.0))**6 if 1 else 0,0)
        def toe(u):return max(exp(-((u-q)/.075)**2) for q in(-1,0,1))
        for r in range(1,R+1):
            for i in range(M+1):
                u=-1.12+2.24*i/M;t=toe(u);L=(.0305+.0135*t)*(.94 if abs(u)>.5 else 1.08)*max(0,1-max(0,abs(u)-1)*3.5);a=u*.66+sd*.10;q=r/R
                h=(.0040*(1-q)+.0011+.0024*t*(1-.45*q))*(1 if q<.99 else .45)
                xx=X+sin(a)*L*q;yy=Y0+.004-cos(a)*L*q
                pts.append((xx,yy,-.108+h));pts.append((xx,yy,-.108));bw+=[(bf,bf,0)]*2
        id=lambda r,i,k:2+((r-1)*(M+1)+i)*2+k
        for i in range(M):
            fc+=[[0,id(1,i+1,0),id(1,i,0)],[1,id(1,i,1),id(1,i+1,1)]]
            for r in range(1,R):fc+=[[id(r,i,0),id(r,i+1,0),id(r+1,i,0)],[id(r,i+1,0),id(r+1,i+1,0),id(r+1,i,0)],[id(r,i,1),id(r+1,i,1),id(r,i+1,1)],[id(r,i+1,1),id(r+1,i,1),id(r+1,i+1,1)]]
            fc+=[[id(R,i,0),id(R,i+1,0),id(R,i,1)],[id(R,i+1,0),id(R,i+1,1),id(R,i,1)]]
        add(pts,fc,bw)
    vp=np.array(vp,np.float64)
    J.update(sL=(.031,.012,-.062),fL=(.031,.012,-.1),sR=(-.031,.012,-.062),fR=(-.031,.012,-.1))
    k=np.array([p for p in P if abs(p[1]+.088)<.005 and abs(p[2]-.194)<.005 and p[0]>.006]).mean(0)
    hx,hy=.004,-.05;dx,dy=-.016,-.08;n_=np.array([-dy,dx])/hypot(dx,dy);d=(k[0]-hx)*n_[0]+(k[1]-hy)*n_[1]
    J['eL']=tuple(k);e=(k[0]-2*d*n_[0],k[1]-2*d*n_[1],k[2]);xs=np.array([p[0] for p in P if hypot(p[1]-e[1],p[2]-e[2])<.0045 and p[0]<0]);print('surf',e[0],xs.min(),xs.max());J['eR']=(xs.mean(),e[1],e[2]);print('eyes',J['eL'],J['eR'])
    if warp:
        ww=np.zeros((len(vp),9));
        for i in range(len(vp)):
            for a,b in zip(sk[i],wt[i]):ww[i,a]+=b
        vp=warp(vp,ww);nm=['body','n1','n2','head','tail','sL','fL','sR','fR'];J={k:tuple(warp(np.array([J[k]]),np.eye(9)[[nm.index(k) if k in nm else 3]])[0]) for k in nm+['eL','eR']}
    # to three: x,z,-y ; feet at 0
    q=np.stack([vp[:,0],vp[:,2],-vp[:,1]],1);j={k:(v[0],v[2],-v[1]) for k,v in J.items()};lo=q[:,1].min();q[:,1]-=lo;q*=scale;j={k:[round(a*scale,5) for a in(v[0],v[1]-lo,v[2])] for k,v in j.items()}
    F=np.array(F);fn=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]]);N_={}
    nn=np.zeros((len(q),3));acc={}
    vid=np.array(vid);u_,inv=np.unique(vid,return_inverse=True);ac=np.zeros((len(u_),3))
    for k in range(3):np.add.at(ac,inv[F[:,k]],fn)
    nn=ac[inv];nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12)
    m_=np.abs(q).max();hd=json.dumps(dict(n=len(q),f=len(F),s=float(m_/32767),J=j,h=float(q[:,1].max()))).encode();hd+=b' '*((-len(hd)-4)%4)
    W8=np.round(np.array(wt)*255).astype(np.int32);W8[:,0]+=255-W8.sum(1)
    b=len(hd).to_bytes(4,'little')+hd+np.round(q/m_*32767).astype('<i2').tobytes();b+=b'\0'*(-len(b)%4)
    b+=np.round(np.array(uvs)*65535).clip(0,65535).astype('<u2').tobytes()+np.concatenate([np.round(nn*127).astype('i1'),np.zeros((len(q),1),'i1')],1).tobytes()+np.array(sk,'u1').tobytes()+W8.astype('u1').tobytes()+F.astype('<u2' if len(q)<65536 else '<u4').tobytes()
    open(n+'.bin','wb').write(b);print(n,len(q),len(F),len(b),j)
S1=.46/.34
export('duck',15000,scale=S1)
def baby(P,w):
    p=P.copy()
    b=w[:,0:1]+w[:,4:5];hp=np.array([.004,-.052,.158])
    body=p*np.array([.92,.80,.92])+np.array([0,-.004,-.010]);
    tl=w[:,4:5];body[:,1:2]-=tl*(p[:,1:2]-.08)*.6;body[:,2:3]+=tl*.02
    f=np.array([1.62,1.42,1.55]);d=p-hp;d[:,1]=np.where(p[:,1]<-.095,(-.095+.052)+(p[:,1]+.095)*.55,d[:,1]);head=d*f+np.array([.002,-.062,.103])
    nk=(p-np.array([.002,-.056,.10]))*np.array([1.42,1.38,.84])+np.array([.002,-.050,.075])
    lg=p*np.array([1.0,1.0,1.0]);lg[:,1]-=.0
    return body*b+nk*(w[:,1:2]+w[:,2:3])+head*w[:,3:4]+lg*(w[:,5:6]+w[:,6:7]+w[:,7:8]+w[:,8:9])
export('baby',9000,baby,scale=.17/.30)
