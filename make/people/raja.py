from common import *
reset()
s=Ch('raja',dict(gender=1.,age=.46,muscle=.5,weight=.55,proportions=.6,height=.47,cupsize=.5,firmness=.5,race=dict(asian=.25,caucasian=.45,african=.30)),{'mouth-angles-up':.6,'mouth-corner-puller':.85,'mouth-elevation':.15,'eyebrows-left-up':.45,'eyebrows-right-up':.45,'eyebrows-left-inner-up':.3,'eyebrows-right-inner-up':.3,'nose-flaring-incr':.4,'head-round':.55,'chin-width-incr':.15},SK+'young_asian_male/'+[f for f in os.listdir(SK+'young_asian_male') if 'diffuse' in f and f.endswith('.png')][0],(140,94,66),hair='short02',brow='eyebrow010',lash='eyelashes01',haircol=(.016,.013,.011))
from PIL import Image
d=D+'ext/shirts01/clothes/namuhekam_male_polo_shirt/';a=np.asarray(Image.open(d+'Polo_Base_Color.png').convert('L').resize((1024,1024))).astype(float);a=a/np.percentile(a,85);rd=np.clip(a[...,None]*np.array([150,10,14]),0,255).astype('u1');Image.fromarray(rd).save(P+'polo.jpg',quality=92)
s.wear('namuhekam_male_polo_shirt',mat('polosuit',tex=P+'polo.jpg',nor=d+'Polo_Normal_OpenGL.png',rough=.85,spec=.15))
d=D+'ext/pants01/clothes/toigo_wool_pants/';a=np.asarray(Image.open(d+'Pants_wool.png').convert('L').resize((1024,1024))).astype(float);a=a/np.percentile(a,80);Image.fromarray(np.clip(a[...,None]*np.array([34,46,84]),0,255).astype('u1')).save(P+'pants.jpg',quality=92)
s.wear('toigo_wool_pants',mat('pantsuit',tex=P+'pants.jpg',rough=.9,spec=.1))
s.wear('shoes04')
s.arms=36;s.pose();s.mz=s.R('oris05').z
top=max(v.co.z for v in s.body.data.vertices);hr=s.o[4];bm=bmesh.new();bm.from_mesh(hr.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>top-.050-.012*max(0,(v.co.y-s.R('head').y)/.1)],context='VERTS');bm.to_mesh(hr.data);bm.free()
# cap: round crown and a curved peak
top=max(v.co.z for v in s.body.data.vertices);c=s.R('head');cy=c.y+.010;hz=top-.056;y=mat('cap',(.05,.12,.34),rough=.8,spec=.15);n=96;R=[];rx,ry,rz=.094,.117,.071
for i in range(15):
    q=i/14*math.pi/2;R.append([((rx*math.cos(q)**.7)*math.cos(t),cy+(ry*math.cos(q)**.7)*math.sin(t),hz+rz*math.sin(q)-.018*max(0,math.sin(t))*math.cos(q)) for t in np.arange(n)*2*math.pi/n])
o=grid('cap',np.array(R),True,y);solid(o,.002,-1);s.o.append(o);s.o[-1]['kind']='head'
Pk=[]
for i in range(9):
    u=i/8;Pk.append([((rx+.001)*math.cos(t)*(1+.02*u),cy+(ry+.001+.050*u*max(0,-math.sin(t))**.7)*math.sin(t),hz+.012+.010*math.sin(u*2.6)-.012*u*u-.020*u*abs(math.cos(t))**2) for t in np.linspace(math.pi*1.16,math.pi*1.84,50)])
o=grid('peak',np.array(Pk),False,mat('capp',(.03,.08,.24),rough=.8,spec=.2));solid(o,.0025,1);s.o.append(o);s.o[-1]['kind']='head'
fin(s)
