from extra import *
reset()
s=Ch('kannan',dict(gender=1.,age=.76,muscle=.56,weight=.60,proportions=.48,height=.40,cupsize=.5,firmness=.5,race=dict(asian=.16,caucasian=.60,african=.24)),{'mouth-angles-up':.5,'mouth-corner-puller':.35,'eyebrows-left-up':.2,'eyebrows-right-up':.2,'nose-hump-incr':.35,'nose-scale-vert-incr':.25,'head-round':.6,'head-fat-incr':.25},SK+'middleage_caucasian_male/middleage_lightskinned_male_diffuse.png',(120,79,54),hair='short04',brow='eyebrow012',lash='eyelashes01',haircol=(.03,.027,.025))
v=cl('veshti',(2.2,2.2),k=(.96,.91,.80))
s.wear('toigo_harem_pants',v,sub=1);shirt(s,'kshirt',(214,200,168))
s.pose();s.mz=s.R('oris05').z;eyes(s)
tied(s,s.co[0],v,s.co[1])
turban(s,cl('veshti',(4,.3)),seed=4)
s.moustache();fin(s)
