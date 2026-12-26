from extra import *
reset()
s=Ch('biologist',dict(gender=1.,age=.62,muscle=.52,weight=.50,proportions=.6,height=.52,cupsize=.5,firmness=.5,race=dict(asian=.05,caucasian=.92,african=.03)),{'mouth-angles-up':.3,'nose-flaring-incr':.1},SK+'middleage_caucasian_male/'+[f for f in os.listdir(SK+'middleage_caucasian_male') if 'diffuse' in f and f.endswith('.png')][0],(196,146,116),hair='short02',brow='eyebrow010',lash='eyelashes01',haircol=(.10,.07,.045))
shirt(s,'nshirt',(110,74,42),(70,44,24),70);pants(s,'npants',(66,70,54));s.wear('shoes04')
s.arms=38;s.pose();s.mz=s.R('oris05').z;eyes(s);s.moustache('thin');fin(s)
