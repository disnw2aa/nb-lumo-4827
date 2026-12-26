import bpy
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='../find/fox.glb')
S=bpy.context.scene
for o in list(S.objects):
    if o.name.startswith('Ico'):bpy.data.objects.remove(o)
for o in S.objects:
    ad=o.animation_data
    if not ad:continue
    for t in ad.nla_tracks:
        k=[x.action.name for x in t.strips];t.mute=True
        if 'foxx' in k:
            sl=t.strips[0].action_slot;ad.action=bpy.data.actions['foxx']
            if sl:ad.action_slot=sl
S.frame_set(396)
for im in bpy.data.images:
    print(im.name,im.size[:])
    if im.size[0]>1024:im.scale(1024,1024)
bpy.ops.export_scene.gltf(filepath='fox0.glb',export_animations=False,export_rest_position_armature=False,export_image_format='WEBP',export_image_quality=84)
