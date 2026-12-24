from extra import *
reset()
s=Ch('meena',dict(gender=0.,age=.42,muscle=.42,weight=.42,proportions=.7,height=.50,cupsize=.42,firmness=.65,race=dict(asian=.30,caucasian=.54,african=.16)),{'mouth-angles-up':.7,'mouth-corner-puller':.5,'head-round':.8,'nose-width1-decr':.3,'nose-scale-vert-decr':.35,'l-cheek-volume-incr':.35,'r-cheek-volume-incr':.35,'mouth-lowerlip-volume-incr':.3},D+'ext/skins01/skins/cutoff3d_indian_female_skin/indian_skin2e.png',(134,88,61),hair='rehmanpolanski_hair_bun_brown',haircol=(.007,.006,.006),brow='eyebrow009',lash='eyelashes03')
s.pose()
saree('meena',(.05,.34,.40),(.90,.80,.45),(.88,.45,.14),(.45,.06,.14))
S=cl('saree_meena',(3,1),r=.62,sh=.08)
R=s.R;ub=R('spine02').z+.015   # blouse ends under the bust
ax=R('upperarm01.L');el=R('lowerarm01.L');cutL=ax.lerp(el,.5);dl=(el-ax).normalized();cutR=V((-cutL.x,cutL.y,cutL.z));dr=V((-dl.x,dl.y,dl.z));nz=s.neck-.045
def f(c,w):
    if c.z<ub:return False
    q=cutL if c.x>0 else cutR;d=dl if c.x>0 else dr
    if (c-q).dot(d)>0 and abs(c.x)>abs(ax.x)*.98:return False
    r=math.hypot(c.x*1.0,(c.z-nz-.035)*.9);return not(r<.088 and c.z>nz-.06) and c.z<s.neck+.0
def sn(v,s):
    c=v.co
    if abs(c.x)<.125 and c.z>nz-.075:
        a=math.atan2((c.z-nz-.035)*.9,c.x);p=V((.088*math.cos(a),c.y,nz+.035+.088*math.sin(a)/.9));q=s.T.find_nearest(p);v.co=q[0]
s.shell('blouse',cl('blouse_meena',(6,6),r=.6,sh=.2),.005,f,[(V((0,0,ub)),V((0,0,1))),(cutL,dl),(cutR,dr)],snap=sn)
s.tube('skirt',s.waist-.03,.035,S,rows=64,n=260,pleat=.010,flare=.045,folds=(7,18),seed=9,front=1.4,frames=26)
s.roll(s.waist-.028,cl('blouse',(6,.3)),h=.02,t=.006) if False else None
# pallu: from the right waist, across the front, over the left shoulder, down the back
sh=R('upperarm01.L');sx=sh.x*.60;W=s.waist;front=[ # (upper edge, lower edge)
 (V((-.17,.06,W+.05)),V((-.17,.06,W-.09))),(V((-.15,-.12,W+.12)),V((-.12,-.14,W-.08))),(V((-.10,-.2,W+.24)),V((.03,-.2,W-.07))),(V((-.045,-.25,sh.z-.13)),V((.14,-.18,W-.02))),(V((.01,-.2,sh.z-.05)),V((.18,-.12,W+.15))),(V((sx-.055,-.1,sh.z+.05)),V((sx+.075,-.1,sh.z-.02))),(V((sx-.045,0,sh.z+.12)),V((sx+.075,0,sh.z+.08))),(V((sx-.055,.13,sh.z+.02)),V((sx+.08,.13,sh.z-.02))),(V((sx-.08,.22,sh.z-.2)),V((sx+.09,.2,sh.z-.2))),(V((sx-.10,.22,W+.08)),V((sx+.10,.2,W+.08))),(V((sx-.12,.26,W-.18)),V((sx+.10,.25,W-.18))),(V((sx-.13,.27,W-.42)),V((sx+.10,.26,W-.42)))]
def spl(pts,t):
    n=len(pts)-1;x=t*n;i=min(int(x),n-1);u=x-i;p=lambda k:pts[max(0,min(n,k))];a,b,c,d=p(i-1),p(i),p(i+1),p(i+2);return .5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)
rows,cols=150,44;g=np.zeros((rows,cols,3));up=[a for a,b in front];lo=[b for a,b in front]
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
                p=c+out*(.009)
        g[i,j]=p
for _ in range(10):
    g[1:-1]=(g[:-2]+2*g[1:-1]+g[2:])/4;g[:,1:-1]=(g[:,:-2]+2*g[:,1:-1]+g[:,2:])/4
for i in range(rows):
    for j in range(cols):
        p=V(g[i,j]);c,no,_,_=B.find_nearest(p);t=i/(rows-1);v=j/(cols-1);fold=.006*(1+math.sin(v*2*math.pi*(5 if t>.35 else 3.4)+t*3))*min(1,t*5+.2)
        d=(p-c).dot(no)
        if t<.86 or d<.022:p=p+no*max(0,.020-d)
        g[i,j]=p+no*fold
# front part: never behind the blouse or skirt when seen from the front
for i in range(rows):
    t=i/(rows-1)
    if .08<t<.52:
        for j in range(cols):
            x,y_,z_=g[i,j];h=B.ray_cast(V((x,-.9,z_)),V((0,1,0)),1.2)
            if h[0] and h[1].y<-.25:g[i,j,1]=min(y_,h[0].y-.010-.003*(1+math.sin(j/(cols-1)*21+t*3)))
for _ in range(2):g[1:-1]=(g[:-2]+2*g[1:-1]+g[2:])/4
for o in list(bpy.data.objects):
    if o.name.endswith('_b') and o not in s.o:bpy.data.objects.remove(o)
o=grid('pallu',g,False,cl('pallu_meena',(1,4),r=.6,sh=.08));o['kind']='pallu';solid(o,.0018,0);s.o.append(o)
# pottu (bindi) and gold studs, bangles
gold=mat('gold',(.95,.62,.18),rough=.25);gold.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1
ez=R('eye.L').z+.031;h=s.T.ray_cast(V((0,-.6,ez)),V((0,1,0)),.8)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.0045,location=h[0]);q=bpy.context.object;q.scale=(1,.3,1);setm(q,mat('pottu',(.45,.01,.02),rough=.6));q['kind']='head';s.o.append(q)
for sd in(1,-1):
    w=R('wrist.L' if sd>0 else 'wrist.R');e=R('lowerarm01.L' if sd>0 else 'lowerarm01.R');d=(w-e).normalized()
    for k in range(4):
        bpy.ops.mesh.primitive_torus_add(major_radius=.0315-.0003*k,minor_radius=.0017,location=w-d*(.012+.0065*k),rotation=d.to_track_quat('Z','Y').to_euler());q=bpy.context.object;bpy.ops.object.shade_smooth();setm(q,gold if k%3==0 else mat('ban',(.02,.22,.09),rough=.2));s.o.append(q)
# jasmine flowers round the bun
hb=s.o[4].data;hv=np.array([v.co for v in hb.vertices]);bk=hv[hv[:,1]>np.percentile(hv[:,1],82)];cc=V(bk.mean(0));rad=.058
fm=mat('malli',(.93,.91,.82),rough=.7);q=random.Random(1);bm=bmesh.new()
for i in range(120):
    a=i/120*2*math.pi;yy=hv[:,1].max()-.052+q.uniform(-.009,.009);p=V((cc.x+(rad+q.uniform(-.005,.007))*math.cos(a),yy,cc.z+(rad+q.uniform(-.005,.007))*math.sin(a)));bmesh.ops.create_uvsphere(bm,u_segments=7,v_segments=5,radius=q.uniform(.0045,.0065),matrix=M.Translation(p))
me=bpy.data.meshes.new('malli');bm.to_mesh(me);bm.free();o=bpy.data.objects.new('malli',me);bpy.context.scene.collection.objects.link(o);me.materials.append(fm);o['kind']='head';s.o.append(o);print('bun',cc,hv.max(0))
fin(s)
