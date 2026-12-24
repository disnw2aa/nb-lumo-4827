from extra import *
reset()
s=Ch('thatha',dict(gender=1.,age=.9,muscle=.42,weight=.5,proportions=.45,height=.40,cupsize=.5,firmness=.4,race=dict(asian=.2,caucasian=.58,african=.22)),{'mouth-angles-up':.6,'mouth-corner-puller':.45,'eyebrows-left-up':.3,'eyebrows-right-up':.3,'nose-flaring-incr':.4,'nose-hump-incr':.3},SK+'old_caucasian_male/old_lightskinned_male_diffuse.png',(128,86,60),hair='short02',brow='eyebrow012',lash='eyelashes01',haircol=(.62,.61,.58))
v=cl('veshti',(2.2,2.2),k=(1,.98,.92))
s.wear('toigo_harem_pants',v,sub=1);shirt(s,'tshirt',(236,232,220))
s.pose();s.mz=s.R('oris05').z;eyes(s)
tied(s,s.co[0],v,s.co[1])
over(s,s.co[1],lambda:towel(s,cl('veshti_border',(1,1),k=(.86,.42,.20)),side=1,w=.115,l0=.37,l1=.33));s.o[-1]['kind']='towel'
s.moustache(grey=1);fin(s)
