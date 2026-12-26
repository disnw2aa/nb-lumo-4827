# finds the flap loop of the flying bird and bakes it as vertex frames (body kept still)
import bpy,numpy as np,mathutils as M,json
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='../dl/fly.glb');o=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.polygons)>1000][0];s=bpy.context.scene;s.render.fps=24
F=[]
for f in range(0,193):
    s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);me=e.to_mesh();v=np.array([(e.matrix_world@q.co)[:] for q in me.vertices]);F.append(v)
F=np.array(F);v0=F[0];c=(v0.min(0)+v0.max(0))/2;L=np.ptp(F[24],axis=0)[1]
# body = vertices whose distances to each other hardly change
mid=np.abs(v0[:,0]-c[0])<.18;body=np.where(mid)[0]
ref=F[24][body]-F[24][body].mean(0);A=[]
for v in F:
    b=v[body];m=b.mean(0);U,_,Vt=np.linalg.svd((b-m).T@ref);R=(U@np.diag([1,1,np.linalg.det(U@Vt)])@Vt);A.append((v-m)@R)
A=np.array(A)*.62/2.4
D=[np.abs(A[i]-A[24]).mean() for i in range(193)];print('dist',[round(x*1000) for x in D])
tip=A[:,A[24][:,0].argmax(),2];print('tip z',[round(x*100) for x in tip])
np.save('flap.npy',A.astype('f4'))
import sys;sys.path.insert(0,'.')
from glb import save
fr=[94+round(46*i/16) for i in range(16)];B=A[fr].copy()
# close the loop
d=(A[140]-A[94]);
for i in range(16):B[i]-=d*(i/16)
rest=A[24];sw=lambda v:np.stack([v[...,0],v[...,2],-v[...,1]],-1)
me=o.data;uv=me.uv_layers.active.data;key={};idx=[];uvs=[];vi=[]
for p in me.polygons:
    ii=[]
    for l in p.loop_indices:
        k=(me.loops[l].vertex_index,round(uv[l].uv[0],5),round(uv[l].uv[1],5))
        if k not in key:key[k]=len(vi);vi.append(k[0]);uvs.append((k[1],1-k[2]))
        ii.append(key[k])
    for a in range(1,len(ii)-1):idx.append((ii[0],ii[a],ii[a+1]))
vi=np.array(vi);R_=sw(rest)[vi];n=np.zeros_like(R_);n[:,1]=1
save('flyrest.glb',{'flyrest':dict(v=R_,f=np.array(idx),n=n,uv=np.array(uvs))})
Q=np.round(sw(B)[:,vi]*16000).astype('<i2');open('flap.bin','wb').write(np.array([16,len(vi)],'<i4').tobytes()+Q.tobytes())
v=R_;hd=v[np.abs(v[:,0])<.09]
print('beak',v[(np.abs(v[:,0])<.05)][v[(np.abs(v[:,0])<.05)][:,2].argmax()].round(3))
for z in np.arange(0,.32,.02):
    q=hd[abs(hd[:,2]-z)<.012]
    if len(q):print(round(z,2),q[:,1].min().round(3),q[:,1].max().round(3),abs(q[:,0]).max().round(3),end=' | ')
print(len(vi),len(idx))
