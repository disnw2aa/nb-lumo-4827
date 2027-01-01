"""hen with bones from the scan "Chicken" by pooiloui2 (Sketchfab, CC BY 4.0). python3 hen.py -> c_hen.bin (near), c_henL.bin (far), c_brown/c_dark/c_gold/c_white .webp, c_nrm.webp"""
import bpy,json,cv2,numpy as np
from math import *
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='hen.glb')
o=[o for o in bpy.context.scene.objects if o.type=='MESH'][0];me=o.data;me.transform(o.matrix_world);o.parent=None;o.matrix_world=__import__('mathutils').Matrix()
A=radians(11.5);R=np.array([[cos(A),-sin(A),0],[sin(A),cos(A),0],[0,0,1]])
def al(P):P=np.asarray(P,float).copy();P[:,1]+=.545;return P@R.T
s=lambda a,b,t:(lambda q:q*q*(3-2*q))(min(1,max(0,(t-a)/(b-a))))
# bones in aligned model space (x forward, y left, z up)
J0=dict(body=(0,0,-.02),n1=(.235,0,.10),n2=(.315,0,.215),head=(.395,0,.345),tail=(-.27,0,.06))
raw=dict(tL=(-.045,-.415,-.13),sL=(-.100,-.408,-.335),fL=(-.135,-.403,-.475),tR=(.005,-.625,-.13),sR=(.018,-.640,-.335),fR=(.065,-.640,-.475))
for k,v in raw.items():J0[k]=tuple(al([v])[0])
NM=['body','n1','n2','head','tail','tL','sL','fL','tR','sR','fR']
def W(p):
    x,y,z=p;w=[0]*11
    if z<-.085:
        sd=5 if y>0.005 else 8;h=np.array(J0['tL' if sd==5 else 'tR'])
        d=abs(y);side=s(.0,.06,d) if z>-.30 else 1
        leg=s(-.10,-.27,z)*side;shk=s(-.315,-.35,z);ft=s(-.455,-.480,z)
        w[sd]=leg*(1-shk);w[sd+1]=leg*shk*(1-ft);w[sd+2]=leg*shk*ft;w[0]=1-leg;return w
    t=(x-.20)*.57+(z-.085)*.82
    h=s(.265,.315,t);b2=s(.125,.215,t)*(1-h);b1=s(.0,.115,t)*(1-h-b2) if x>.08 else 0
    if x<=.08:h=b2=0
    tl=s(-.24,-.33,x)*s(-.06,.05,z)
    w[1],w[2],w[3],w[4]=b1,b2,h,tl;w[0]=max(0,1-b1-b2-h-tl);return w
SC=.42/1.066
def export(n,tris):
    o2=o.copy();o2.data=me.copy();bpy.context.collection.objects.link(o2);md=o2.modifiers.new('d','DECIMATE');md.ratio=min(1,tris/len(me.polygons))
    m=bpy.data.meshes.new_from_object(o2.evaluated_get(bpy.context.evaluated_depsgraph_get()));m.calc_loop_triangles()
    P=al([v.co[:] for v in m.vertices]);key={};V=[];F=[];uvd=m.uv_layers.active.data
    for t in m.loop_triangles:
        f=[]
        for li in t.loops:
            vi=m.loops[li].vertex_index;u=uvd[li].uv;k=(vi,round(u[0],5),round(u[1],5))
            if k not in key:key[k]=len(V);V.append((vi,(u[0],1-u[1])))
            f.append(key[k])
        F.append(f)
    sk=[];wt=[]
    for vi,_ in V:
        w=sorted(enumerate(W(P[vi])),key=lambda q:-q[1])[:4];T=sum(q[1] for q in w);sk.append([q[0] for q in w]);wt.append([q[1]/T for q in w])
    vp=P[[v for v,_ in V]];q=np.stack([vp[:,1],vp[:,2],vp[:,0]],1);lo=q[:,1].min();q[:,1]-=lo;q*=SC
    j={k:[round(v[1]*SC,5),round((v[2]-lo)*SC,5),round(v[0]*SC,5)] for k,v in J0.items()};b=vp[vp[:,0].argmax()];j['beak']=[round(b[1]*SC,5),round((b[2]-lo)*SC,5),round(b[0]*SC,5)]
    F=np.array(F);fn=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]]);vid=np.array([v for v,_ in V]);co=np.round(P,5);_,same=np.unique(co,axis=0,return_inverse=True);inv=same.ravel()[vid];ac=np.zeros((inv.max()+1,3))
    for k in range(3):np.add.at(ac,inv[F[:,k]],fn)
    nn=ac[inv];nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12)
    m_=np.abs(q).max();hd=json.dumps(dict(n=len(q),f=len(F),s=float(m_/32767),J=j,h=float(q[:,1].max()))).encode();hd+=b' '*((-len(hd)-4)%4)
    W8=np.round(np.array(wt)*255).astype(np.int32);W8[:,0]+=255-W8.sum(1);uv=np.array([u for _,u in V])
    b=len(hd).to_bytes(4,'little')+hd+np.round(q/m_*32767).astype('<i2').tobytes();b+=b'\0'*(-len(b)%4)
    b+=np.round((uv%1.00001)*65535).clip(0,65535).astype('<u2').tobytes()+np.concatenate([np.round(nn*127).astype('i1'),np.zeros((len(q),1),'i1')],1).tobytes()+np.array(sk,'u1').tobytes()+W8.astype('u1').tobytes()+F.astype('<u2').tobytes()
    open(n+'.bin','wb').write(b);print(n,len(q),len(F),len(b),j,uv.min(0),uv.max(0))
export('c_hen',16000);export('c_henL',4200)
t=cv2.imread('Image_0.png').astype(np.float32)/255;B,G,Rr=t[...,0],t[...,1],t[...,2]
hsv=cv2.cvtColor(t,cv2.COLOR_BGR2HSV);H,S_,Vv=hsv[...,0],hsv[...,1],hsv[...,2]
red=((H<9)|(H>345))&(S_>.38)&(Rr>.45);red=cv2.morphologyEx(red.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)));red=cv2.dilate(red,np.ones((9,9)));red=cv2.GaussianBlur(red.astype(np.float32),(0,0),2.5)[...,None]
cv2.imwrite('mask.png',red*255)
lum=(t@np.array([.11,.59,.30],np.float32))[...,None];org=np.clip(t*np.array([1.0,1.06,1.12],np.float32),0,1)
def sv(n,c):c=c*(1-red)+np.clip(org*np.array([.86,.86,1.05],np.float32),0,1)*red;cv2.imwrite(n+'.webp',(np.clip(c,0,1)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86])
bgr=lambda r,g,b:np.array([b,g,r],np.float32)
sv('c_brown',org);d=lum/lum[lum>.05].mean()
sv('c_dark',np.clip(.35*org*bgr(.9,.75,.6)+bgr(.16,.13,.11)*d**1.3*.75,0,1))
sv('c_gold',np.clip(.55*org+bgr(.80,.56,.27)*d**.9*.55,0,1))
sv('c_white',np.clip(.12*org+bgr(.80,.74,.63)*d**.55*.86,0,1))
