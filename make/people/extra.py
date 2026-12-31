"""more clothes: plain and checked shirts, trousers, long veshti with one overlap, new sarees, stubble beard"""
from common import *
from PIL import Image
PO=D+'ext/shirts01/clothes/namuhekam_male_polo_shirt/'
def _lum(f,p):
    a=np.asarray(Image.open(f).convert('L').resize((1024,1024))).astype(float);return np.clip(a/np.percentile(a,p),0,1.25)[...,None]
def shirt(s,name,col,check=None,gap=64):
    a=_lum(PO+'Polo_Base_Color.png',85);n=1024;y,x=np.mgrid[0:n,0:n];c=np.ones((n,n,3))*np.array(col,float)
    if check is not None:
        k=np.array(check,float);h=((x%gap)<gap*.16)[...,None];v=((y%gap)<gap*.16)[...,None];c=np.where(h,c*.45+k*.55,c);c=np.where(v,c*.45+k*.55,c)
    Image.fromarray(np.clip(a*c,0,255).astype('u1')).save(P+name+'.jpg',quality=93);return s.wear('namuhekam_male_polo_shirt',mat(name+'suit',tex=P+name+'.jpg',nor=PO+'Polo_Normal_OpenGL.png',rough=.88,spec=.12))
def pants(s,name,col):
    d=D+'ext/pants01/clothes/toigo_wool_pants/';a=_lum(d+'Pants_wool.png',80);Image.fromarray(np.clip(a*np.array(col,float),0,255).astype('u1')).save(P+name+'.jpg',quality=92);return s.wear('toigo_wool_pants',mat(name+'suit',tex=P+name+'.jpg',rough=.9,spec=.1))
def eyes(s):
    for n in bpy.data.materials[s.n+'eye'].node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED':n.inputs['Specular IOR Level'].default_value=.10;n.inputs['Roughness'].default_value=.22
def tied(s,o,v,shirt=None):
    """veshti tied between the legs (same way as Selvam's), never like a skirt"""
    if shirt is not None:
        b=bmesh.new();b.from_mesh(shirt.data);bmesh.ops.delete(b,geom=[q for q in b.verts if q.co.z<s.waist-.012],context='VERTS');b.to_mesh(shirt.data);b.free()
    zc=s.knee-.045;bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,zc),plane_no=(0,0,1),clear_inner=True)
    bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True);bm.normal_update();hk={q:(s.R('upperleg01.'+q),s.R('lowerleg01.'+q)) for q in'LR'};wz=s.waist
    for f in bm.verts:
        q='L' if f.co.x>0 else 'R';a,b=hk[q];t=max(0,min(1,(a.z-f.co.z)/(a.z-b.z)));c=a.lerp(b,t);sg=1 if q=='L' else -1;th=math.atan2(f.co.y-c.y,(f.co.x-c.x)*sg);d=max(0,min(1,(wz-f.co.z)/.25));e=max(0,min(1,(f.co.z-zc)/.10))
        w=.55*math.sin(th*7+(wz-f.co.z)*16)+.45*math.sin(th*15-(wz-f.co.z)*9+1)+.12*math.sin((wz-f.co.z)*50+th*4);f.co+=f.normal*(.006+.0065*w*d+.010*d*(1-abs(2*t-1))*.6);f.co.z+=.018*math.sin(th+.6)*(1-e)
    for f in bm.verts:
        q='L' if f.co.x>0 else 'R';b=hk[q][1];e=1-max(0,min(1,(f.co.z-zc)/.20));k=1-.17*e*e*(3-2*e);f.co.x=b.x+(f.co.x-b.x)*k;f.co.y=b.y+(f.co.y-b.y)*k
    bm.to_mesh(o.data);bm.free();hd=s.body.data.attributes['hid'].data
    for i,q in enumerate(s.body.data.vertices):
        if q.co.z<zc+.07:hd[i].value=0.
    for p in o.data.polygons:p.use_smooth=True
    solid(o,.0028,1,sub=0);s.roll(wz+.004,v,h=.05,t=.013,seed=7);n=46;rows=26;Q=np.zeros((rows,n,3));T2=tree(o)
    for i in range(rows):
        u=i/(rows-1);z=wz-.004-.33*u;wd=.058+.030*u
        for j in range(n):
            k=j/(n-1)*2-1;x=k*wd+.012;h=T2.ray_cast(V((x*.8,-.6,max(z,wz-.24))),V((0,1,0)),1.2);y=h[0].y if h[0] else -.12;Q[i,j]=(x,min(y,-.09)-.012-.011*abs(((k*4.5)%1)-.5)*2-.012*u,z+.022*abs(k)*u)
    f=grid('pleats',Q,False,v);solid(f,.002,1);f['kind']='pleats';s.o.append(f)
def cutshirt(s,sh,z):
    b=bmesh.new();b.from_mesh(sh.data);bmesh.ops.delete(b,geom=[q for q in b.verts if q.co.z<z],context='VERTS');b.to_mesh(sh.data);b.free()
def over(s,sh,f):
    a,b=s.TT,s.T;s.TT=s.T=tree(sh);f();s.TT,s.T=a,b
def stubble(s,grey=0,n=5200,ln=(.0022,.0042),low=.075):
    """short beard on the jaw, chin and upper lip"""
    R=s.R;c=s.mz;q=random.Random(8);roots=[];hy=R('head').y
    for i in range(n):
        a=q.uniform(-1.32,1.32);z=c+q.uniform(-low,.030);dx=math.sin(a);dy=-math.cos(a);o=V((0,hy-.03,z));h=s.T.ray_cast(o+V((dx,dy,0))*.35,V((-dx,-dy,0)),.5)
        if not h[0]:continue
        p,no=h[0],h[1];ax=abs(p.x);up=c+.004+max(0,(ax-.030))*1.05
        if ax<.024 and c-.013<p.z<c-.0005:continue
        if p.z>c+.010 and ax<.045:continue
        if p.z>up and not(ax<.030 and p.z<c+.010):continue
        if p.y>hy-.012 or no.z<-.75:continue
        d=(V((dx*.2,0,-1))+V((q.uniform(-.3,.3),0,0))).normalized();l=q.uniform(*ln);roots.append(([p+no*(.0002+.0009*math.sin(k/3*1.6))+d*l*k/3 for k in range(4)],.0006,d.cross(no).normalized()))
    m=mat(s.n+'beard',col=[c_*(1 if grey else .4) for c_ in s.hc],rough=.9,spec=.05);o=strands('beard',roots,m);o['kind']='head';s.o.append(o);return o
def saree(name,body,dot,border,motif,blouse=None):
    """saree + pallu + blouse colours made fresh"""
    import cloth as C
    n,y,x,w=C.n,C.y,C.x,C.weave()
    c=np.ones((n,n,3))*np.array(body);c[(((x+((y//64)%2)*32)%64-32)**2+(y%64-32)**2)<22]=dot;h=np.zeros((n,n),bool);h[int(.90*n):int(.985*n)]=1;z=(np.abs((x%48)-24)+np.abs(((y-int(.9*n))%int(.085*n))-int(.0425*n)))<20;c[h]=border;c[h&z]=motif;C.sv('saree_'+name,c*w)
    c=np.ones((n,n,3))*np.array(body);c[(((x+((y//40)%2)*32)%64-32)**2+((y%40-20)*1.6)**2)<30]=dot;e=np.minimum(x,n-1-x)<100;c[e]=border;z=(np.abs((x%100)-50)+np.abs((y%50)-25)*1.8)<38;c[e&z]=motif;C.sv('pallu_'+name,c*w);C.sv('blouse_'+name,w*np.array(blouse or motif)*np.ones((n,n,1)))
