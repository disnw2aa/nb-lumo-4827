from extra import *
reset()
s=Ch('paatti',dict(gender=0.,age=.52,muscle=.45,weight=.52,proportions=.6,height=.45,cupsize=.22,firmness=.5,race=dict(asian=.22,caucasian=.56,african=.22)),{'mouth-angles-up':.6,'head-age-incr':1.,'mouth-corner-puller':.45,'nose-flaring-incr':.45,'nose-hump-incr':.35,'nose-scale-vert-incr':.3,'head-round':.3},SK+'old_caucasian_female/old_lightskinned_female_diffuse.png',(146,100,72),hair='rehmanpolanski_hair_bun_brown',haircol=(.50,.49,.47),brow='eyebrow009',lash='eyelashes03')
hm=bpy.data.materials['paattihair'];nt=hm.node_tree
for t_ in list(nt.nodes):
    if t_.type=='TEX_IMAGE':
        a=np.asarray(Image.open(bpy.path.abspath(t_.image.filepath)).convert('RGBA')).astype(float);g_=a[...,:3].mean(2);g_=g_/np.percentile(g_[a[...,3]>128],60);k_=np.clip(g_[...,None]*np.array([150,148,144]),0,255);Image.fromarray(np.concatenate([k_,a[...,3:]],2).astype('u1')).save(P+'greybun.png');t_.image=bpy.data.images.load(P+'greybun.png')
    if t_.type=='MIX':t_.inputs[7].default_value=(1,1,1,1)
s.pose()
saree('paatti',(.30,.50,.36),(.80,.62,.22),(.50,.10,.10),(.78,.56,.18),(.42,.09,.10))
S=cl('saree_paatti',(3,1),r=.62,sh=.08)
R=s.R;ub=s.waist-.005   # long blouse down into the skirt, no bare waist or back
ax=R('upperarm01.L');el=R('lowerarm01.L');cutL=ax.lerp(el,.5);dl=(el-ax).normalized();cutR=V((-cutL.x,cutL.y,cutL.z));dr=V((-dl.x,dl.y,dl.z));nz=s.neck-.030
def f(c,w):
    if c.z<ub:return False
    q=cutL if c.x>0 else cutR;d=dl if c.x>0 else dr
    if (c-q).dot(d)>0 and abs(c.x)>abs(ax.x)*.98:return False
    r=math.hypot(c.x*1.0,(c.z-nz-.035)*.9);return not(r<.074 and c.z>nz-.06) and c.z<s.neck+.0
def sn(v,s):
    c=v.co
    if abs(c.x)<.125 and c.z>nz-.075:
        a=math.atan2((c.z-nz-.035)*.9,c.x);p=V((.074*math.cos(a),c.y,nz+.035+.074*math.sin(a)/.9));q=s.T.find_nearest(p);v.co=q[0]
s.shell('blouse',cl('blouse_paatti',(6,6),r=.75,sh=.2),.007,f,[(V((0,0,ub)),V((0,0,1))),(cutL,dl),(cutR,dr)],snap=sn)
s.tube('skirt',s.waist-.03,.035,S,rows=64,n=260,pleat=.010,flare=.045,folds=(7,18),seed=9,front=1.4,frames=26)
s.roll(s.waist-.028,cl('blouse',(6,.3)),h=.02,t=.006) if False else None
# pallu: from the right waist, across the front, over the left shoulder, down the back
sh=R('upperarm01.L');sx=sh.x*.60;W=s.waist;front=[ # (upper edge, lower edge): the cloth covers the whole chest, from the right armpit to the left shoulder
 (V((-.17,.09,W+.12)),V((-.17,.09,W-.09))),(V((-.17,-.04,sh.z-.20)),V((-.15,-.12,W-.09))),(V((-.150,-.16,sh.z-.13)),V((-.04,-.2,W-.08))),(V((-.105,-.24,sh.z-.055)),V((.08,-.2,W-.06))),(V((-.045,-.22,sh.z-.015)),V((.165,-.14,W+.02))),(V((sx-.085,-.1,sh.z+.045)),V((sx+.095,-.1,sh.z-.05))),(V((sx-.060,0,sh.z+.12)),V((sx+.080,0,sh.z+.08))),(V((sx-.065,.13,sh.z+.02)),V((sx+.085,.13,sh.z-.02))),(V((sx-.09,.22,sh.z-.2)),V((sx+.095,.2,sh.z-.2))),(V((sx-.11,.22,W+.08)),V((sx+.10,.2,W+.08))),(V((sx-.12,.24,W-.18)),V((sx+.10,.23,W-.18))),(V((sx-.13,.25,W-.36)),V((sx+.10,.24,W-.36)))]
def spl(pts,t):
    n=len(pts)-1;x=t*n;i=min(int(x),n-1);u=x-i;p=lambda k:pts[max(0,min(n,k))];a,b,c,d=p(i-1),p(i),p(i+1),p(i+2);return .5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)
rows,cols=150,64;g=np.zeros((rows,cols,3));up=[a for a,b in front];lo=[b for a,b in front]
bl=[o for o in s.o if o.name.startswith(('blouse','skirt'))];vs,fs=[],[]
for o in[s.body]+bl:
    me=bake(o).data if o is not s.body else o.data;k=len(vs);vs+=[v.co.copy() for v in me.vertices]
    for p in me.polygons:
        if o is s.body and min(s.va[i] for i in p.vertices)>=.3:continue
        if o is not s.body and min(abs(me.vertices[i].co.x) for i in p.vertices)>abs(ax.x)*1.0 and max(me.vertices[i].co.z for i in p.vertices)<ax.z-.01:continue   # sleeve: the pallu must not cling to it
        fs.append([i+k for i in p.vertices])
B=BVHTree.FromPolygons(vs,fs)
for i in range(rows):
    t=i/(rows-1);a=spl(up,t);b=spl(lo,t)
    for j in range(cols):
        v=j/(cols-1);p=a.lerp(b,v)
        if t<.80:
            c,no,_,_=B.find_nearest(p);
            if c:
                d=(p-c);out=no if d.dot(no)>0 or d.length<.12 else no
                p=c+out*(.013)
        g[i,j]=p
for _ in range(10):
    g[1:-1]=(g[:-2]+2*g[1:-1]+g[2:])/4;g[:,1:-1]=(g[:,:-2]+2*g[:,1:-1]+g[:,2:])/4
for i in range(rows):
    for j in range(cols):
        p=V(g[i,j]);c,no,_,_=B.find_nearest(p);t=i/(rows-1);v=j/(cols-1);fold=.006*(1+math.sin(v*2*math.pi*(5 if t>.35 else 3.4)+t*3))*min(1,t*5+.2)
        d=(p-c).dot(no)
        if t<.86 or d<.022:p=p+no*max(0,.032-d)
        g[i,j]=p+no*fold
# front part: never behind the blouse or skirt when seen from the front
for i in range(rows):
    t=i/(rows-1)
    if .04<t<.56:
        for j in range(cols):
            x,y_,z_=g[i,j];h=B.ray_cast(V((x,-.9,z_)),V((0,1,0)),1.2)
            if h[0] and h[1].y<-.25:g[i,j,1]=min(y_,h[0].y-.010-.003*(1+math.sin(j/(cols-1)*21+t*3)))
for _ in range(2):g[1:-1]=(g[:-2]+2*g[1:-1]+g[2:])/4
for o in list(bpy.data.objects):
    if o.name.endswith('_b') and o not in s.o:bpy.data.objects.remove(o)
o=grid('pallu',g,False,cl('pallu_paatti',(1,4),r=.6,sh=.08));o['kind']='pallu';solid(o,.0018,0);s.o.append(o)
# pottu (bindi) and gold studs, bangles
gold=mat('gold',(.95,.62,.18),rough=.25);gold.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1
ez=R('eye.L').z+.031;h=s.T.ray_cast(V((0,-.6,ez)),V((0,1,0)),.8)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.0045,location=h[0]);q=bpy.context.object;q.scale=(1,.3,1);setm(q,mat('pottu',(.45,.01,.02),rough=.6));q['kind']='head';s.o.append(q)
for sd in(1,-1):
    w=R('wrist.L' if sd>0 else 'wrist.R');e=R('lowerarm01.L' if sd>0 else 'lowerarm01.R');d=(w-e).normalized()
    for k in range(4):
        bpy.ops.mesh.primitive_torus_add(major_radius=.0315-.0003*k,minor_radius=.0017,location=w-d*(.012+.0065*k),rotation=d.to_track_quat('Z','Y').to_euler());q=bpy.context.object;bpy.ops.object.shade_smooth();setm(q,gold if k%3==0 else mat('ban',(.02,.22,.09),rough=.2));s.o.append(q)
fin(s)
