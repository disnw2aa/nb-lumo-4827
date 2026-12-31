/* cat ("cat Walk" by Erina eka syaharani), crow and common myna (from "Crow" by zixisun02). Both CC BY 4.0, changed: name them in the description */
import {T,PI,V,lerp,clamp,sm,group,mesh} from "./lib.js";import {GLTFLoader} from "three/addons/loaders/GLTFLoader.js";import {MeshoptDecoder} from "three/addons/libs/meshopt_decoder.module.js";import {clone} from "three/addons/utils/SkeletonUtils.js";
const D={},buf=s=>Uint8Array.from(atob(s.split(",")[1]),c=>c.charCodeAt(0)).buffer;
export async function loadSparrow(){const X=window.ASSETS.x;if(!X||!X.cat)return;const G=new GLTFLoader();G.setMeshoptDecoder(MeshoptDecoder);
 {const g=await G.parseAsync(buf(X.cat),"");D.cat=g;g.scene.traverse(m=>{if(!m.isMesh)return;m.castShadow=m.receiveShadow=true;m.frustumCulled=false;const a=m.material;a.roughness=.86;a.metalness=0;a.envMapIntensity=.7;a.color.setRGB(.90,.79,.70);if(a.map)a.map.anisotropy=8;});}
 {const g=await G.parseAsync(buf(X.crow),"");g.scene.updateMatrixWorld(true);const L=[];const bb=new T.Box3().setFromObject(g.scene),c=bb.getCenter(V(0,0,0)),z=bb.getSize(V(0,0,0)),k=1/Math.max(z.x,z.z);g.scene.traverse(m=>{if(!m.isMesh)return;const p=m.geometry.attributes.position,n=m.geometry.attributes.normal,A=new Float32Array(p.count*3),B=new Float32Array(p.count*3),v=V(0,0,0),nm=new T.Matrix3().getNormalMatrix(m.matrixWorld);for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i).applyMatrix4(m.matrixWorld);v.set((v.x-c.x)*k,(v.y-bb.min.y)*k,(v.z-c.z)*k).toArray(A,i*3);v.fromBufferAttribute(n,i).applyMatrix3(nm).normalize().toArray(B,i*3);}const q=new T.BufferGeometry();q.setAttribute("position",new T.BufferAttribute(A,3));q.setAttribute("normal",new T.BufferAttribute(B,3));const u=m.geometry.attributes.uv,U=new Float32Array(p.count*2);for(let i=0;i<p.count;i++){U[i*2]=u.getX(i);U[i*2+1]=u.getY(i);}q.setAttribute("uv",new T.BufferAttribute(U,2));q.setIndex(m.geometry.index);L.push([q,m.material]);});D.crow=L;window.CROWBB=[z.x*k,z.y*k,z.z*k];}}
/* standing crow or myna, 1 long, feet on y=0, looks to +z. head(t)->[turn,nod] in radians */
export const HEADP=V(0,.52,.26);
export function crowG(FX,p,o={}){const g=group(p,...(o.at||[0,0,0]));g.rotation.set(...(o.rot||[0,0,0]),"YXZ");g.scale.setScalar(o.s||1);const hd={value:V(0,0,0)},my=o.kind==="myna";
 for(const[q,m0]of D.crow){const m=new T.MeshStandardMaterial({map:m0.map,normalMap:m0.normalMap,roughness:my?.72:.50,metalness:0,envMapIntensity:my?.7:.7});m.onBeforeCompile=s=>{s.uniforms.uHd=hd;const R="uniform vec3 uHd;varying vec3 vR;mat3 hR(float w){vec3 a=uHd*w;float c=cos(a.x),s=sin(a.x),d=cos(a.y),e=sin(a.y);return mat3(c,0.,-s,0.,1.,0.,s,0.,c)*mat3(1.,0.,0.,0.,d,e,0.,-e,d);}float hW(vec3 p){return smoothstep(.10,.24,p.z)*smoothstep(.34,.46,p.y);}";
  s.vertexShader=s.vertexShader.replace("#include <common>","#include <common>\n"+R).replace("#include <beginnormal_vertex>","#include <beginnormal_vertex>\nobjectNormal=hR(hW(position))*objectNormal;").replace("#include <begin_vertex>","#include <begin_vertex>\nvR=position;{vec3 c0=vec3(0.,.44,.16);transformed=mix(transformed,c0+hR(hW(position))*(transformed-c0),step(.001,hW(position)));}");
  s.fragmentShader=s.fragmentShader.replace("#include <common>","#include <common>\nvarying vec3 vR;").replace("#include <map_fragment>",`#include <map_fragment>
  {vec3 p=vR;float l=dot(diffuseColor.rgb,vec3(.3,.6,.1));float f=clamp(l*14.,.5,1.8);vec3 c;
  ${my?`c=vec3(.150,.078,.036)*f;float und=smoothstep(.30,.22,p.y)*step(-.12,p.z);c=mix(c,vec3(.42,.36,.30)*(.7+.3*f),und*.75);
   float hdm=smoothstep(.385,.43,p.y+ (p.z-.14)*.55);c=mix(c,vec3(.012,.011,.012)*f,hdm);
   float eye=length((p-vec3(sign(p.x)*.045,.640,.330))*vec3(.5,1.,1.));
   c=mix(c,vec3(.86,.50,.03),smoothstep(.034,.026,length((p-vec3(sign(p.x)*.045,.632,.312))*vec3(.4,1.35,.80)))*smoothstep(.018,.024,abs(p.x)));
   if(p.z>.375+.25*max(0.,p.y-.535)&&p.y>.575-.35*max(0.,p.z-.40))c=vec3(.88,.55,.05);
   if(p.y<.135&&p.z>-.16)c=vec3(.78,.50,.08);if(eye<.010)c=vec3(.02);
   float tl=smoothstep(-.30,-.40,p.z);c=mix(c,vec3(.03,.022,.02),tl*.8);
   float wbar=smoothstep(.028,.018,abs(p.y-(.30+p.z*.40)))*step(.075,abs(p.x))*smoothstep(-.24,-.20,p.z)*smoothstep(-.08,-.12,p.z);c=mix(c,vec3(.62,.59,.55),wbar*.7);`
  :`c=vec3(l)*vec3(.40,.42,.50)+vec3(.002,.002,.003);float nk=smoothstep(.33,.42,p.y+p.z*.2)*smoothstep(.56,.47,p.y+(p.z-.2)*.4)*smoothstep(.36,.24,p.z)*smoothstep(-.12,.02,p.z);c=mix(c,vec3(.050,.048,.050)*(.75+.35*f),nk*.8);{vec3 e=p-vec3(sign(p.x)*.045,.640,.330);float d=length(e*vec3(.4,1.,1.));c=mix(c,vec3(.10,.085,.07),smoothstep(.019,.016,d));c=mix(c,vec3(.002),smoothstep(.015,.012,d));c=mix(c,vec3(.9),smoothstep(.005,.003,length((e-vec3(0.,.005,.004))*vec3(.3,1.,1.))));}`}
  diffuseColor.rgb=c;}`);};m.customProgramCacheKey=()=>"crw"+(my?1:0);mesh(q,m,0,0,0,g).frustumCulled=false;}
 const H=o.head||(t=>{const k=Math.floor(t*1.3+(o.off||0)),z=a=>Math.sin(a*12.98)*.5,w=sm(0,.14,(t*1.3+(o.off||0))%1);return[lerp(z(k),z(k+1),w)*1.3,lerp(z(k*3),z(k*3+3),w)*.4];});FX.push(t=>{const a=H(t);hd.value.set(a[0],a[1],0);o.move&&o.move(t,g);});return g;}
/* cat: 1 unit of the model = about .33 m. phase(t) walk cycle, place(t)->[x,y,z,ry], reach(t)->[strength, world point for the right front paw], look(t)->[turn,nod] */
const Q=new T.Quaternion(),Qa=new T.Quaternion(),a1=V(0,0,0),b1=V(0,0,0),c1=V(0,0,0);
const LEGS=[["Bone033_Armature",.13,.40,1,.062],["Bone035_Armature",-.13,.92,1,.060],["Bone034_Armature",.16,.0,0,.064],["Bone036_Armature",-.16,.53,0,.056]];
export const STEP=1.42; /* the cat moves STEP*s for one walk cycle; then the paws do not slide */
export function catG(FX,p,o={}){const g=group(p),q=clone(D.cat.scene),k=o.s||1;q.scale.multiplyScalar(k);g.add(q);const mx=new T.AnimationMixer(q),a=mx.clipAction(D.cat.animations[0]),du=a.getClip().duration;const B={};q.traverse(b=>{b.frustumCulled=false;if(b.isBone)B[b.name.replace(/\W/g,"")]=b;});const head=B["Bone008_Armature"];
 a.play();const bnd={};for(const n in B)bnd[n]=B[n].quaternion.clone();
 /* paw as it stands flat in the middle of its step, and how high its joint is above the sole */
 const L=LEGS.map(([n,x,ph,fr,h])=>{const e=B[n];a.time=((ph+(fr?.32:.09))%1)*du;mx.update(0);g.updateWorldMatrix(true,true);const gi=g.getWorldQuaternion(new T.Quaternion()).invert(),flat=gi.multiply(e.getWorldQuaternion(new T.Quaternion()));return{e,ch:[e.parent,e.parent.parent,e.parent.parent.parent],x,ph,fr,flat,h};});
 for(const n in bnd)bnd[n].copy(B[n].quaternion);
 const solve=(l,W,n=14)=>{for(let it=0;it<n;it++)for(const b of l.ch){b.getWorldPosition(a1);l.e.getWorldPosition(b1).sub(a1).normalize();c1.copy(W).sub(a1).normalize();Qa.setFromUnitVectors(b1,c1);const w=b.parent.getWorldQuaternion(Q).clone();b.quaternion.premultiply(w.clone().invert().multiply(Qa).multiply(w));b.updateWorldMatrix(true,true);}};
 const aim=(l,wq)=>{l.e.quaternion.copy(l.e.parent.getWorldQuaternion(Q).clone().invert().multiply(wq));l.e.updateWorldMatrix(true,true);};
 FX.push(t=>{const P=o.place?o.place(t):[0,0,0,0];g.position.set(P[0],P[1]+.94*k,P[2]);g.rotation.set(P[4]||0,P[3]||0,0,"YXZ");const ph=o.phase?o.phase(t):t*.7,st=o.stand?o.stand(t):0;a.time=((((st>=1?.70:ph)%1)+1)%1)*du;/* bones back to the pure animation pose first, so that nothing adds up from frame to frame */for(const n in bnd)B[n].quaternion.copy(bnd[n]);mx.update(0);for(const n in bnd)bnd[n].copy(B[n].quaternion);if(st>=1)g.position.y+=.012*k*Math.sin(t*2.2);
  g.updateWorldMatrix(true,true);const gq=g.getWorldQuaternion(new T.Quaternion());
  if(o.look&&head){const[u,v]=o.look(t);const W=head.parent.getWorldQuaternion(Q).clone().invert();Qa.setFromAxisAngle(V(0,1,0),u).premultiply(new T.Quaternion().setFromAxisAngle(V(1,0,0).applyQuaternion(gq),v));head.quaternion.premultiply(W.clone().multiply(Qa).multiply(W.clone().invert()));head.updateWorldMatrix(true,true);}
  const R=o.reach?o.reach(t):[0];
  for(const l of L){const me=l.e===B[o.left?"Bone033_Armature":"Bone035_Armature"];const w=me?R[0]:0;/* place on the ground, in the space of g */
   const u=(((ph-l.ph)%1)+1)%1,F=l.fr?1.06:.04,Bk=l.fr?.18:-.84;let z,y=0,pit=0;if(st>=1){z=l.fr?.56:-.42+(l.x>0?.10:-.06);}else if(u<.62)z=lerp(F,Bk,u/.62);else{const v=(u-.62)/.38,e=v*v*(3-2*v);z=lerp(Bk,F,e);y=.20*Math.sin(v*PI);pit=.75*Math.sin(Math.min(1,v*1.5)*PI)*(1-v*.5);}
   const W=V(l.x*k,(y+l.h-.94)*k-(st>=1?.012*k*Math.sin(t*2.2):0),z*k).applyMatrix4(g.matrixWorld);if(w>0)W.lerp(R[1],w);solve(l,W);
   const fq=gq.clone().multiply(new T.Quaternion().setFromAxisAngle(V(1,0,0),pit)).multiply(l.flat);
   if(w>0){const f=V(0,0,1).applyQuaternion(gq),d=l.e.getWorldPosition(V(0,0,0)).sub(l.ch[0].getWorldPosition(V(0,0,0))).normalize();d.y-=(R[2]??.35);d.normalize();fq.slerp(new T.Quaternion().setFromUnitVectors(f,d).multiply(gq).multiply(l.flat),w);}
   aim(l,fq);}
  o.after&&o.after(t,g,B);});return g;}
