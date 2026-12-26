import numpy as np,json,struct
def save(path,parts):
    """parts: {name:dict(v,f,c,n,uv)}"""
    J=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],accessors=[],bufferViews=[],buffers=[]);B=b''
    def add(a,t,ct,tg):
        nonlocal B
        b=a.tobytes();b+=b'\0'*(-len(b)%4);J['bufferViews'].append(dict(buffer=0,byteOffset=len(B),byteLength=len(b),target=tg));B+=b
        ac=dict(bufferView=len(J['bufferViews'])-1,componentType=ct,count=len(a),type=t)
        if t=='VEC3' and ct==5126:ac.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        J['accessors'].append(ac);return len(J['accessors'])-1
    for i,(n,p) in enumerate(parts.items()):
        at={'POSITION':add(p['v'].astype('f4'),'VEC3',5126,34962),'NORMAL':add(p['n'].astype('f4'),'VEC3',5126,34962)}
        if 'uv' in p:at['TEXCOORD_0']=add(p['uv'].astype('f4'),'VEC2',5126,34962)
        if 'c' in p:at['COLOR_0']=add(np.c_[p['c'],np.ones(len(p['c']))].astype('f4'),'VEC4',5126,34962)
        ix=add(p['f'].astype('u4').ravel(),'SCALAR',5125,34963)
        J['materials'].append(dict(name=n));J['meshes'].append(dict(primitives=[dict(attributes=at,indices=ix,material=i)]));J['nodes'].append(dict(name=n,mesh=i));J['scenes'][0]['nodes'].append(i)
    J['buffers']=[dict(byteLength=len(B))];j=json.dumps(J).encode();j+=b' '*(-len(j)%4)
    open(path,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(B))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(B),b'BIN\0')+B)
def normals(v,f):
    n=np.zeros_like(v);t=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for k in range(3):np.add.at(n,f[:,k],t)
    return n/np.maximum(1e-12,np.linalg.norm(n,axis=1,keepdims=True))
def lin(h):
    c=np.array([int(h[i:i+2],16)/255 for i in(1,3,5)]);return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def join(L):
    o={};k=0;F=[]
    for p in L:F.append(p['f']+k);k+=len(p['v'])
    for q in L[0]:o[q]=np.concatenate(F) if q=='f' else np.concatenate([p[q] for p in L])
    return o
