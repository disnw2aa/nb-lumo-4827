import bpy,numpy as np,json,cv2,mathutils as mu
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='../find/fish.glb')
O=[o for o in bpy.context.scene.objects if o.type=='MESH' and len(o.data.polygons)>200]
mats={}
for o in O:mats.setdefault(o.data.materials[0].name,[]).append(o)
print({k:len(v) for k,v in mats.items()})
bpy.ops.object.select_all(action='DESELECT')
for o in O:o.select_set(True)
bpy.context.view_layer.objects.active=O[0];bpy.ops.object.join();o=O[0]
ims=[]
for m in o.data.materials:
    im=[n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE'][0];W,H=im.size;p=np.array(im.pixels[:]).reshape(H,W,4)[::-1,:,:3];ims.append(cv2.resize((p[:,:,::-1]*255).clip(0,255).astype('uint8'),(1024,1024),interpolation=cv2.INTER_AREA));print(im.name,W,H,m.name)
if len(ims)==1:ims=ims*2
cv2.imwrite('fish.webp',np.concatenate(ims[:2],1),[cv2.IMWRITE_WEBP_QUALITY,84])
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=1e-4);bpy.ops.object.mode_set(mode='OBJECT')
import bmesh
bm=bmesh.new();bm.from_mesh(o.data);mw=o.matrix_world
bmesh.ops.delete(bm,geom=[v for v in bm.verts if (mw@v.co).x>4.2 and (mw@v.co).z<-2.0],context='VERTS');bm.to_mesh(o.data);bm.free()
md=o.modifiers.new('d','DECIMATE');md.ratio=11000/len(o.data.polygons)
m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));m.transform(o.matrix_world);m.calc_loop_triangles()
P=np.array([v.co[:] for v in m.vertices]);uvd=m.uv_layers.active.data;V=[];F=[];K={}
for t in m.loop_triangles:
    f=[]
    for li in t.loops:
        vi=m.loops[li].vertex_index;u=uvd[li].uv;k=(vi,round(u[0],4),round(u[1],4),t.material_index)
        if k not in K:K[k]=len(V);V.append((vi,((u[0]%1.0001)*.5+.5*min(1,t.material_index),1-(u[1]%1.0001))))
        f.append(K[k])
    F.append(f)
lo,hi=P.min(0),P.max(0);print(lo,hi,len(V),len(F))
vi=np.array([v[0] for v in V]);p=P[vi];c=(lo+hi)/2;L=hi[0]-lo[0]
q=np.stack([ (p[:,1]-c[1]),(p[:,2]-c[2]),-(p[:,0]-c[0])],1)/L   # head +z, up y  (mirror check: x=y_b,y=z_b,z=-x_b det?)
F=np.array(F);M=np.array([[0,1,0],[0,0,1],[-1,0,0]]);print('det',np.linalg.det(M))
if np.linalg.det(M)<0:F=F[:,::-1]
fn=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]]);u,inv=np.unique(vi,return_inverse=True);ac=np.zeros((len(u),3))
for k in range(3):np.add.at(ac,inv[F[:,k]],fn)
nn=ac[inv];nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12)
m_=abs(q).max();hd=json.dumps(dict(n=len(q),f=len(F),s=float(m_/32767),J=None,h=1)).encode();hd+=b' '*((-len(hd)-4)%4)
b=len(hd).to_bytes(4,'little')+hd+np.round(q/m_*32767).astype('<i2').tobytes();b+=b'\0'*(-len(b)%4)
b+=np.round(np.array([v[1] for v in V])*65535).clip(0,65535).astype('<u2').tobytes()+np.concatenate([np.round(nn*127).astype('i1'),np.zeros((len(q),1),'i1')],1).tobytes()+F.astype('<u2').tobytes()
open('fish.bin','wb').write(b);print(len(b))
