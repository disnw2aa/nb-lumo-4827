from common import *
reset()
s=Ch('karthik',dict(gender=1.,age=.52,muscle=.55,weight=.47,proportions=.65,height=.5,cupsize=.5,firmness=.5,race=dict(asian=.22,caucasian=.58,african=.20)),{'mouth-angles-up':.5,'nose-flaring-incr':.2},SK+'young_caucasian_male/young_lightskinned_male_diffuse.png',(140,92,64),hair='short04',brow='eyebrow010',lash='eyelashes01')
d=D+'sys/clothes/male_casualsuit01/';import numpy as np
from PIL import Image
f=[x for x in glob.glob(d+'*diffuse*.png')][0];n=glob.glob(d+'*normal*.png');im=Image.open(f).convert('RGB');
s.wear('male_casualsuit01',mat('suit',tex=f,nor=n[0] if n else None,rough=.85,spec=.15))
s.wear('shoes04')
s.pose(lambda r:None);s.mz=s.R('oris05').z
# safety helmet
top=max(v.co.z for v in s.body.data.vertices);c=s.R('head');cy=c.y+.012;hz=top-.062;y=mat('helmet',(.95,.62,.02),rough=.28,spec=.5);n=96;R=[]
rx,ry,rz=.100,.122,.088
for i in range(15):
    a=i/14*math.pi/2;R.append([((rx*math.cos(a)**.8)*math.cos(t),cy+(ry*math.cos(a)**.8)*math.sin(t),hz+rz*math.sin(a)+.0045*math.exp(-(math.cos(t)*math.cos(a)/.13)**2)*min(1,math.sin(a)*2)) for t in np.arange(n)*2*math.pi/n])
Rb=[]
for k,(e,dz) in enumerate(((0,.0),(.006,-.004),(.016,-.007),(.018,-.010),(.014,-.011))):
    Rb.append([((rx+e)*math.cos(t),cy+(ry+e+(.034*max(0,-math.sin(t))**2.2*min(1,k/2)))*math.sin(t),hz+dz-.006*max(0,-math.sin(t))**2*min(1,k/2)) for t in np.arange(n)*2*math.pi/n])
o=grid('helmet',np.array(Rb[::-1]+R),True,y);solid(o,.0025,-1);s.o.append(o)
at=s.body.data.attributes['hid'].data
for i,v in enumerate(s.body.data.vertices):
    if s.waist-.2<v.co.z<s.R('upperarm01.L').z+.09 and s.va[i]<.6 and (abs(v.co.x)>.075 or v.co.z<s.R('upperarm01.L').z-.02):at[i].value=1.
s.o[-1]['kind']='head';fin(s)
