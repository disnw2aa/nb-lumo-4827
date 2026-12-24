from extra import *
reset()
s=Ch('murugan',dict(gender=1.,age=.50,muscle=.66,weight=.44,proportions=.58,height=.45,cupsize=.5,firmness=.5,race=dict(asian=.24,caucasian=.54,african=.22)),{'mouth-angles-up':.6,'mouth-corner-puller':.55,'eyebrows-left-up':.3,'eyebrows-right-up':.3,'nose-flaring-incr':.2,'head-square':.35,'chin-width-incr':.45,'chin-height-incr':.2},SK+'young_asian_male/'+[f for f in os.listdir(SK+'young_asian_male') if 'diffuse' in f and f.endswith('.png')][0],(126,84,58),hair='short02',brow='eyebrow010',lash='eyelashes01',haircol=(.016,.013,.011))
sh=shirt(s,'mshirt',(38,92,120),(225,215,190));pants(s,'mpants',(116,98,74));s.wear('shoes04')
s.arms=36;s.pose();s.mz=s.R('oris05').z;eyes(s)
turban(s,cl('red',(4,.3)))
s.moustache('thin',n=300);fin(s)
