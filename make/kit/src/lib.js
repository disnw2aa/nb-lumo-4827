import * as THREE from "three";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
export const T=THREE, PI=Math.PI, merge=mergeGeometries;
export const V=(x,y,z)=>new T.Vector3(x,y,z), lerp=(a,b,t)=>a+(b-a)*t, clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)), sm=(a,b,t)=>{t=clamp((t-a)/(b-a));return t*t*(3-2*t);};
export function rng(a=1){return()=>{a=a+0x6D2B79F5|0;let x=Math.imul(a^a>>>15,1|a);x=x+Math.imul(x^x>>>7,61|x)^x;return((x^x>>>14)>>>0)/4294967296;};}
export const tex={};
export async function loadTex(){const L=new T.TextureLoader();await Promise.all(Object.keys(window.ASSETS.img).map(async n=>{const t=await L.loadAsync(window.ASSETS.img[n]);t.wrapS=t.wrapT=T.RepeatWrapping;t.colorSpace=n.startsWith("n_")?T.NoColorSpace:T.SRGBColorSpace;t.anisotropy=8;tex[n]=t;}));}
/* world-space triplanar stone: detail texture + grime + rain streaks + block joints + bump */
/* cast.json "colors": {"#8fc4b4":"#d9a56b"} swaps a colour everywhere it is used (walls, roof, floor, wood ...) */
export const swap=c=>(window.ASSETS.colors||{})[c]||c;
export function stone(color,o={}){color=swap(color);const m=new T.MeshStandardMaterial({color,roughness:o.rough??.88,metalness:o.metal??0,envMapIntensity:o.env??1,side:o.side??T.FrontSide,vertexColors:!!o.vc,emissive:o.emissive??"#000",emissiveIntensity:o.ei??1});
  const c=o.course||0,s=o.scale??.22,bl=o.blockL??2.1,st=o.streak??.16,bp=(o.bump??.05)*.42,gr=o.grime??.5,tx=tex[o.tex||"concrete"],nt=tex["n_"+({plate:"concrete",rust:"plate",granite:"rock"}[o.tex]||o.tex||"concrete")],ns=o.ns??(o.useCol?1.0:.55),col=o.useCol?1:0,jd=o.joint??.55;
  m.onBeforeCompile=sh=>{sh.uniforms.uT={value:tx};if(nt)sh.uniforms.uN={value:nt};if(o.rust){sh.uniforms.uR={value:tex.rust};sh.uniforms.uRu=o.rustU;}
   sh.vertexShader=sh.vertexShader.replace("#include <common>","#include <common>\nvarying vec3 vWP;").replace("#include <project_vertex>",`#include <project_vertex>
   vec4 wq=vec4(transformed,1.);
   #ifdef USE_INSTANCING
   wq=instanceMatrix*wq;
   #endif
   vWP=(${o.local?"wq":"modelMatrix*wq"}).xyz;`);
   sh.fragmentShader=sh.fragmentShader.replace("#include <common>",`#include <common>
   varying vec3 vWP; uniform sampler2D uT;${nt?"uniform sampler2D uN;uniform mat4 modelViewMatrix;vec3 gD;float gR;":""}${o.rust?"uniform sampler2D uR;uniform float uRu;":""} float gH;
   float h21(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}
   vec3 tri(vec3 p,vec3 n){return texture2D(uT,p.zy).rgb*n.x+texture2D(uT,p.xz).rgb*n.y+texture2D(uT,p.xy).rgb*n.z;}`)
   .replace("#include <color_fragment>",`#include <color_fragment>
   vec3 fn=normalize(cross(dFdx(vWP),dFdy(vWP))); vec3 tn=pow(abs(fn),vec3(5.)); tn/=(tn.x+tn.y+tn.z);
   vec3 tc=tri(vWP*${s.toFixed(3)},tn); float lm=dot(tc,vec3(.33)); float lm2=dot(tri(vWP*${(s*.17).toFixed(4)}+.37,tn),vec3(.33));
   ${col?"diffuseColor.rgb*=tc*"+(o.gain??2.2).toFixed(2)+";":"float kk="+(o.tex?"lm*"+(o.lk??3.2).toFixed(2):"lm*3.")+"; diffuseColor.rgb*=mix(.62,1.3,clamp(kk*.62,0.,1.25));"}
   float g2=clamp(lm2*${o.tex?"3.0":"3."},0.,1.6); diffuseColor.rgb*=mix(1.,mix(.45,1.15,clamp(g2*.8,0.,1.)),${gr.toFixed(2)});
   float hz=mix(vWP.x,vWP.z,step(.5,tn.x)); 
   if(tn.y<.6){float sk=dot(texture2D(uT,vec2(hz*.11,vWP.y*.012)).rgb,vec3(1.1)); diffuseColor.rgb*=mix(1.,clamp(sk*1.15,.3,1.1),${st.toFixed(2)});}
   ${o.rust?`float rn=texture2D(uR,vWP.xy*.09+vWP.z*.05).r*.5+texture2D(uR,vWP.zy*.31+.3).g*.9+lm*.9;float rk=smoothstep(1.-uRu*1.05,1.18-uRu*1.05,rn);vec3 rc=mix(vec3(.15,.05,.017),vec3(.36,.125,.038),clamp(rn*1.3-.3,0.,1.));diffuseColor.rgb=mix(diffuseColor.rgb,rc*(.45+rn*.8),rk);`:""}
   gH=lm*${o.tex?"1.":"3."};
   ${c?`float ro=floor(vWP.y/${c.toFixed(3)}),fy=fract(vWP.y/${c.toFixed(3)}); float hx=(hz+h21(vec2(ro,3.))*${bl.toFixed(2)})/${bl.toFixed(2)}; float fx=fract(hx),px=max(fwidth(vWP.y),.0001);
   if(tn.y<.6){float ed=min(min(fy,1.-fy)*${c.toFixed(3)},min(fx,1.-fx)*${bl.toFixed(2)}); float j=1.-smoothstep(.012,.035+px,ed); j*=clamp(.09/px,0.,1.); diffuseColor.rgb*=1.-j*${jd.toFixed(2)}; gH-=j*.6; diffuseColor.rgb*=mix(1.,.8+.4*h21(vec2(ro,floor(hx))),clamp(.2/px,0.,1.));}`:""}`)
   .replace("#include <roughnessmap_fragment>",`#include <roughnessmap_fragment>
   ${nt?`{vec3 na=texture2D(uN,vWP.zy*${s.toFixed(3)}).rgb,nb=texture2D(uN,vWP.xz*${s.toFixed(3)}).rgb,nc=texture2D(uN,vWP.xy*${s.toFixed(3)}).rgb;vec2 a=na.rg*2.-1.,b=nb.rg*2.-1.,c=nc.rg*2.-1.;gD=vec3(0.,a.y,a.x)*tn.x+vec3(b.x,0.,b.y)*tn.y+vec3(c.x,c.y,0.)*tn.z;gR=na.b*tn.x+nb.b*tn.y+nc.b*tn.z;roughnessFactor=clamp(roughnessFactor*(.42+gR*1.0),.04,1.);}`:""}`)
   .replace("#include <normal_fragment_maps>",`#include <normal_fragment_maps>
   ${nt?`{mat3 mm=mat3(${o.local?"modelViewMatrix":"viewMatrix"});mm/=max(1e-6,length(mm[0]));normal=normalize(normal+${ns.toFixed(2)}*(mm*gD));}`:""}
   {vec3 sp=-vViewPosition; vec3 sx=dFdx(sp),sy=dFdy(sp); vec3 r1=cross(sy,normal),r2=cross(normal,sx); float dt=dot(sx,r1); vec2 dh=vec2(dFdx(gH),dFdy(gH))*${(nt&&!c?0:bp).toFixed(3)}; vec3 gg=sign(dt)*(dh.x*r1+dh.y*r2); normal=normalize(abs(dt)*normal-gg);}`);};
  m.customProgramCacheKey=()=>JSON.stringify({...o,clip:o.clip?1:0,rustU:0})+"st"; if(o.clip)m.clippingPlanes=o.clip; return m;}
export const std=(c,o={})=>new T.MeshStandardMaterial({color:swap(c),roughness:.7,...o});
export const gold=()=>new T.MeshStandardMaterial({color:"#ffc23d",metalness:1,roughness:.24,emissive:"#5a3300",emissiveIntensity:.5});
/* shapes without baked shading get plain white */
const wc=(g,m)=>{if(m.vertexColors&&!g.attributes.color)g.setAttribute('color',new T.BufferAttribute(new Float32Array(g.attributes.position.count*3).fill(1),3));};
export function mesh(g,m,x=0,y=0,z=0,p=null,sh=true){wc(g,m);const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=sh;p&&p.add(o);return o;}
export const group=(p,x=0,y=0,z=0)=>{const g=new T.Group();g.position.set(x,y,z);p&&p.add(g);return g;};
export const box=(w,h,d,r=0)=>r?new RoundedBoxGeometry(w,h,d,2,r):new T.BoxGeometry(w,h,d);
export function inst(p,g,m,list){wc(g,m);const im=new T.InstancedMesh(g,m,list.length),M=new T.Matrix4(),q=new T.Quaternion(),e=new T.Euler();list.forEach((d,i)=>{q.setFromEuler(e.set(d.rx||0,d.ry||0,d.rz||0,"YXZ"));const s=d.s??1;M.compose(V(...d.p),q,Array.isArray(s)?V(...s):V(s,s,s));im.setMatrixAt(i,M);if(d.c)im.setColorAt(i,new T.Color(d.c));});im.castShadow=im.receiveShadow=true;im.frustumCulled=false;p.add(im);return im;}
export function ctex(w,h,f){const c=document.createElement("canvas");c.width=w;c.height=h;f(c.getContext("2d"),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t;}
/* ── loft: temple mouldings on a plan with projecting bays ── */
export function planPts(w,d){const s=[[-1,0],[-.7,0],[-.7,-1],[-.6,-1],[-.6,0],[-.35,0],[-.35,-1],[-.26,-1],[-.26,.8],[.26,.8],[.26,-1],[.35,-1],[.35,0],[.6,0],[.6,-1],[.7,-1],[.7,0]];
  const P=[];for(let k=0;k<4;k++){const c=Math.cos(k*PI/2),n=Math.sin(k*PI/2);for(const[a,b]of s){const x=a*w,z=w+b*d;P.push([x*c+z*n,-x*n+z*c]);}}return P;}
export const sqPts=w=>[[-w,w],[w,w],[w,-w],[-w,-w]];
export function loft(prof,d=0,flip=false){const pos=[];const R=prof.map(([w,y,dd])=>[(d?planPts(w,dd??d):sqPts(w)),y]);
  for(let i=0;i<R.length-1;i++){const[A,y0]=R[i],[B,y1]=R[i+1];for(let j=0;j<A.length;j++){const k=(j+1)%A.length;const a=[A[j][0],y0,A[j][1]],b=[A[k][0],y0,A[k][1]],c=[B[k][0],y1,B[k][1]],e=[B[j][0],y1,B[j][1]];
    if(flip)pos.push(...a,...c,...b,...a,...e,...c);else pos.push(...a,...b,...c,...a,...c,...e);}}
  const g=new T.BufferGeometry();g.setAttribute("position",new T.Float32BufferAttribute(pos,3));g.computeVertexNormals();return g;}
export function cap(w,y){const g=new T.PlaneGeometry(2*w,2*w).toNonIndexed();g.rotateX(-PI/2);g.translate(0,y,0);g.deleteAttribute("uv");return g;}
const ni=g=>{const h=g.index?g.toNonIndexed():g;h.deleteAttribute("uv");h.computeVertexNormals();return h;};
export const lathe=(pts,seg=8)=>new T.LatheGeometry(pts.map(p=>new T.Vector2(...p)),seg);
const tr=(g,x,y,z)=>{g.translate(x,y,z);return g;};
function kudu(r,t){const g=new T.TorusGeometry(r,r*.28,4,8,PI*1.35);g.rotateZ(-PI*.175);const c=new T.CircleGeometry(r*.8,8);const k=new T.ConeGeometry(r*.35,r*.8,5);k.translate(0,r*1.45,0);return merge([ni(g),ni(c),ni(k)]);}
/* unit parts, height ~1 */
export function parts(){const P={};
  const dome=n=>lathe([[.34,0],[.52,.05],[.56,.16],[.5,.3],[.34,.42],[.14,.5],[.05,.53],[.1,.58],[.09,.64],[0,.74]],n);
  const nk=n=>{const g=dome(n);g.rotateY(PI/n);return g;};
  P.kuta=merge([ni(tr(box(.86,.34,.86),0,.17,0)),ni(tr(box(1.06,.07,1.06),0,.37,0)),ni(tr(box(.62,.12,.62),0,.46,0)),ni(tr(nk(8),0,.5,0)),...[0,1,2,3].map(k=>{const g=kudu(.2,1);g.translate(0,.66,.5);g.rotateY(k*PI/2);return g;})]);
  const vault=(L)=>{const s=new T.Shape();s.moveTo(-.42,0);s.quadraticCurveTo(-.6,.22,-.36,.4);s.quadraticCurveTo(0,.62,.36,.4);s.quadraticCurveTo(.6,.22,.42,0);const g=new T.ExtrudeGeometry(s,{depth:L,bevelEnabled:false,curveSegments:5});g.translate(0,0,-L/2);g.rotateY(PI/2);return g;};
  P.sala=merge([ni(tr(box(1.9,.34,.8),0,.17,0)),ni(tr(box(2.15,.07,1),0,.37,0)),ni(tr(vault(2.05),0,.41,0)),...[-.6,0,.6].map(x=>{const g=lathe([[.08,0],[.03,.05],[.07,.1],[0,.2]],6);return ni(tr(g,x,.9,0));}),...[-.55,0,.55].map(x=>tr(kudu(.19),x,.6,.52)),...[-1,1].map(s=>{const g=kudu(.34);g.translate(0,.62,1.04);g.rotateY(s*PI/2);return g;})]);
  P.panj=merge([ni(tr(box(.5,.4,.6),0,.2,0)),ni(tr(box(.64,.06,.74),0,.42,0)),tr(kudu(.3),0,.7,.3)]);
  P.pil=merge([ni(tr(box(1,.12,1.1),0,.06,0)),ni(tr(box(.72,.7,.8),0,.45,0)),ni(tr(box(1.25,.08,1.15),0,.82,0)),ni(tr(box(.9,.05,1),0,.88,0)),ni(tr(box(1.5,.1,1.3),0,.95,0))]);
  P.kudu=kudu(.5);return P;}
/* ── SDF bodies (people, elephants, Nandi): smooth blended muscles meshed with surface nets ── */
const smin=(a,b,k)=>{const h=Math.max(k-Math.abs(a-b),0)/k;return Math.min(a,b)-h*h*k*.25;};
function dRC(px,py,pz,q){const[ax,ay,az]=q.a,bx=q.b[0]-ax,by=q.b[1]-ay,bz=q.b[2]-az;const l2=q.l2,x=px-ax,y=py-ay,z=pz-az;let h=(x*bx+y*by+z*bz)/l2;h=h<0?0:h>1?1:h;const dx=x-bx*h,dy=y-by*h,dz=z-bz*h;return Math.sqrt(dx*dx+dy*dy+dz*dz)-(q.r0+(q.r1-q.r0)*h);}
function dEl(px,py,pz,q){let x=px-q.a[0],y=py-q.a[1],z=pz-q.a[2];if(q.inv){const e=q.inv;const X=e[0]*x+e[3]*y+e[6]*z,Y=e[1]*x+e[4]*y+e[7]*z,Z=e[2]*x+e[5]*y+e[8]*z;x=X;y=Y;z=Z;}const[r,s,t]=q.r;const k0=Math.hypot(x/r,y/s,z/t),k1=Math.hypot(x/(r*r),y/(s*s),z/(t*t));return k1<1e-9?-Math.min(r,s,t):k0*(k0-1)/k1;}
export const rc=(a,b,r0,r1,c,k)=>({a,b,r0,r1:r1??r0,c,k,l2:Math.max(1e-9,(a[0]-b[0])**2+(a[1]-b[1])**2+(a[2]-b[2])**2)});
export const el=(a,r,c,rot,k)=>{const q={a,r,c,k,e:1};if(rot){const m=new T.Matrix4().makeRotationFromEuler(new T.Euler(...rot)).elements;q.inv=[m[0],m[4],m[8],m[1],m[5],m[9],m[2],m[6],m[10]];}return q;};
export function sdf(pr,h,K,post){let lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(const q of pr)for(let i=0;i<3;i++){if(q.e){const R=q.inv?Math.max(...q.r):q.r[i];lo[i]=Math.min(lo[i],q.a[i]-R);hi[i]=Math.max(hi[i],q.a[i]+R);}else{lo[i]=Math.min(lo[i],q.a[i]-q.r0,q.b[i]-q.r1);hi[i]=Math.max(hi[i],q.a[i]+q.r0,q.b[i]+q.r1);}}
  lo=lo.map(v=>v-2.5*h);const n=hi.map((v,i)=>Math.ceil((v+2.5*h-lo[i])/h)+1),[nx,ny,nz]=n,F=new Float32Array(nx*ny*nz);
  const f=(x,y,z)=>{let d=1e3;for(const q of pr){const e=q.e?dEl(x,y,z,q):dRC(x,y,z,q);d=smin(d,e,q.k||K);}return d;};
  let i=0;for(let z=0;z<nz;z++)for(let y=0;y<ny;y++)for(let x=0;x<nx;x++)F[i++]=f(lo[0]+x*h,lo[1]+y*h,lo[2]+z*h);
  const id=new Int32Array(nx*ny*nz).fill(-1),P=[],N=[],C=[],I=[],SL=[],KK=[],cc={};const at=(x,y,z)=>x+nx*(y+ny*z);const cs=[[0,0,0],[1,0,0],[0,1,0],[1,1,0],[0,0,1],[1,0,1],[0,1,1],[1,1,1]],ed=[[0,1],[2,3],[4,5],[6,7],[0,2],[1,3],[4,6],[5,7],[0,4],[1,5],[2,6],[3,7]];
  for(let z=0;z<nz-1;z++)for(let y=0;y<ny-1;y++)for(let x=0;x<nx-1;x++){const v=cs.map(c=>F[at(x+c[0],y+c[1],z+c[2])]);let s=0;v.forEach(a=>s+=a<0);if(!s||s===8)continue;let a=0,b=0,c=0,m=0;for(const[p,q]of ed)if((v[p]<0)!==(v[q]<0)){const t=v[p]/(v[p]-v[q]);a+=lerp(cs[p][0],cs[q][0],t);b+=lerp(cs[p][1],cs[q][1],t);c+=lerp(cs[p][2],cs[q][2],t);m++;}
    let X=lo[0]+(x+a/m)*h,Y=lo[1]+(y+b/m)*h,Z=lo[2]+(z+c/m)*h;const e=h*.5;let gx=f(X+e,Y,Z)-f(X-e,Y,Z),gy=f(X,Y+e,Z)-f(X,Y-e,Z),gz=f(X,Y,Z+e)-f(X,Y,Z-e);const L=Math.hypot(gx,gy,gz)||1;gx/=L;gy/=L;gz/=L;
    let bd=1e9,bc="#fff";for(const q of pr){const d=q.e?dEl(X,Y,Z,q):dRC(X,Y,Z,q);if(d<bd){bd=d;bc=q.c;}}
    const col=cc[bc]||(cc[bc]=new T.Color(bc[0]==="#"?bc:"#fff"));let v3=[X,Y,Z],k=1;if(post){const r=post(X,Y,Z,bc);if(r){v3=[X+gx*r[0],Y+gy*r[0],Z+gz*r[0]];k=r[1]??1;}}
    id[at(x,y,z)]=P.length/3;P.push(...v3);N.push(gx,gy,gz);C.push(col.r*k,col.g*k,col.b*k);SL.push(bc);KK.push(k);}
  const Q=(a,b,c,d,fl)=>{if(a<0||b<0||c<0||d<0)return;fl?I.push(a,c,b,a,d,c):I.push(a,b,c,a,c,d);};
  for(let z=1;z<nz-1;z++)for(let y=1;y<ny-1;y++)for(let x=1;x<nx-1;x++){const s=F[at(x,y,z)]<0;if(s!==(F[at(x+1,y,z)]<0))Q(id[at(x,y-1,z-1)],id[at(x,y,z-1)],id[at(x,y,z)],id[at(x,y-1,z)],!s);if(s!==(F[at(x,y+1,z)]<0))Q(id[at(x-1,y,z-1)],id[at(x-1,y,z)],id[at(x,y,z)],id[at(x,y,z-1)],!s);if(s!==(F[at(x,y,z+1)]<0))Q(id[at(x-1,y-1,z)],id[at(x,y-1,z)],id[at(x,y,z)],id[at(x-1,y,z)],!s);}
  const g=new T.BufferGeometry();g.setAttribute("position",new T.Float32BufferAttribute(P,3));g.setAttribute("normal",new T.Float32BufferAttribute(N,3));g.setAttribute("color",new T.Float32BufferAttribute(C,3));g.setIndex(I);g.userData={slot:SL,k:KK};return post?(g.computeVertexNormals(),g):g;}
/* two-bone reach */
export function ik(a,c,l1,l2,pole){const A=V(...a),C=V(...c),d=C.clone().sub(A);let L=d.length();const mx=(l1+l2)*.995;if(L>mx){C.copy(A).addScaledVector(d,mx/L);L=mx;}d.normalize();const x=(l1*l1-l2*l2+L*L)/(2*L),h=Math.sqrt(Math.max(0,l1*l1-x*x));const p=V(...pole);p.addScaledVector(d,-p.dot(d)).normalize();return[A.clone().addScaledVector(d,x).addScaledVector(p,h).toArray(),C.toArray()];}
const mBody=new T.MeshStandardMaterial({vertexColors:true,roughness:.72}), mSkin=new T.MeshStandardMaterial({vertexColors:true,roughness:.55});
export const bodyMat=mBody;
const cache={};const goldM=new T.MeshStandardMaterial({color:"#f0b63a",metalness:.9,roughness:.3,emissive:"#4a2a00",emissiveIntensity:.5});const eyeW=new T.MeshStandardMaterial({color:"#d9cfc0",roughness:.3}),eyeB=new T.MeshStandardMaterial({color:"#1a0f0a",roughness:.15});
/* human facing +z. P: hip,lean(x fwd),hl,hr hand targets,fl,fr feet,look[yaw,pitch] */
export function human(P={},S={}){const key=JSON.stringify([P,S]);if(!cache[key]){
  const o={hip:[0,.93,0],lean:0,side:0,hl:[.27,.83,.08],hr:[-.27,.83,.08],fl:[.11,.05,.02],fr:[-.11,.05,-.02],look:[0,0],...P};const jew=[];const s={skin:"#8a5636",cloth:"#efe6d2",top:null,hair:"#17110d",len:.42,sash:"#b5402c",...S};if(s.pants){s.cloth=s.pants;s.sash=s.pants;}void 0;
  const L=[],H=[];const hip=o.hip,up=V(o.side,Math.cos(o.lean),Math.sin(o.lean)).normalize();const at=(x,y,z=0)=>{const f=V(0,-up.z,up.y);return[hip[0]+x+up.x*y,hip[1]+up.y*y+f.y*z,hip[2]+up.z*y+f.z*z];};
  const tc=s.top||s.skin;
  L.push(el(at(0,.02),[.155,.12,.115],s.cloth,[o.lean,0,0]),rc(at(0,.1),at(0,.24),.125,.14,tc),el(at(0,.36,.005),[.175,.17,.115],tc,[o.lean,0,0]));
  if(!s.top)L.push(el(at(.075,.4,.075),[.075,.055,.045],tc,[o.lean,0,0]),el(at(-.075,.4,.075),[.075,.055,.045],tc,[o.lean,0,0]));
  if(s.woman)L.push(el(at(.07,.37,.09),[.065,.065,.06],tc),el(at(-.07,.37,.09),[.065,.065,.06],tc));
  L.push(rc(at(0,.5),at(0,.6,.01),.055,.05,s.skin));
  for(const d of[1,-1]){const sh=at(d*.185,.455),ht=d>0?o.hl:o.hr;const[e,h]=ik(sh,ht,.29,.27,[d*.55,-.5,-.75]);L.push(rc(at(d*.09,.47),sh,.06,.066,tc),rc(sh,e,.06,.045,s.top&&s.sleeve!==0?s.top:s.skin),rc(e,h,.044,.029,s.top&&s.sleeve===2?s.top:s.skin));
    if(0)L.push(rc(V(...sh).lerp(V(...e),.5).toArray(),V(...sh).lerp(V(...e),.6).toArray(),.062,.062,"#e0a52a",.01),rc(V(...e).lerp(V(...h),.82).toArray(),V(...e).lerp(V(...h),.95).toArray(),.04,.04,"#e0a52a",.01));
    if(s.gold){const J=(a,b,t,r)=>jew.push([V(...a).lerp(V(...b),t).toArray(),V(...b).sub(V(...a)).normalize().toArray(),r]);J(sh,e,.5,.06);J(sh,e,.6,.056);J(e,h,.86,.036);J(e,h,.93,.034);}
    const dir=V(...h).sub(V(...e)).normalize(),hd=(o.hand||{})[d>0?"l":"r"]||"rest";const side=dir.clone().cross(V(0,0,1)).normalize();if(side.length()<.1)side.set(1,0,0);const nor=side.clone().cross(dir).normalize();const w=V(...h);const pt=(a,b,c)=>w.clone().addScaledVector(dir,a).addScaledVector(side,b).addScaledVector(nor,c).toArray();
    H.push([rc(pt(-.03,0,0),pt(.01,0,0),.03,.028,s.skin,.02),el(pt(.05,0,0),[.044,.048,.024].map((v,i)=>[.042,.05,.034][i]),s.skin,null,.02),...[-.03,-.01,.01,.03].flatMap((b,i)=>{const cu=hd==="grip"?.055:hd==="flat"?.003:.02,l=[.055,.068,.064,.05][i];const a=pt(.075,b,0),m=pt(.075+l*.6*(hd==="grip"?.5:1),b*1.1,cu*.7),z=pt(.075+l*(hd==="grip"?.1:1.25),b*1.15,cu*1.5);return[rc(a,m,.0125,.0115,s.skin,.012),rc(m,z,.0115,.009,s.skin,.012)];}),rc(pt(.02,-d*.035,.01),pt(.075,-d*.062,hd==="grip"?.05:.02),.015,.011,s.skin,.015)]);
    const ft=d>0?o.fl:o.fr,hp=[hip[0]+d*.095,hip[1]-.03,hip[2]];const[k,f]=ik(hp,[ft[0],ft[1]+.06,ft[2]],.43,.43,[d*.12,0,1]);
    const long=s.len>.6;if(s.pants)L.push(rc(hp,k,.095,.07,s.pants),rc(k,f,.066,.05,s.pants));else{const cu=long?1:s.len;const m=V(...k).lerp(V(...f),long?s.len-.05:.12).toArray();L.push(rc(hp,k,.108,long?.094:.088,s.cloth,.06),rc(k,m,long?.094:.088,long?.088:.075,s.cloth,.06),...(long?[rc([(hp[0]+hip[0])/2,hp[1]-.1,hp[2]],[(m[0]*.4+hip[0]*.6),m[1],(m[2]+hip[2])/2],.1,.09,s.cloth,.06)]:[]),rc(k,f,.062,.036,s.skin));}
    L.push(rc([f[0],ft[1]+.0,f[2]-.04],[f[0]+d*.016,ft[1]-.012,f[2]+.15],.043,.034,s.shoe||s.skin,.03),rc([f[0]-.015,ft[1]-.014,f[2]+.13],[f[0]+d*.03,ft[1]-.014,f[2]+.13],.032,.03,s.shoe||s.skin,.03));}
  if(!s.pants&&!s.woman)L.push(el(at(0,.07,.005),[.158,.045,.122],s.sash,[o.lean,0,0],.02));
  if(s.woman){const a=at(.14,.46,.06),b=at(-.14,.08,.1);L.push(rc(a,b,.06,.075,s.pallu||s.cloth,.03),rc(at(.15,.46,-.06),at(.12,-.35,-.17),.05,.06,s.pallu||s.cloth,.05));}
  if(0)L.push(...[0,1].map(i=>el(at(0,.44-i*.09,.1+i*.015),[.1-i*.02,.02,.03],"#e0a52a",[o.lean,0,0],.008)));
  if(s.angav)L.push(rc(at(.17,.47,.02),at(.12,.05,.12),.05,.045,s.angav,.015),rc(at(.17,.47,-.03),at(.17,.0,-.12),.05,.05,s.angav,.015));
  const hc=at(0,.69,.03);const HD=[];const sk=s.skin,Hh=(x,y,z)=>[x,y,z];
  HD.push(el([0,.015,0],[.075,.095,.09],sk),rc([0,-.06,.03],[0,-.075,.05],.045,.032,sk),el([0,-.02,.05],[.058,.06,.045],sk),rc([0,.01,.088],[0,-.022,.108],.009,.014,sk,.02),rc([.02,.038,.086],[.05,.036,.07],.0035,.003,s.hair,.006),rc([-.02,.038,.086],[-.05,.036,.07],.0035,.003,s.hair,.006),rc([-.016,-.05,.088],[.016,-.05,.088],.006,.006,s.lip||"#7a4030",.012),el([.077,0,0],[.012,.03,.018],sk,null,.015),el([-.077,0,0],[.012,.03,.018],sk,null,.015));
  HD.push(el([0,.045,-.02],[.084,.085,.092],s.hair,null,.01));
  if(s.must)HD.push(rc([0,-.033,.1],[.034,-.04,.085],.009,.004,s.hair,.006),rc([0,-.033,.1],[-.034,-.04,.085],.009,.004,s.hair,.006));
  if(s.knot)HD.push(el([0,.06,-.11],[.045,.045,.04],s.hair,null,.02)); if(s.woman)HD.push(el([0,.0,-.1],[.055,.06,.04],s.hair,null,.02),el([-.0,-.04,-.12],[.05,.03,.03],"#fff3e0",null,.01));
  if(s.turban)HD.push(el([0,.085,-.01],[.105,.055,.11],s.turban,null,.01),el([0,.11,-.02],[.08,.055,.085],s.turban,null,.03));
  if(s.crown)HD.push(rc([0,.075,0],[0,.095,0],.093,.09,"#e8ac2c",.006),rc([0,.11,-.005],[0,.2,-.01],.08,.052,"#d99a20",.01),rc([0,.2,-.01],[0,.25,-.01],.05,.022,"#e8ac2c",.01),el([0,.12,.085],[.016,.022,.01],"#c01f2e",null,.004),el([.08,-.045,0],[.014,.022,.014],"#e8ac2c",null,.004),el([-.08,-.045,0],[.014,.022,.014],"#e8ac2c",null,.004));
  if(s.woman)HD.push(el([.08,-.04,0],[.012,.02,.012],"#e8ac2c",null,.004),el([-.08,-.04,0],[.012,.02,.012],"#e8ac2c",null,.004),el([0,.045,.094],[.006,.006,.004],"#b01018",null,.003));
  const isC=c=>c===s.cloth||c===s.top||c===s.pallu||c===s.pants;
  const bg=sdf(L,.0155,.05,(x,y,z,c)=>{if(!isC(c))return null;const a=Math.atan2(x-hip[0],z-hip[2]);const w=Math.sin(a*13+y*7+Math.sin(y*9)*1.4);const k=c===s.top?.0035:.008;return[w*k,.93+w*.07];});
  const hg=sdf(HD,.0085,.025),hands=H.map(p=>sdf(p,.0065,.015));if(s.gold)[[.5,.075,.03],[.45,.1,.055],[.39,.125,.08]].forEach(([y,r,z])=>jew.push([at(0,y,.02),V(0,.8,-.6).toArray(),r,z]));cache[key]={jew,bg,hg,hands,hc,look:o.look,lean:o.lean,s};}
  const k=cache[key],g=new T.Group();mesh(k.bg,mBody,0,0,0,g);k.hands.forEach(h=>mesh(h,mSkin,0,0,0,g));for(const[p,d,r,z]of k.jew){const m=mesh(new T.TorusGeometry(r,z?.009:.0085,8,28),goldM,...p,g);m.quaternion.setFromUnitVectors(V(0,0,1),V(...d));if(z)m.scale.set(1.05,1,1);}const h=mesh(k.hg,mSkin,...k.hc,g);h.rotation.set(k.look[1],k.look[0],0,"YXZ");h.scale.setScalar(1.12);
  for(const d of[1,-1]){const e=mesh(new T.SphereGeometry(.0125,12,8),eyeW,d*.031,.017,.0765,h,false);e.scale.set(1.2,.7,.95);const i=mesh(new T.SphereGeometry(.0062,10,8),eyeB,d*.031,.017,.0855,h,false);i.scale.set(1,1.05,.6);}
  if(k.s.glasses){for(const d of[1,-1]){const r=mesh(new T.TorusGeometry(.023,.0028,6,20),std("#222"),d*.033,.018,.1,h);}mesh(box(.02,.004,.004),std("#222"),0,.02,.103,h);}
  g.userData.head=h;return g;}
/* elephant facing +x, ~2.9 m at the back. ph = walk phase */
export function elephant(ph=0,o={}){const key="E"+ph+JSON.stringify(o);if(!cache[key]){const c="#8b827a",d="#746b64",q=[];
  q.push(el([0,1.95,0],[1.25,.86,.72],c),el([.75,2.0,0],[.75,.82,.62],c),el([-.75,1.9,0],[.72,.84,.68],c),rc([1.1,2.15,0],[1.75,2.4,0],.5,.4,c));
  q.push(el([1.85,2.5,0],[.5,.52,.4],c),el([1.8,2.88,.15],[.25,.2,.17],c),el([1.8,2.88,-.15],[.25,.2,.17],c),rc([2.0,2.05,0],[2.18,1.95,0],.22,.14,c));
  const tk=o.trunk||[[2.2,2.35,0],[2.5,1.95,0],[2.6,1.45,0],[2.62,.95,.02],[2.72,.6,.05],[2.9,.5,.06]];for(let i=0;i<tk.length-1;i++)q.push(rc(tk[i],tk[i+1],[.25,.2,.165,.13,.1][i],[.2,.165,.13,.1,.075][i],i%2?c:c,.12));
  const leg=(x,z,p,f)=>{const s=Math.sin(p)*.34,l=Math.max(0,Math.cos(p))*.2;const hp=[x,1.6,z],ft=[x+s,.14+l,z];const kn=[x+s*.45+(f?.1:-.0)+l*.5,.82+l*.4,z];q.push(rc(hp,kn,.36,.235,c),rc(kn,ft,.225,.215,c),rc([ft[0]+.03,ft[1]-.02,z],[ft[0]+.03,ft[1]-.06,z],.235,.24,d,.05));for(const a of[-.5,0,.5])q.push(el([ft[0]+.24*Math.cos(a),ft[1]-.08,z+.22*Math.sin(a)],[.045,.055,.05],"#b8ab98",null,.02));};
  leg(.95,.36,ph,1);leg(.95,-.36,ph+PI,1);leg(-.95,.38,ph-PI*.5,0);leg(-.95,-.38,ph+PI*.5,0);
  q.push(rc([-1.4,2.2,0],[-1.62,1.5,.05],.07,.045,c),rc([-1.62,1.5,.05],[-1.58,.95,.08],.045,.03,c),el([-1.58,.85,.08],[.05,.14,.05],"#2a2522"));
  const g=sdf(q,.05,.22,(x,y,z)=>{const w=Math.sin(y*22+Math.sin(x*9)*2+Math.sin(z*7))*.5+Math.sin(x*31+y*13)*.5;return[w*.006,.94+w*.05];});
  const e=[];for(const s of[1,-1]){}
  cache[key]=g;}
  const g=new T.Group();const m=stone("#ffffff",{vc:true,scale:1.1,streak:0,grime:.3,bump:.03,local:true});const mm=mesh(cache[key],elMat||(elMat=m),0,0,0,g);
  for(const s of[1,-1]){const sh=new T.Shape();sh.moveTo(0,.38);sh.bezierCurveTo(-.45,.6,-.95,.35,-.92,-.15);sh.bezierCurveTo(-.9,-.6,-.55,-.95,-.32,-.85);sh.bezierCurveTo(-.15,-.7,-.05,-.4,0,-.25);sh.closePath();const op=sh.getSpacedPoints(48),ep=[],ei=[];for(let r=0;r<=10;r++)for(let j=0;j<48;j++){const k=r/10,x=lerp(-.3,op[j].x,k),y=lerp(-.1,op[j].y,k);ep.push(x,y,Math.sin(-x*3.2)*.13+Math.sin(y*6+x*5)*.035*k-(k>.97?.03:0));if(r<10){const a=r*48+j,b=r*48+(j+1)%48;ei.push(a,b,a+48,b,b+48,a+48);}}const eg=new T.BufferGeometry();eg.setAttribute("position",new T.Float32BufferAttribute(ep,3));eg.setIndex(ei);eg.computeVertexNormals();const eh=mesh(eg,earMat||(earMat=std("#847a72",{roughness:.9,side:T.DoubleSide})),1.72,2.5,s*.4,g);eh.rotation.y=s*(o.ear??.5);if(s<0)eh.position.z-=.03;
    const tp=new T.CatmullRomCurve3([V(2.15,2.05,s*.2),V(2.45,1.78,s*.27),V(2.8,1.72,s*.28),V(3.05,1.88,s*.25)]);const tg=new T.TubeGeometry(tp,16,.06,8);const p2=tg.attributes.position;for(let i=0;i<=16;i++){const c=tp.getPointAt(i/16);for(let j=0;j<=8;j++){const n=i*9+j,k=1-i/16*.85;p2.setXYZ(n,c.x+(p2.getX(n)-c.x)*k,c.y+(p2.getY(n)-c.y)*k,c.z+(p2.getZ(n)-c.z)*k);}}tg.computeVertexNormals();mesh(tg,std("#efe3c8",{roughness:.4}),0,0,0,g);
    mesh(new T.SphereGeometry(.035,10,8),std("#120c08",{roughness:.15}),2.17,2.52,s*.315,g);}
  if(o.deco){mesh(new T.TorusGeometry(.86,.035,6,40),std("#c9a77a"),.45,1.95,0,g).rotation.y=PI/2;const cl=mesh(new T.SphereGeometry(1,28,14,0,PI*2,0,PI*.42),std("#a22b24",{roughness:.85,side:T.DoubleSide}),-.05,1.97,0,g);cl.scale.set(.8,.92,.79);const c2=mesh(new T.SphereGeometry(1,28,4,0,PI*2,PI*.4,PI*.035),std("#e0a52a",{side:T.DoubleSide}),-.05,1.97,0,g);c2.scale.set(.81,.93,.8);}
  return g;}
let elMat,earMat;
export function nandiGeo(){if(cache.N)return cache.N;const c="#fff",q=[el([0,.75,0],[1.0,.55,.55],c),el([.55,.95,0],[.6,.55,.45],c),el([.35,1.42,0],[.3,.2,.2],c),rc([.8,1.15,0],[1.15,1.6,0],.36,.26,c),el([1.3,1.72,0],[.32,.23,.21],c),rc([1.45,1.65,0],[1.68,1.5,0],.17,.13,c),rc([1.2,1.88,.16],[1.12,2.15,.24],.06,.03,c),rc([1.2,1.88,-.16],[1.12,2.15,-.24],.06,.03,c),el([1.12,1.7,.32],[.07,.07,.16],c),el([1.12,1.7,-.32],[.07,.07,.16],c),rc([.7,.35,.4],[1.35,.2,.42],.2,.13,c),rc([.7,.35,-.4],[1.35,.2,-.42],.2,.13,c),rc([-.7,.4,.45],[-.1,.2,.62],.32,.15,c),rc([-.7,.4,-.45],[-.1,.2,-.62],.32,.15,c)];return cache.N=sdf(q,.1,.14);}
export function figGeo(k=0){if(cache["F"+k])return cache["F"+k];const c="#fff",a=k?.28:.16,q=[el([0,1.55,0],[.12,.15,.11],c),rc([0,1.7,0],[0,1.98,0],.11,.05,c),el([0,1.22,0],[.2,.2,.11],c),rc([0,1.05,0],[0,.85,0],.12,.17,c),rc([.09,.85,0],[a,.45,.06],.11,.08,c),rc([a,.45,.06],[.1,.05,.03],.075,.055,c),rc([-.09,.85,0],[-.1,.45,.03],.11,.08,c),rc([-.1,.45,.03],[-.11,.05,.02],.075,.055,c)];for(const s of[1,-1]){q.push(rc([s*.2,1.32,0],[s*.34,1.05,.04],.06,.05,c),rc([s*.34,1.05,.04],[s*(k?.2:.3),s>0?1.3:.8,.1],.048,.04,c),rc([s*.18,1.34,0],[s*.42,1.42,0],.05,.045,c),rc([s*.42,1.42,0],[s*.44,1.68,.02],.045,.04,c));}q.push(rc([-.17,.9,.03],[.17,.9,.03],.07,.07,c));return cache["F"+k]=sdf(q,.055,.06);}
/* trees */
export function palm(p,x,z,h=9,seed=1){const g=group(p,x,0,z),r=rng(seed);const cv=new T.CatmullRomCurve3([V(0,0,0),V(.3*r(),h*.4,.3*r()),V(1.4*(r()-.5),h,1.4*(r()-.5))]);const tg=new T.TubeGeometry(cv,14,.17,8);mesh(tg,palmT||(palmT=stone("#8f7a62",{course:.28,blockL:50,scale:1.5,streak:.1})),0,0,0,g);const top=cv.getPoint(1);
  if(!frond){const P=[],n=26;for(let i=0;i<n;i++){const u=i/n,cx=3.2*u,cy=.75*Math.sin(u*2.1)-1.55*u*u;const l=.8*Math.sin(PI*Math.min(1,u*.85+.15))+.08;for(const s of[1,-1]){P.push(cx,cy,0,cx+.085,cy,0,cx+.36,cy-l*.42,s*l*.85);}P.push(cx,cy+.02,-.02,cx+3.3/n,.75*Math.sin((i+1)/n*2.1)-1.55*((i+1)/n)**2+.02,0,cx,cy+.02,.02);}frond=new T.BufferGeometry();frond.setAttribute("position",new T.Float32BufferAttribute(P,3));frond.computeVertexNormals();frondM=std("#5d8a34",{side:T.DoubleSide,roughness:.55});}
  const l=[];for(let i=0;i<20;i++)l.push({p:[top.x,top.y,top.z],ry:i*2.4+r(),rz:.55-i*.062,s:.85+r()*.3,c:i<6?"#9fc45a":i>16?"#a99250":"#6f9a3c"});const im=inst(g,frond,frondM,l);frondM.color.set("#fff");inst(g,new T.SphereGeometry(.17,8,6),std("#6d7a2c"),[0,1,2,3,4].map(i=>({p:[top.x+.28*Math.cos(i*1.3),top.y-.25,top.z+.28*Math.sin(i*1.3)]})));return g;}
let palmT,frond,frondM,leafG,leafM,trunkM;
export function tree(p,x,z,h=8,seed=1,col="#567f34"){const g=group(p,x,0,z),r=rng(seed);trunkM=trunkM||stone("#6e543d",{scale:1.2,streak:.4,bump:.1});if(!leafG){leafG=new T.BufferGeometry();leafG.setAttribute("position",new T.Float32BufferAttribute([0,0,0,.16,.22,.05,0,.5,0, 0,0,0,0,.5,0,-.16,.22,.05],3));leafG.computeVertexNormals();leafM=std("#fff",{side:T.DoubleSide,roughness:.6});}
  const tips=[];const br=(a,d,l,w,n)=>{const b=a.clone().addScaledVector(d,l);const c=new T.CatmullRomCurve3([a,a.clone().lerp(b,.5).add(V((r()-.5)*l*.15,0,(r()-.5)*l*.15)),b]);mesh(new T.TubeGeometry(c,5,w,7),trunkM,0,0,0,g);if(n===0){tips.push(b);return;}const k=3+(r()>.5);for(let i=0;i<k;i++){const q=d.clone().add(V(r()*2-1,.35*r()+.1,r()*2-1).multiplyScalar(.95)).normalize();br(b,q,l*.68,w*.62,n-1);}};br(V(0,-.1,0),V((r()-.5)*.2,1,(r()-.5)*.2).normalize(),h*.32,h*.035,2);
  const l=[],C=new T.Color(col);for(const t of tips)for(let i=0;i<150;i++){const u=r()*2-1,a=r()*6.28,R=h*.145*Math.cbrt(r()),s=Math.sqrt(1-u*u);const c=C.clone().offsetHSL((r()-.5)*.04,0,(u*.07)+(r()-.5)*.08);l.push({p:[t.x+R*s*Math.cos(a)*1.25,t.y+R*u*.85+.1,t.z+R*s*Math.sin(a)*1.25],rx:r()*6,ry:r()*6,rz:r()*6,s:h*.09*(.7+r()*.6),c:c.getStyle()});}inst(g,leafG,leafM,l);return g;}
export const RB=RoundedBoxGeometry;
