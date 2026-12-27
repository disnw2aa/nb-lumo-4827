# smooths the fold at the neck of the duckling: python3 baby_smooth.py IN OUT
import sys,struct,json,numpy as np
b=open(sys.argv[1],'rb').read();hl=struct.unpack('<I',b[:4])[0];h=json.loads(b[4:4+hl]);n=h['n'];o=4+hl
P=np.frombuffer(b,'<i2',n*3,o).reshape(n,3).astype(float)*h['s'];op=o;o+=n*6;o+=(4-o%4)%4;o+=n*4;on=o;o+=n*4
SI=np.frombuffer(b,'u1',n*4,o).reshape(n,4);o+=n*4;SW=np.frombuffer(b,'u1',n*4,o).reshape(n,4)/255;o+=n*4
F=np.frombuffer(b,'<u2',h['f']*3,o).reshape(-1,3).astype(int)
key=np.round(P/2e-5).astype(int);_,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.ravel();m=inv.max()+1
Q=np.zeros((m,3));c=np.zeros(m);np.add.at(Q,inv,P);np.add.at(c,inv,1);Q/=c[:,None]
E=np.unique(np.sort(np.concatenate([inv[F[:,[0,1]]],inv[F[:,[1,2]]],inv[F[:,[2,0]]]]),1),axis=0);E=E[E[:,0]!=E[:,1]]
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
w=ss(.066,.084,Q[:,1])*(1-ss(.128,.146,Q[:,1]))*(1-ss(.050,.060,Q[:,2]))
deg=np.zeros(m);np.add.at(deg,E[:,0],1);np.add.at(deg,E[:,1],1)
Q0=Q.copy()
for it in range(int(sys.argv[3]) if len(sys.argv)>3 else 160):
    A=np.zeros_like(Q);np.add.at(A,E[:,0],Q[E[:,1]]);np.add.at(A,E[:,1],Q[E[:,0]]);Q=Q+(A/np.maximum(deg,1)[:,None]-Q)*(w*.6)[:,None]
print('moved mm',np.abs(Q-Q0).max()*1000)
f=inv[F];fn=np.cross(Q[f[:,1]]-Q[f[:,0]],Q[f[:,2]]-Q[f[:,0]]);N=np.zeros((m,3))
for k in range(3):np.add.at(N,f[:,k],fn)
N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
out=bytearray(b);out[op:op+n*6]=np.round(Q[inv]/h['s']).clip(-32767,32767).astype('<i2').tobytes()
nn=np.concatenate([np.round(N[inv]*127).astype('i1'),np.zeros((n,1),'i1')],1);out[on:on+n*4]=nn.tobytes();open(sys.argv[2],'wb').write(out)
