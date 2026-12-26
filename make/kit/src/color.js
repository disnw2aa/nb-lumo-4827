/* Colour finish for every reel (user's choice 2026-12-23: improve the colours, but not too much).
   1. toneSetup(T) once, before any material is made; renderer.toneMapping=T.CustomToneMapping
   2. const g=grade(canvas,look("day")) on each finished picture; it returns a canvas to draw.
   Works on any canvas, so the simple kit player can use step 2 alone. */
export function toneSetup(T){const k="tonemapping_pars_fragment",a="vec3 CustomToneMapping( vec3 color ) { return color; }";if(T.ShaderChunk[k].includes(a))T.ShaderChunk[k]=T.ShaderChunk[k].replace(a,"vec3 CustomToneMapping( vec3 color ) { return mix(AgXToneMapping(color),NeutralToneMapping(color*.92),.35); }");else if(!T.ShaderChunk[k].includes("NeutralToneMapping(color*.92)"))console.warn("color.js: tone chunk not found in this three.js version");}
/* con contrast, sat all colours, vib weak colours only, exp light, sh tint of the shade, hi tint of the lights, earth how much red-orange-yellow ground is held back, bloom glow */
const D={con:1.06,vib:.20,sat:1.02,exp:1.0,sh:[-.008,-.002,.012],hi:[1.015,1.0,.985],earth:.16,bloom:.16};
export const LOOKS={day:{},village:{con:1.08,exp:1.04,sh:[.012,-.002,.020],hi:[1.045,1.0,.92],bloom:.22},storm:{con:1.10,vib:.22,exp:1.08,sh:[-.016,.003,.032],hi:[.965,1.0,1.04],bloom:.18},night:{con:1.08,exp:1.16,sh:[-.012,.002,.040],hi:[1.02,1.0,.97],bloom:.30},inside:{con:1.05,vib:.16}};
export const look=(n="day",o={})=>({...D,...(LOOKS[n]||{}),...o});
let C,g,P,U={};
function init(){C=document.createElement("canvas");g=C.getContext("webgl2",{preserveDrawingBuffer:true,antialias:false});if(!g)return;P=g.createProgram();for(const[t,s]of[[g.VERTEX_SHADER,`#version 300 es
in vec2 p;out vec2 u;void main(){u=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}`],[g.FRAGMENT_SHADER,`#version 300 es
precision highp float;in vec2 u;out vec4 o;uniform sampler2D t;uniform float con,vib,sat,ex,ea;uniform vec3 sh,hi;const vec3 Y=vec3(.27,.62,.11);
void main(){vec3 c=texture(t,u).rgb*ex;c=.46+(c-.46)*con;c=mix(c,smoothstep(vec3(-.02),vec3(1.02),c),.25);
 float l=dot(c,Y);c+=sh*(1.-smoothstep(0.,.55,l));c*=mix(vec3(1.),hi,smoothstep(.35,.95,l));
 float mx=max(c.r,max(c.g,c.b)),mn=min(c.r,min(c.g,c.b)),s=(mx-mn)/max(mx,.001);
 /* skin, soil and wood: no extra colour. Weak colours get the most, strong ones nearly none */
 float skin=smoothstep(0.,.12,c.r-c.g)*smoothstep(0.,.08,c.g-c.b);
 float a=mix(sat,1.,skin)+vib*(1.-s)*smoothstep(.03,.2,s)*(1.-.8*skin)-ea*skin*smoothstep(.45,.8,s);
 l=dot(c,Y);o=vec4(clamp(mix(vec3(l),c,a),0.,1.),1.);}`]]){const q=g.createShader(t);g.shaderSource(q,s);g.compileShader(q);if(!g.getShaderParameter(q,g.COMPILE_STATUS))console.error(g.getShaderInfoLog(q));g.attachShader(P,q);}
 g.linkProgram(P);g.useProgram(P);g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);const a=g.getAttribLocation(P,"p");g.enableVertexAttribArray(a);g.vertexAttribPointer(a,2,g.FLOAT,false,0,0);g.bindTexture(g.TEXTURE_2D,g.createTexture());for(const[k,v]of[[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE],[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR]])g.texParameteri(g.TEXTURE_2D,k,v);for(const n of["con","vib","sat","ex","ea","sh","hi"])U[n]=g.getUniformLocation(P,n);}
export function grade(src,d){if(!C)init();if(!g||g.isContextLost())return src;const w=src.width,h=src.height;if(C.width!==w||C.height!==h){C.width=w;C.height=h;}g.viewport(0,0,w,h);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,src);g.uniform1f(U.con,d.con);g.uniform1f(U.vib,d.vib);g.uniform1f(U.sat,d.sat);g.uniform1f(U.ex,d.exp);g.uniform1f(U.ea,d.earth);g.uniform3f(U.sh,...d.sh);g.uniform3f(U.hi,...d.hi);g.drawArrays(g.TRIANGLES,0,3);return C;}
