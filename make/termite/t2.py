import bpy,bmesh,numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='/home/claude/tm/term.glb')
ms=[o for o in bpy.context.scene.objects if o.type=='MESH']
bm=bmesh.new()
for k,o in enumerate(ms):
    me=o.data.copy();me.transform(o.matrix_world);n=len(bm.faces);bm.from_mesh(me);bm.faces.ensure_lookup_table()
    mi={'Standard77352B':0,'StandardD87729':1,'StandardF5A331':2}[o.data.materials[0].name]
    for f in bm.faces[n:]:f.material_index=mi
bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0006);bm.verts.ensure_lookup_table()
seen=[-1]*len(bm.verts);C=[]
for v in bm.verts:
    if seen[v.index]>=0:continue
    st=[v];seen[v.index]=len(C);L=[]
    while st:
        q=st.pop();L.append(q.index)
        for e in q.link_edges:
            w=e.other_vert(q)
            if seen[w.index]<0:seen[w.index]=len(C);st.append(w)
    C.append(L)
P=np.array([v.co for v in bm.verts])
for i,L in enumerate(C):
    q=P[L];m=bm.verts[L[0]].link_faces[0].material_index if bm.verts[L[0]].link_faces else -1;print(i,len(L),m,q.mean(0).round(2),q.min(0).round(2),q.max(0).round(2))
