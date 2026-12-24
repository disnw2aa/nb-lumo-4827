from extra import *
reset()
s=Ch('mani',dict(gender=1.,age=.60,muscle=.52,weight=.62,proportions=.45,height=.45,cupsize=.5,firmness=.5,race=dict(asian=.26,caucasian=.52,african=.22)),{'mouth-angles-up':.65,'mouth-corner-puller':.7,'eyebrows-left-up':.35,'eyebrows-right-up':.35,'nose-flaring-incr':.35,'head-oval':.4,'head-fat-incr':.2},SK+'middleage_asian_male/middleage_lightskinned_male_diffuse2.png',(122,81,56),hair='short01',brow='eyebrow012',lash='eyelashes01',haircol=(.016,.013,.011))
shirt(s,'nshirt',(196,138,40),(120,40,30),96);pants(s,'npants',(58,62,70));s.wear('shoes04')
s.arms=38;s.pose();s.mz=s.R('oris05').z;eyes(s)
s.moustache('thin');fin(s)
