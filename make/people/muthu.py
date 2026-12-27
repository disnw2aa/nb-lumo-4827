from extra import *
reset()
s=Ch('muthu',dict(gender=1.,age=.52,muscle=.50,weight=.60,proportions=.46,height=.47,cupsize=.5,firmness=.5,race=dict(asian=.30,caucasian=.52,african=.18)),{'mouth-angles-up':1.0,'mouth-corner-puller':1.0,'mouth-open':.10,'mouth-laugh-lines-in':.6,'eyebrows-left-up':.8,'eyebrows-right-up':.8,'head-round':.5,'head-fat-incr':.25,'chin-width-incr':.2},SK+'middleage_asian_male/middleage_lightskinned_male_diffuse2.png',(128,86,60),hair='short01',brow='eyebrow010',lash='eyelashes01',haircol=(.016,.013,.011))
shirt(s,'nshirt',(214,120,52),(250,232,196),110);pants(s,'npants',(84,70,58));s.wear('shoes04')
s.arms=38;s.pose();s.mz=s.R('oris05').z;eyes(s)
fin(s)
