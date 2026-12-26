# static birds, 0.6 long (15 cm x 4), beak towards +z, feet at y=0. frames of the flying one
import bpy,bmesh,sys,numpy as np,mathutils as M
def go(f,out,frames,strip=None):
    for fr in frames:
        bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f);bpy.context.scene.frame_set(fr);dg=bpy.context.evaluated_depsgraph_get()
        o=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.polygons)>1000][0];me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(o.matrix_world);n=bpy.data.objects.new('bird',me);bpy.context.collection.objects.link(n)
        v=np.array([q.co for q in me.vertices]);lo,hi=v.min(0),v.max(0);print(fr,(hi-lo).round(2));s=.62/ (strip or (hi-lo)[1]);c=(lo+hi)/2;z0=lo[2] if strip is None else c[2]
        me.transform(M.Matrix.Scale(s,4)@M.Matrix.Translation(-M.Vector((c[0],c[1],z0))))
        for x in list(bpy.data.objects):
            if x!=n:bpy.data.objects.remove(x)
        for p in me.polygons:p.use_smooth=True
        for im in bpy.data.images:
            if im.size[0]>1024:im.scale(1024,1024)
        bpy.ops.export_scene.gltf(filepath=out%fr,export_animations=False,export_image_format='JPEG',export_yup=True)
go('../dl/robin.glb','robin%d.glb',[1]);go('../dl/fly.glb','fly%03d.glb',list(range(0,48,6)),strip=2.4)
