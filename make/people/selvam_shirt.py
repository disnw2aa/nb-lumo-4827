from common import *
reset()
s=Ch('selvam_shirt',dict(gender=1.,age=.66,muscle=.72,weight=.42,proportions=.50,height=.44,cupsize=.5,firmness=.45,race=dict(asian=.2,caucasian=.52,african=.28)),{'mouth-angles-up':.35,'nose-flaring-incr':.45,'nose-hump-incr':.15,'chin-width-incr':.25},SK+'middleage_asian_male/middleage_lightskinned_male_diffuse2.png',tuple(int(q) for q in os.environ.get('TONE','122,81,56').split(',')),hair=os.environ.get('HAIR','short01'),brow='eyebrow012',lash='eyelashes01',haircol=(.016,.013,.011))
K=(.96,.91,.80);v=cl('veshti',(2.2,2.2),k=K)
s.wear('toigo_harem_pants',v,sub=1)
s.wear('namuhekam_male_polo_shirt',cl('veshti',(6,6),k=(.50,.66,.88)))
s.pose();s.mz=s.R('oris05').z
# plain combed hair, close to the head
hr=s.o[4].data;zs=[q.co.z for q in hr.vertices];z1=max(zs);cx=0.;cy=sum(q.co.y for q in hr.vertices)/len(zs)
for q in hr.vertices:
    t=max(0,min(1,(q.co.z-(z1-.115))/.10));t=t*t*(3-2*t);q.co.z+=.002*t
# eyes: dark brown, less sky shine
for n_ in bpy.data.materials['selvam_shirteye'].node_tree.nodes:
    if n_.type=='BSDF_PRINCIPLED':n_.inputs['Specular IOR Level'].default_value=.10;n_.inputs['Roughness'].default_value=.22
# veshti tied between the legs: each leg wrapped on its own, ends under the knee, folds running down and round
bs=bmesh.new();bs.from_mesh(s.co[1].data);bmesh.ops.delete(bs,geom=[q for q in bs.verts if q.co.z<s.waist-.012],context='VERTS');bs.to_mesh(s.co[1].data);bs.free()
o=s.co[0];zc=s.knee-.045;bm=bmesh.new();bm.from_mesh(o.data)
bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,zc),plane_no=(0,0,1),clear_inner=True)
bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True);bm.normal_update()
hk={q:(s.R('upperleg01.'+q),s.R('lowerleg01.'+q)) for q in'LR'};wz=s.waist
for f in bm.verts:
    q='L' if f.co.x>0 else 'R';a,b=hk[q];t=max(0,min(1,(a.z-f.co.z)/(a.z-b.z)));c=a.lerp(b,t);sg=1 if q=='L' else -1
    th=math.atan2(f.co.y-c.y,(f.co.x-c.x)*sg);d=max(0,min(1,(wz-f.co.z)/.25));e=max(0,min(1,(f.co.z-zc)/.10))
    w=.55*math.sin(th*7+(wz-f.co.z)*16)+.45*math.sin(th*15-(wz-f.co.z)*9+1)+.12*math.sin((wz-f.co.z)*50+th*4)
    f.co+=f.normal*(.006+.0065*w*d+.010*d*(1-abs(2*t-1))*.6)
    f.co.z+=.018*math.sin(th*1+.6)*(1-e)
for f in bm.verts:
    q='L' if f.co.x>0 else 'R';b=hk[q][1];e=1-max(0,min(1,(f.co.z-zc)/.20));k_=1-.17*e*e*(3-2*e);f.co.x=b.x+(f.co.x-b.x)*k_;f.co.y=b.y+(f.co.y-b.y)*k_
bm.to_mesh(o.data);bm.free()
hd=s.body.data.attributes['hid'].data
for i,q_ in enumerate(s.body.data.vertices):
    if q_.co.z<zc+.07:hd[i].value=0.
for p in o.data.polygons:p.use_smooth=True
solid(o,.0028,1,sub=0)
s.roll(wz+.004,v,h=.05,t=.013,seed=7)
# pleated front end, tucked at the waist
n=46;rows=26;P=np.zeros((rows,n,3));T2=tree(o)
for i in range(rows):
    u=i/(rows-1);z=wz-.004-.33*u+0;wd=.058+.030*u
    for j in range(n):
        k=j/(n-1)*2-1;x=k*wd+.012;h=T2.ray_cast(V((x*.8,-.6,max(z,wz-.24))),V((0,1,0)),1.2);y=h[0].y if h[0] else -.12
        P[i,j]=(x,min(y,-.09)-.012-.011*abs(((k*4.5)%1)-.5)*2-.012*u,z+.022*abs(k)*u)
f=grid('pleats',P,False,v);solid(f,.002,1);f['kind']='pleats';s.o.append(f)
TT0=s.TT;s.TT=tree(s.co[1]);T0=s.T;s.T=s.TT
towel(s,cl('veshti_border',(1,1),k=(.20,.50,.22)),side=1,w=.115,l0=.37,l1=.33);s.o[-1]['kind']='towel'
s.TT=TT0;s.T=T0
s.moustache()
fin(s)
