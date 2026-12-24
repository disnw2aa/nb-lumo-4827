import bpy,addon_utils,bmesh,math,sys,os,glob,random
import numpy as np
from mathutils import Vector as V,Matrix as M
from mathutils.bvhtree import BVHTree
import logging,io,contextlib
addon_utils.enable('bl_ext.user_default.mpfb',default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService as H
from bl_ext.user_default.mpfb.services.targetservice import TargetService as TS
from bl_ext.user_default.mpfb.services.locationservice import LocationService as L
W=os.environ.get('PPL','/home/claude/ppl').rstrip('/')+'/'   # work folder made by setup.sh
D=W+'dl/'
def fd(n,ext='*.mhclo'):
    g=glob.glob(D+'sys/*/'+n+'/'+ext)+glob.glob(D+'ext/*/*/'+n+'/'+ext);assert g,n;return g[0]
def reset():
    for o in list(bpy.data.objects):bpy.data.objects.remove(o)
def act(o):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
def human(macro,targets={}):
    b=H.create_human(mask_helpers=False,detailed_helpers=True,extra_vertex_groups=True,feet_on_ground=True,scale=.1,macro_detail_dict=macro)
    for t,w in targets.items():
        p=glob.glob(D+'mpfb2/src/mpfb/data/targets/*/'+t+'.target.gz')+glob.glob(D+'mpfb2/src/mpfb/data/targets/expression/units/caucasian/'+t+'.target.gz');assert p,t
        TS.load_target(b,p[0],weight=w,name=t)
    return b
def mat(name,col=(.8,.8,.8),tex=None,rough=.6,alpha=False,sss=0,nor=None,mul=None,spec=.4,tile=None,sheen=0):
    m=bpy.data.materials.new(name);m.use_fake_user=True;m.use_nodes=True;n=m.node_tree;p=[x for x in n.nodes if x.type=='BSDF_PRINCIPLED'][0];p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=spec;p.inputs['Base Color'].default_value=(*col,1)
    if tex:
        t=n.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(tex,check_existing=True);out=t.outputs['Color']
        if tile:
            uv=n.nodes.new('ShaderNodeTexCoord');mp=n.nodes.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(*tile,1);n.links.new(uv.outputs['UV'],mp.inputs[0]);n.links.new(mp.outputs[0],t.inputs[0])
        if mul:
            x=n.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;n.links.new(out,x.inputs[6]);x.inputs[7].default_value=(*mul,1);out=x.outputs[2]
        n.links.new(out,p.inputs['Base Color'])
        if alpha:n.links.new(t.outputs['Alpha'],p.inputs['Alpha'])
    if nor:
        t=n.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(nor,check_existing=True);t.image.colorspace_settings.name='Non-Color';q=n.nodes.new('ShaderNodeNormalMap');n.links.new(t.outputs[0],q.inputs['Color']);n.links.new(q.outputs[0],p.inputs['Normal'])
    if sss:p.inputs['Subsurface Weight'].default_value=sss;p.inputs['Subsurface Radius'].default_value=(1,.35,.2);p.inputs['Subsurface Scale'].default_value=.006
    if sheen:p.inputs['Sheen Weight'].default_value=sheen
    return m
def setm(o,m):
    o.data.materials.clear();o.data.materials.append(m)
def skin(src,out,target,gam=1.12):
    """recolour a free skin photo to a brown South Indian tone, keeping its pores and shading"""
    from PIL import Image
    im=Image.open(src).convert('RGB').resize((2048,2048),Image.LANCZOS);a=np.asarray(im).astype(np.float32)/255
    c=a[900:1150,900:1150].reshape(-1,3);w=a.reshape(-1,3);w=w[(w.max(1)>.45)&(w[:,0]>w[:,2])];mu=np.median(w,0)
    l=(a/mu)**gam;t=np.array(target,np.float32)/255;b=np.clip(l*t,0,1)
    Image.fromarray((b*255).astype(np.uint8)).save(out,quality=93);return out
def asset(n,b,typ,m=None,sub=1):
    o=H.add_mhclo_asset(fd(n),b,asset_type=typ,subdiv_levels=sub,material_type='NONE' if m else 'MAKESKIN',set_up_rigging=True,interpolate_weights=True,import_subrig=False,import_weights=True)
    if m:setm(o,m)
    return o
def bake(o,keep=True):
    """evaluated mesh as a new plain object"""
    dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg);n=bpy.data.objects.new(o.name+'_b',me);n.matrix_world=o.matrix_world;bpy.context.scene.collection.objects.link(n);return n
def grid(name,P,closed,m,uvs=None):
    """P: rows x cols x 3"""
    r,c,_=P.shape;f=[];cc=c if closed else c-1
    for i in range(r-1):
        for j in range(cc):f.append((i*c+j,i*c+(j+1)%c,(i+1)*c+(j+1)%c,(i+1)*c+j))
    me=bpy.data.meshes.new(name);me.from_pydata(P.reshape(-1,3).tolist(),[],f);uv=me.uv_layers.new(name='UVMap');k=0
    for i in range(r-1):
        for j in range(cc):
            for a,b in((i,j),(i,j+1),(i+1,j+1),(i+1,j)):uv.data[k].uv=(b/cc,1-a/(r-1));k+=1
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);o.data.materials.append(m)
    if np.allclose(P[0],P[-1]):
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    return o
def tree(o,flt=None):
    me=o.data;w=o.matrix_world;vs=[w@v.co for v in me.vertices];fs=[tuple(p.vertices) for p in me.polygons if flt is None or flt(p)];return BVHTree.FromPolygons(vs,fs)
def hull(T,th,z,c,R=.9):
    d=V((math.cos(th),math.sin(th),0));h=T.ray_cast(V((c[0],c[1],z))+d*R,-d,R*1.2);return (V((c[0],c[1],z))-h[0]).length if h[0] else None
def bw(o,names):
    """vertex mask: total weight on the bones whose name starts with one of names"""
    idx={g.index for g in o.vertex_groups if any(g.name.startswith(n) for n in names)};return np.array([sum(g.weight for g in v.groups if g.group in idx) for v in o.data.vertices])
def solid(o,t=.003,off=1,sub=1):
    m=o.modifiers.new('s','SOLIDIFY');m.thickness=t;m.offset=off
    if sub:q=o.modifiers.new('ss','SUBSURF');q.levels=q.render_levels=sub
def cloth(o,pin,col,frames=40,q=6,mass=.25,bend=.4,stiff=12,dist=.006,selfc=False):
    g=o.vertex_groups.new(name='pin')
    for i,w in enumerate(pin):
        if w>0:g.add([i],float(w),'REPLACE')
    c=o.modifiers.new('c','CLOTH');s=c.settings;s.quality=q;s.mass=mass;s.tension_stiffness=s.compression_stiffness=stiff;s.shear_stiffness=5;s.bending_stiffness=bend;s.vertex_group_mass='pin';s.air_damping=2;c.collision_settings.distance_min=dist;c.collision_settings.collision_quality=3;c.collision_settings.use_self_collision=selfc;c.collision_settings.self_distance_min=.004
    if 'co' not in col.modifiers:
        k=col.modifiers.new('co','COLLISION');col.collision.thickness_outer=dist;col.collision.cloth_friction=8
    sc=bpy.context.scene;sc.frame_start=1;sc.frame_end=frames;c.point_cache.frame_end=frames
    for f in range(1,frames+1):sc.frame_set(f)
    n=bake(o);bpy.data.objects.remove(o);sc.frame_set(1);return n
def strands(name,roots,m,seg=4):
    """thin tapered hairs: list of (points, width)"""
    vs,fs=[],[]
    for pts,w,side in roots:
        k=len(vs);n=len(pts)
        for i,p in enumerate(pts):
            t=w*(1-(i/(n-1))**2*.92);vs+=[p-side*t,p+side*t]
        for i in range(n-1):fs.append((k+2*i,k+2*i+1,k+2*i+3,k+2*i+2))
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in vs],[],fs);o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);me.materials.append(m)
    for p in me.polygons:p.use_smooth=True
    return o
