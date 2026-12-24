from common import *
reset()
s=Ch('kutty',dict(gender=1.,age=.13,muscle=.45,weight=.48,proportions=.5,height=.5,cupsize=.5,firmness=.5,race=dict(asian=.22,caucasian=.56,african=.22)),{'mouth-angles-up':.7,'head-round':.4},SK+'young_caucasian_male/young_lightskinned_male_diffuse.png',(146,96,66),hair='short01',brow='eyebrow010',lash='eyelashes02')
s.wear('namuhekam_male_polo_shirt',cl('veshti',(5,5)));s.wear('toigo_wool_pants',cl('khaki',(5,5),k=(.62,.5,.42)))
s.pose()
for v in s.co[0].data.vertices:v.co+=v.normal*.005
p=s.co[1];bm=bmesh.new();bm.from_mesh(p.data);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,s.knee+.035),plane_no=(0,0,1),clear_inner=True)
for v in bm.verts:
    if v.co.z<s.waist-.1:
        cx=(.075 if v.co.x>0 else -.075);k=(s.waist-.1-v.co.z)/(s.waist-.1-s.knee)*.014;d=V((v.co.x-cx,v.co.y-s.ax.y,0));v.co+=d.normalized()*k
bm.to_mesh(p.data);bm.free();solid(p,.003,1,0)
print('H',s.H);fin(s)
