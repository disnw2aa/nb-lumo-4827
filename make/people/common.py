from chars import *
P=W
def cl(n,tile=(3,1.5),r=.9,sh=.2,k=None):return mat(n+str(tile),tex=P+n+'.jpg',rough=r,spec=.13,sheen=sh,tile=tile,mul=k)
def fin(s,f=1.):
    tb=[o for o in s.o if o.get('kind')=='tube']
    if tb:   # skin well inside a dhoti or skirt is never seen: remove it so that it cannot poke through
        lo=min(v.co.z for v in tb[0].data.vertices)+.09;at=s.body.data.attributes['hid'].data
        for i,v in enumerate(s.body.data.vertices):
            if lo<v.co.z<s.waist-.035 and s.va[i]<.05:at[i].value=1.
    bm=bmesh.new();bm.from_mesh(s.body.data);lh=bm.verts.layers.float['hid'];bmesh.ops.delete(bm,geom=[v for v in bm.verts if v[lh]>.5],context='VERTS');bm.to_mesh(s.body.data);bm.free()
    if 'ACT' in os.environ:
        import anim;anim.run(s,os.environ['ACT']);return
    if 'NOR' in os.environ:bpy.ops.wm.save_as_mainfile(filepath=P+s.n+'.blend');return
    bpy.ops.wm.save_as_mainfile(filepath=P+s.n+'.blend');h=s.H
    c=stage(sp=14);shot(c,'view/'+s.n+'_1.jpg',(.5,-4.3,1.15),(0,0,.90),52,(420,840));shot(c,'view/'+s.n+'_2.jpg',(.25,-1.1,h-.1),(0,0,h-.15),60,(480,600))
def towel(s,m,side=1,n=60,w=.135,l0=.42,l1=.36):
    """thundu: folded cloth over one shoulder"""
    x0=side*(abs(s.R('upperarm01.L').x)*.60);rows=70;Pz=[];sy=s.R('upperarm01.L').y;top=[]
    def surf(x,z,front):
        h=s.TT.ray_cast(V((x,-.7 if front else .7,z)),V((0,1 if front else -1,0)),1.2);return h[0].y if h[0] and abs(h[0].y-sy)<.24 else None
    g=np.zeros((rows,n,3));zt=s.T.ray_cast(V((x0,sy,s.neck+.02)),V((0,0,-1)),2)[0].z
    for j in range(n):
        u=j/(n-1)-.5;x=x0+u*w;pts=[];h=s.T.ray_cast(V((x,sy,s.neck+.02)),V((0,0,-1)),2)
        prof=[]
        for z in np.linspace(zt-l0,zt+.03,40):
            y=surf(x,z,True)
            if y is not None and y>-.3:prof.append((y-.010,z))
        pr=[];ym=0
        for y,z in prof:
            pr.append((min(y,sy-.02),z))
        bk=[]
        for z in np.linspace(zt+.03,zt-l1,40):
            y=surf(x,z,False)
            if y is not None:bk.append((max(y+.010,sy+.02),z))
        zz=max(h[0].z if h[0] else zt,zt-.035)+.010;path=[V((x,y,z)) for y,z in pr]+[V((x,sy,zz))]+[V((x,y,z)) for y,z in bk]
        if j and(len(pr)<36 or len(bk)<36):g[:,j]=g[:,j-1];g[:,j,0]+=w/(n-1)*.6;continue
        d=[0]
        for a_,b_ in zip(path,path[1:]):d.append(d[-1]+(b_-a_).length)
        for i in range(rows):
            t=d[-1]*i/(rows-1);k=max(1,int(np.searchsorted(d,t)));k=min(k,len(d)-1);f=(t-d[k-1])/max(1e-6,d[k]-d[k-1]);p=path[k-1].lerp(path[k],f);fold=.004*math.sin(u*38)+.003*math.sin(u*21+i*.05);nn=-1 if i<rows/2 else 1;g[i,j]=(p.x,p.y+nn*(.004+fold),p.z+(.004+fold if abs(i-rows/2)<rows*.12 else 0))
    for _ in range(3):g[1:-1]=(g[:-2]+2*g[1:-1]+g[2:])/4
    o=grid('towel',g,False,m);solid(o,.004,0);s.o.append(o);return o
