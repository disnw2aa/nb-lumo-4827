exec(open('/home/claude/tm/t2.py').read().split("P=np.array([v.co for v in bm.verts])\nfor i,L")[0])
from mathutils.kdtree import KDTree
import json,struct
P=np.array([v.co for v in bm.verts]);yc=-.95
CP=np.zeros((len(P),4));MI=np.zeros(len(P),int);kind=np.zeros(len(P),int) # kind 0 body 1 head 2 mandible 3 leg 4 antenna
legs={}
info=[]
for i,L in enumerate(C):
    q=P[L];c=q.mean(0);m=bm.verts[L[0]].link_faces[0].material_index;MI[L]=m
    if m==0 and len(L)>1000:kind[L]=2
    elif m==1:kind[L]=4 if (len(L)==386 or len(L)==898) else 1
    elif i in(61,62,64,73):kind[L]=1
    elif i in(59,60,63,65,66,67,68,69,70,71,72,74,75):kind[L]=0
    else:
        kind[L]=3;row=0 if c[0]>0 else 1 if c[0]>-1 else 2;sd=0 if c[1]<yc else 1;legs.setdefault((row,sd),[]).extend(L)
hip={}
for (r,s),L in legs.items():
    q=P[L];k=np.argsort(abs(q[:,1]-yc))[:60];hip[(r,s)]=q[k].mean(0);CP[L,:3]=hip[(r,s)];CP[L,3]=1+r*2+s
an=np.where(kind==4)[0]
for s in(0,1):
    k=an[(P[an,1]>yc)==bool(s)];CP[k,:3]=(2.45,yc+(.62 if s else -.62),.3);CP[k,3]=7+s
print({k:v.round(2).tolist() for k,v in hip.items()})
tr=bpy.data.meshes.new('t');bm.to_mesh(tr);kd=KDTree(len(P))
for i,p in enumerate(P):kd.insert(p,i)
kd.balance()
COL={0:(.050,.014,.006),1:(.40,.13,.035),2:(.62,.42,.20)}
def out(name,worker,ratio):
    me=tr.copy();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o
    d=o.modifiers.new('d','DECIMATE');d.ratio=ratio;d.use_collapse_triangulate=True
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=bpy.data.meshes.new_from_object(e);m.validate()
    n=len(m.vertices);Q=np.array([v.co for v in m.vertices]);src=np.array([kd.find(p)[1] for p in Q]);K=kind[src];M=MI[src];A=CP[src].copy();col=np.array([COL[x] for x in M])
    def T(X,K):
        X=X.copy()
        if worker:
            b=np.array([2.30,yc,-.02]);k=K==2;X[k]=b+(X[k]-b)*np.array([.30,.55,.6])
            h=np.isin(K,(1,2,4));c=np.array([.55,yc,.15]);X[h]=c+(X[h]-c)*np.array([.60,.74,.74])
            ab=(K==0)&(X[:,0]<-1.1);X[ab]=np.array([-1.1,yc,.25])+(X[ab]-np.array([-1.1,yc,.25]))*np.array([1.,1.18,1.18])
        return X
    X=T(Q,K);A3=A.copy();A3[:,:3]=T(A[:,:3],np.where(A[:,3]>=7,4,3))
    if worker:
        col[K==1]=(.46,.22,.075);col[K==4]=(.55,.34,.15);col[(K==0)]=(.70,.56,.36);k=(K==0)&(X[:,0]<-1.2);col[k]=(.66,.55,.42);g=k&(X[:,2]<.35)&(X[:,0]<-1.6);col[g]=(.40,.33,.25)
        rng=np.sin(X[:,0]*13.7)*.5+.5;col[k]*=(.86+.18*rng[k])[:,None]
    S=1/7.64;org=np.array([0,yc,-.935]);N=np.array([v.normal for v in m.vertices])
    f=lambda a:np.stack([a[:,1],a[:,2],a[:,0]],1)
    m.calc_loop_triangles();I=np.array([t.vertices[:] for t in m.loop_triangles],dtype=np.uint16 if n<65535 else np.uint32)
    D=np.concatenate([f((X-org)*S),f(N),col,f((A3[:,:3]-org)*S),A3[:,3:]],1).astype(np.float32)
    return D,I
B=b'';H={}
for n,w,r in(('soldier',0,.055),('worker',1,.055),('crowdS',0,.0042),('crowd',1,.0050)):
    D,I=out(n,w,r);I=I.astype(np.uint16);H[n]=[len(B),len(D),len(I)*3];B+=D.tobytes()+I.tobytes()
    while len(B)%4:B+=b'\0'
    print(n,len(D),len(I))
h=json.dumps(H).encode();h+=b' '*((4-len(h)%4)%4);open('/home/claude/sn/termite.bin','wb').write(struct.pack('<I',len(h))+h+B);print(len(B)/1e6)
