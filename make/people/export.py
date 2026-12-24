"""python3 export.py name ...  -> out/name.glb : light, one-piece-per-material file for the HTML video"""
import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from lib import *
from PIL import Image
os.makedirs('out',exist_ok=True)
# skin looks darker in the outdoor light of the videos: this makes it medium brown there (selvam gets it in life.js)
OUT=dict(selvam=1,selvam_shirt=1,kutty=1,selvi=1.3,meena=1.25,paatti=1.3)
def tint(m,cache={}):
    n=m.node_tree.nodes;p=[x for x in n if x.type=='BSDF_PRINCIPLED'][0];im=[x for x in n if x.type=='TEX_IMAGE' and x.image and x.image.colorspace_settings.name!='Non-Color'];mx=[x for x in n if x.type=='MIX'];mp=[x for x in n if x.type=='MAPPING']
    mul=list(mx[0].inputs[7].default_value)[:3] if mx else [1,1,1];alpha=p.inputs['Alpha'].is_linked;q=bpy.data.materials.new('x_'+m.name);q.use_fake_user=True;q.use_nodes=True;b=[x for x in q.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0];b.inputs['Roughness'].default_value=p.inputs['Roughness'].default_value;b.inputs['Metallic'].default_value=p.inputs['Metallic'].default_value;b.inputs['Base Color'].default_value=p.inputs['Base Color'].default_value
    if im:
        f=bpy.path.abspath(im[0].image.filepath);a=Image.open(f).convert('RGBA');size=1024 if('skin' in m.name or 'suit' in m.name) else 512;a=a.resize((size,size),Image.LANCZOS);x=np.asarray(a).astype(np.float32)/255;l=np.where(x[...,:3]<=.04045,x[...,:3]/12.92,((x[...,:3]+.055)/1.055)**2.4)*np.array(mul)*(OUT.get(m.name[:-4],1.5) if m.name.endswith('skin') else 1);s=np.where(l<=.0031308,l*12.92,1.055*np.clip(l,0,None)**(1/2.4)-.055);x[...,:3]=np.clip(s,0,1);o='out/tx_'+''.join(c if c.isalnum() else '_' for c in m.name)+('.png' if alpha else '.jpg');y=Image.fromarray((x*255).astype('u1'));(y if alpha else y.convert('RGB')).save(o,**({} if alpha else dict(quality=88)))
        t=q.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.abspath(o));q.node_tree.links.new(t.outputs[0],b.inputs['Base Color'])
        if alpha:q.node_tree.links.new(t.outputs[1],b.inputs['Alpha'])
    return q,(tuple(mp[0].inputs['Scale'].default_value)[:2] if mp else None)
for name in(sys.argv[1:] if __name__=='__main__' else []):
    reset();bpy.ops.wm.open_mainfile(filepath=name+'.blend');M2={};obs=[o for o in bpy.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0]]
    keep=[]
    for o in obs:
        m=o.data.materials[0]
        if m.name.startswith('gnd'):continue
        for md in list(o.modifiers):
            if md.type in('CLOTH','COLLISION'):o.modifiers.remove(md);continue
            if md.type=='SUBSURF':md.levels=0
        n=bake(o);me=n.data
        if m.name not in M2:M2[m.name]=tint(m)
        q,sc=M2[m.name]
        if me.uv_layers:
            uv=me.uv_layers.active.data
            if sc:
                for u in uv:u.uv=(u.uv[0]*sc[0],u.uv[1]*sc[1])
            for l in list(me.uv_layers):
                if l!=me.uv_layers.active:me.uv_layers.remove(l)
        for a in list(me.color_attributes):me.color_attributes.remove(a)
        me.materials.clear();me.materials.append(q);cnt=len(me.polygons);lim=26000
        if cnt>lim and 'mou' not in m.name:
            d=n.modifiers.new('d','DECIMATE');d.ratio=lim/cnt;k=bake(n);bpy.data.objects.remove(n);n=k
        n.name=name+'__'+m.name;keep.append(n)
    act(keep[0]);[o.select_set(True) for o in keep];tri=sum(len(p.vertices)-2 for o in keep for p in o.data.polygons)
    bpy.ops.export_scene.gltf(filepath=f'out/{name}.glb',export_format='GLB',use_selection=True,export_apply=True,export_image_format='WEBP',export_image_quality=82,export_animations=False,export_yup=True);print('OUT',name,tri,os.path.getsize(f'out/{name}.glb')/1e6)
