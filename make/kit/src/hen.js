/* hen with bones, moved by code. c_hen.bin: make/hen from the scan "Chicken" by pooiloui2 (Sketchfab, CC BY 4.0, changed): name it in the description.
 hen(FX,parent,P,{c:"brown|dark|gold|white",s:size,far:1}) P(t)->{x,y,z,ry, m:"stand|walk|sit", ph (steps cycles), peck 0..1, py (ground height for the beak), scr 0..1, look, up (neck up), pit, roll, sleep 0..1, vis}. 1 cycle = HSTEP metres */
import {T,PI,V,lerp,clamp,sm,group} from "./lib.js";
const D={},XT={};export const HSTEP=.23;
const buf=s=>Uint8Array.from(atob(s.split(",")[1]),c=>c.charCodeAt(0)).buffer;
const dec=b=>{const dv=new DataView(b),hl=dv.getUint32(0,true),h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,hl)));let o=4+hl;const n=h.n,g=new T.BufferGeometry(),P=new Int16Array(b,o,n*3),A=new Float32Array(n*3);for(let i=0;i<n*3;i++)A[i]=P[i]*h.s;o+=n*6;o+=(4-o%4)%4;g.setAttribute("position",new T.BufferAttribute(A,3));g.setAttribute("uv",new T.BufferAttribute(new Uint16Array(b,o,n*2),2,true));o+=n*4;const N4=new Int8Array(b,o,n*4),N=new Int8Array(n*3);for(let i=0;i<n;i++)for(let k=0;k<3;k++)N[i*3+k]=N4[i*4+k];g.setAttribute("normal",new T.BufferAttribute(N,3,true));o+=n*4;g.setAttribute("skinIndex",new T.BufferAttribute(new Uint8Array(b,o,n*4),4));o+=n*4;g.setAttribute("skinWeight",new T.BufferAttribute(new Uint8Array(b,o,n*4),4,true));o+=n*4;g.setIndex(new T.BufferAttribute(new Uint16Array(b.slice(o,o+h.f*6)),1));return{g,h};};
export async function loadHen(){const X=window.ASSETS.x;if(!X||!X.c_hen)return;D.near=dec(buf(X.c_hen));D.far=dec(buf(X.c_henL));const L=new T.TextureLoader();for(const k of["brown","dark","gold","white"]){const t=await L.loadAsync(X["c_"+k].replace("application/octet-stream","image/webp"));t.flipY=false;t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;XT[k]=t;}}
const MM={};const hm=k=>MM[k]||(MM[k]=new T.MeshStandardMaterial({map:XT[k],roughness:.74,envMapIntensity:.9,side:T.DoubleSide,color:{brown:"#f4e6da",dark:"#ffffff",gold:"#efe2d4",white:"#f6f2ea"}[k]}));
const NM=["body","n1","n2","head","tail","tL","sL","fL","tR","sR","fR"],XA=V(1,0,0);
export function hen(FX,p,P,o={}){const S=D[o.far?"far":"near"],J=S.h.J,g=group(p),B={};const mk=(n,par)=>{const q=new T.Bone(),a=J[n],c=par?J[par]:[0,0,0];q.position.set(a[0]-c[0],a[1]-c[1],a[2]-c[2]);(par?B[par]:g).add(q);B[n]=q;};mk("body");mk("n1","body");mk("n2","n1");mk("head","n2");mk("tail","body");for(const n of NM.slice(5))mk(n);g.updateMatrixWorld(true);
 const sk=new T.Skeleton(NM.map(n=>B[n]),NM.map(n=>new T.Matrix4().makeTranslation(-J[n][0],-J[n][1],-J[n][2])));const s=new T.SkinnedMesh(S.g,hm(o.c||"brown"));s.bind(sk,new T.Matrix4());s.frustumCulled=false;s.castShadow=s.receiveShadow=true;g.add(s);g.scale.setScalar(o.s||1);
 const sub=(a,b)=>V(J[b][0]-J[a][0],J[b][1]-J[a][1],J[b][2]-J[a][2]);const R1={},R2={},l1={},l2={};for(const n of["L","R"]){const a=sub("t"+n,"s"+n),b=sub("s"+n,"f"+n);l1[n]=a.length();l2[n]=b.length();R1[n]=a.normalize();R2[n]=b.normalize();}
 const r0={n1:sub("body","n1"),n2:sub("n1","n2"),head:sub("n2","head"),bk:V(J.beak[0]-J.head[0],J.beak[1]-J.head[1],J.beak[2]-J.head[2])};const yz=(v,a)=>[v.y*Math.cos(a)-v.z*Math.sin(a),v.y*Math.sin(a)+v.z*Math.cos(a)];
 const fy0=J.fL[1],seed=(o.seed??1)*7.31,hip=V(0,0,0),ft=V(0,0,0),hk=V(0,0,0),d=V(0,0,0),pl=V(0,0,0);
 FX.push(t=>{const a=P(t);g.visible=a.vis!==false;if(!g.visible)return;g.position.set(a.x||0,a.y||0,a.z||0);g.rotation.set(a.gp||0,a.ry||0,a.gr||0,"YXZ");if(a.k)g.scale.setScalar((o.s||1)*a.k);
  const wk=a.m==="walk"?1:0,sit=a.m==="sit"?1:0,pk=clamp(a.peck||0),sl=a.sleep||0,sc=a.scr||0,ph=(a.ph||0)*2*PI,br=Math.sin(t*2.1+seed);
  const lk=a.look??(.55*Math.sin(t*.8+seed)*Math.sin(t*.37+seed*2)*(1-pk));
  const pit=.02+pk*.42+sc*.16+(a.pit||0)+(wk?.025*Math.sin(ph*2):0),roll=(wk?.07*Math.sin(ph):0)+(a.roll||0);
  const by=J.body[1]-.010-(sit?.072:0)-(wk?.004:0)+(wk?.006*Math.abs(Math.cos(ph)):0)-pk*.020+.0010*br+(a.dy||0);
  B.body.position.set(J.body[0]+(wk?.008*Math.sin(ph):0),by,J.body[2]);B.body.rotation.set(pit,wk?.05*Math.sin(ph+.6):0,roll,"YXZ");
  /* head is held still, then thrust forward, twice in a step cycle */
  const u=((a.ph||0)*2%1+1)%1,bob=wk?(u<.62?lerp(.5,-.5,u/.62):lerp(-.5,.5,sm(.62,1,u))):0;const up=a.up||0;
  const t1=lerp(-pit*.75-up*.10+bob*.22-sl*.35-(wk?.02:0),1.02,pk),t2=lerp(bob*.16-sl*.30-up*.12,.55,pk),t3=lerp(pit*-.15-bob*.36+(a.nod||0)+.03*br+sl*.95,.28,pk);
  let K=1+up*.16-sl*.22;if(pk>.02){/* neck length that puts the beak tip on the ground */const A=yz(r0.n1,pit)[0]+yz(r0.bk,pit+t1+t2+t3)[0]+by,Bk=yz(r0.n2,pit+t1)[0]+yz(r0.head,pit+t1+t2)[0],want=(a.py??.004)/(g.scale.y);const k2=clamp((want-A)/Bk,.8,2.0);K=lerp(K,Bk<-.02?k2:1,sm(.55,1,pk));}
  B.n1.rotation.set(t1,lk*.3*(1-pk),-roll*.4);B.n2.position.copy(r0.n2).multiplyScalar(K);B.n2.rotation.set(t2,lk*.35*(1-pk)+sl*.5,-roll*.3);B.head.position.copy(r0.head).multiplyScalar(K);B.head.rotation.set(t3,lk*.6+sl*.7,(a.tilt||0));
  B.tail.rotation.set(-.04*Math.sin(t*1.3+seed)+(a.tail||0),0,0);
  for(const sg of[1,-1]){const n=sg>0?"L":"R";let fz=.012,fy=0,fp=0,fx1=sg*.036;
   if(wk){const c=(((a.ph||0)+(sg>0?0:.5))%1+1)%1,A=HSTEP*.30;if(c<.6){fz=lerp(A,-A,c/.6)+.012;const h=c>.42?(c-.42)/.18:0;fp=h*.75;fy=h*.016;}else{const v=(c-.6)/.4;fz=lerp(-A,A,v*v*(3-2*v))+.012;fy=.050*Math.sin(PI*v)+.016*(1-v);fp=lerp(.75,-.15,v);}}
   if(sc&&!wk){/* two quick strokes back with one foot, then the other */const c=((t*.9+seed)%1+1)%1,my=(Math.floor(t*.9+seed)%2?1:-1)===sg;if(my){const v=(c*3)%1,on=c<.667?1:0;if(on){const b=v<.4?sm(0,.4,v):1-sm(.4,1,v);fz=.012+sc*lerp(-.055,.06,b);fy=sc*(v<.4?.03*Math.sin(PI*v/.4):0);fp=sc*(v>.4?.35:0);}}}
   if(sit){fz=.03;fx1=sg*.034;}
   hip.set(sg*.038,J.tL[1]-J.body[1]+by-(sit?-.006:0),-.008);ft.set(fx1,fy0+fy,fz);d.copy(ft).sub(hip);let L=d.length();const a1=l1[n],b1=l2[n],mx=(a1+b1)*.998;const st=L>mx?L/mx:1;if(L>mx)L=mx;d.normalize();const x=(a1*a1-b1*b1+L*L)/(2*L),h=Math.sqrt(Math.max(0,a1*a1-x*x));pl.set(sg*.15,0,-1);pl.addScaledVector(d,-pl.dot(d)).normalize();hk.copy(hip).addScaledVector(d,x*st).addScaledVector(pl,h);
   B["t"+n].position.copy(hip);B["t"+n].quaternion.setFromUnitVectors(R1[n],d.copy(hk).sub(hip).normalize());B["s"+n].position.copy(hk);B["s"+n].quaternion.setFromUnitVectors(R2[n],d.copy(ft).sub(hk).normalize());B["f"+n].position.copy(ft);B["f"+n].rotation.set(fp,0,0);}
  a.after&&a.after(g,B);});g.userData.B=B;return g;}
/* walks along points exactly as far as its steps go. pts [[x,z]..], starts at t0 with speed v (m/s), stops at the end */
export const hgo=(pts,t0,v,o={})=>{const c=new T.CatmullRomCurve3((pts.length<3?[pts[0],[(pts[0][0]+pts[1][0])/2,(pts[0][1]+pts[1][1])/2],pts[1]]:pts).map(a=>V(a[0],0,a[1])),false,"centripetal"),L=c.getLength();return t=>{const s=clamp((t-t0)*v,0,L),q=c.getPointAt(s/L),e=c.getTangentAt(clamp(s/L,.001,.999)),on=s>0&&s<L;return{x:q.x,z:q.z,y:o.y||0,ry:Math.atan2(e.x,e.z),m:on?"walk":"stand",ph:s/(HSTEP*(o.s||1))+(o.off||0),u:s/L,...(on?{}:o.end?o.end(t):{})};};};
/* pecking rhythm: short pecks with looks in between, different for each hen */
export const pecks=(t,i=0,sp=1)=>{const c=((t*sp*.55+i*.37)%1+1)%1;const k=(a,b)=>sm(a,a+.07,c)*(1-sm(b,b+.08,c));return Math.max(k(.05,.17),.94*k(.30,.42),k(.52,.60));};
