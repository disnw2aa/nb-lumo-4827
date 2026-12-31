import bpy,numpy as np
from mathutils import Vector as V
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/home/claude/sp/dl/cat.glb',merge_vertices=True)
S=bpy.context.scene
arm=[o for o in S.objects if o.type=='ARMATURE'][0];ms=[o for o in S.objects if o.type=='MESH' and o.find_armature()]
print([ (o.name,o.type,o.parent and o.parent.name) for o in S.objects])
act=arm.animation_data.action if arm.animation_data and arm.animation_data.action else bpy.data.actions[0];print(act.name,act.frame_range,S.render.fps)
n0,n1=map(int,act.frame_range)
big=max(ms,key=lambda o:len(o.data.vertices))
F={}
for f in range(n0,n1+1,2):
    S.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();e=big.evaluated_get(dg);me=e.to_mesh();P=np.array([e.matrix_world@v.co for v in me.vertices]);F[f]=P;e.to_mesh_clear()
P=F[n0];print('size',P.min(0),P.max(0))

R=[]
for b in arm.data.bones:
    if b.children:continue
    Z=[];Y=[]
    for f in range(n0,n1+1,2):
        S.frame_set(f);p=arm.matrix_world@arm.pose.bones[b.name].tail;Z.append(round(p.z,3));Y.append(round(p.y,3));x=p.x
    if min(Z)<-.7:print(b.name,'x',round(x,2));print(' z',Z);print(' y',Y)
for f in F:print(f,round(float(F[f][:,2].min()),3),end=' ')
for b in arm.data.bones:
    if b.name.replace('.','')[4:7] in('017','021','025','029','033','019','023','027','031','035'):print(b.name,[c.name for c in b.children],[round(v,2) for v in arm.matrix_world@b.head_local])
for m in S.objects:
    if m.type!='MESH':continue
    print(m.name,len(m.data.vertices),len(m.data.polygons),[a.name for a in m.modifiers],[x.name for x in m.data.materials],len(m.vertex_groups))
    if m.name in('Mesh.002_0','Mesh.003_0'):
        d=m.modifiers.new('s','SUBSURF');d.levels=1;d.subdivision_type='CATMULL_CLARK';d.boundary_smooth='PRESERVE_CORNERS'
        with bpy.context.temp_override(object=m,active_object=m):
            bpy.ops.object.modifier_move_to_index(modifier='s',index=0);bpy.ops.object.modifier_apply(modifier='s')
        m.data.polygons.foreach_set('use_smooth',[True]*len(m.data.polygons));print(' now',len(m.data.polygons))
S.frame_set(n0)
i=S.objects.get('Icosphere')
if i:bpy.data.objects.remove(i)
bpy.ops.export_scene.gltf(filepath='/home/claude/pw/cat2.glb',export_format='GLB',export_animations=True,export_yup=True,export_skins=True,export_animation_mode='ACTIONS')
