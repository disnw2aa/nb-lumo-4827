const wdM=(c,k="",o={})=>gm("fw"+c+k,()=>stone(c,{tex:"wood",scale:1.1,rough:.72,lk:4.4,local:true,streak:0,bump:.012,grime:.45,ns:.6,...o}));
const bamM=()=>gm("bam",()=>stone("#c2a456",{tex:"wood",scale:.7,rough:.45,lk:4.4,local:true,streak:0,bump:.004,grime:.5}));
const bam=(p,a,b,r=.03)=>{const A=V(...a),B=V(...b),L=A.distanceTo(B),n=Math.max(2,Math.round(L/.32));const pr=[];for(let i=0;i<=n;i++){const y=i/n*L;pr.push([r*.94,Math.max(0,y-.018)],[r*1.12,y],[r*.94,Math.min(L,y+.018)]);}const m=mesh(lathe(pr.map(q=>q),14),bamM(),...a,p);m.quaternion.setFromUnitVectors(V(0,1,0),B.sub(A).normalize());return m;};
const eggG=()=>gm("eggG",()=>{const g=new T.SphereGeometry(1,40,28),a=g.attributes.position;for(let i=0;i<a.count;i++){const y=a.getY(i),k=1-.13*y-.03*y*y;a.setXYZ(i,a.getX(i)*k,y*1.32,a.getZ(i)*k);}g.computeVertexNormals();return g;});
const eggM=(c="#eef3ea")=>gm("eggM"+c,()=>stone(c,{tex:"painted",scale:7,rough:.42,lk:4.8,grime:.10,local:true,streak:0,bump:.001,ns:.12}));
const EGC=["#f0f2e6","#dfeee9","#f6f1e4","#d3e6e2"];
const egg=(p,x,y,z,rx=PI/2,rz=0,ry=0,s=.026,c=0)=>{const m=mesh(eggG(),eggM(EGC[c%4]),x,y,z,p);m.scale.setScalar(s);m.rotation.set(rx,ry,rz,"YXZ");return m;};
