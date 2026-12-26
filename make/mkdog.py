import bpy,sys,math,os,numpy as np
COAT=os.environ.get('COAT','mani')
from mathutils import Matrix as Mx,Vector as V,Quaternion as Qn
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='dog.glb')
A=next(o for o in bpy.data.objects if o.type=='ARMATURE');M=bpy.data.objects['Object_206']
BAS={b.name:b.matrix_basis.copy() for b in A.pose.bones}   # the pose of the file itself: bones without own keys must stay in it
for t in list(A.animation_data.nla_tracks): A.animation_data.nla_tracks.remove(t)
A.animation_data.action=None
S=bpy.context.scene;S.render.fps=24
# slimmer, like a country dog
for v in M.data.vertices:
    x,y,z=v.co;b=max(0,min(1,(z-26)/16))
    k=1-.15*b*(1-.55*max(0,min(1,(-y-36)/8)))
    v.co.x=x*k
    if -16<y<14 and z<50: v.co.z=z+ (50-z)*.16*max(0,min(1,(z-28)/6))*(1-abs((y+2)/16)) # tucked belly
if COAT!='mani':   # thick winter coat
    nn=[v.normal.copy() for v in M.data.vertices]
    for v,k in zip(M.data.vertices,nn):
        x,y,z=v.co;t=max(0,min(1,(z-22)/14))*max(0,min(1,(y+52)/10))
        if y>30:t=max(t,.9)
        v.co+=k*t*(2.6 if COAT=='husky' else 1.7)
# colour: sandy tan, less white
im=max((i for i in bpy.data.images if i.size[0]>0),key=lambda i:('0' in i.name))
im=bpy.data.images['Image_0'] if 'Image_0' in bpy.data.images else im
w,h=im.size;P=np.array(im.pixels[:],dtype=np.float32).reshape(h,w,4)[::-1]
O0=P[...,:3].copy()
r,g,b=P[...,0],P[...,1],P[...,2];mx=np.maximum(np.maximum(r,g),b);mn=np.minimum(np.minimum(r,g),b)
yy,xx=np.mgrid[0:h,0:w]/w*700
fur=~(((yy<85)&(xx>200))|((yy<105)&(xx<200))|((xx>475)&(xx<535)&(yy>500)&(yy<690)))
pale=np.clip((mx-.5)/.25,0,1)*np.clip((.38-(mx-mn)/np.maximum(mx,.01))/.2,0,1)*fur
face=np.clip((yy-100)/6,0,1)*np.clip((296-yy)/6,0,1)*np.clip((252-xx)/6,0,1)
muz=np.exp(-(((xx-130)/62)**2+((yy-112)/36)**2)*.9)
k=pale*(.28+face*.62*(1-muz*.9));tan=np.array([.80,.63,.40]);
for c in range(3): P[...,c]=P[...,c]*(1-k)+P[...,c]*tan[c]*k
br=np.clip((.75-mx)/.2,0,1)*np.clip((mx-.12)/.1,0,1)*fur*np.clip(((mx-mn)-.08)/.1,0,1)
for c,m in enumerate((1.06,1.02,.98)): P[...,c]*=1+(m*1.10-1)*br
if COAT!='mani':
    rr,gg,bb=O0[...,0],O0[...,1],O0[...,2];q=np.clip(((rr-bb)-.10)/.22,0,1)[...,None];lum=(O0.mean(2)/.62)[...,None]
    C={'husky':(np.array([.93,.95,.98]),np.array([.25,.28,.34])),'wolf':(np.array([.70,.66,.60]),np.array([.33,.30,.27])),'pup':(np.array([.50,.44,.37]),np.array([.24,.20,.17]))}[COAT]
    N=np.clip((C[0]*(1-q)+C[1]*q)*np.clip(lum,.35,1.25)**.6,0,1);keep=(mx<.17)[...,None]|~fur[...,None]
    P[...,:3]=np.where(keep,O0,N)
tg=((xx>480)&(xx<527)&(yy>612)&(yy<694)) # soft pink tongue
lm=P[...,:3].max(2)
for c,(a,b2) in enumerate(((.62,.36),(.27,.24),(.29,.25))): P[...,c]=np.where(tg,np.clip(a+b2*lm,0,1),P[...,c])
im.pixels.foreach_set(np.clip(P[::-1],0,1).ravel());im.update();im.pack()
# red collar that follows the neck
from mathutils.bvhtree import BVHTree
def collar():
    me=M.data;T=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices[:] for p in me.polygons]);c0=V((0,-29.5,60.5));ax=V((0,-.80,.60)).normalized();u=V((1,0,0));w=ax.cross(u)
    N=56;vs=[];fs=[];prof=[(-1.5,.25),(-1.5,.95),(0,1.15),(1.5,.95),(1.5,.25)]
    rad=[]
    for i in range(N):
        a=2*math.pi*i/N;d=u*math.cos(a)+w*math.sin(a);r=[]
        for h in(-1.5,0,1.5):
            q=T.ray_cast(c0+ax*h,d,60);r.append((q[0]-c0-ax*h).length if q[0] else 10)
        rad.append(r)
    R=[[sum(rad[(i+k)%N][j] for k in range(-2,3))/5 for j in range(3)] for i in range(N)]
    print('neck',[round(min(x[1] for x in R),1),round(max(x[1] for x in R),1)])
    for i in range(N):
        a=2*math.pi*i/N;d=u*math.cos(a)+w*math.sin(a)
        for h,o in prof: vs.append(c0+ax*h+d*(R[i][0 if h<0 else 2 if h>0 else 1]+o))
    for i in range(N):
        for j in range(5):
            a,b=i*5+j,i*5+(j+1)%5;c,e=((i+1)%N)*5+(j+1)%5,((i+1)%N)*5+j;fs.append((a,b,c,e))
    # bell under the chin
    m=bpy.data.meshes.new('collar');m.from_pydata(vs,[],fs);m.update();o=bpy.data.objects.new('collar',m);bpy.context.scene.collection.objects.link(o)
    mt=bpy.data.materials.new('collar');mt.use_nodes=True;b=mt.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.62,.02,.025,1);b.inputs['Roughness'].default_value=.45;m.materials.append(mt)
    for p in m.polygons:p.use_smooth=True
    g={x.index:x.name for x in M.vertex_groups}
    for v in m.vertices:
        i=T.find_nearest(v.co);vi=min(me.polygons[i[2]].vertices,key=lambda k:(me.vertices[k].co-v.co).length)
        for q in me.vertices[vi].groups:
            n=g[q.group];(o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([v.index],q.weight,'REPLACE')
    o.parent=A;k=o.modifiers.new('a','ARMATURE');k.object=A
if COAT=='mani':collar()
bn={};
for x in A.data.bones: bn[x.name.split('_jnt')[0] if '_jnt' in x.name and '_end_' not in x.name else x.name]=x.name
R={x.name:x.matrix_local.copy() for x in A.data.bones};PA={x.name:(x.parent.name if x.parent else None) for x in A.data.bones};ORD=[x.name for x in A.data.bones]
H={n:R[n].to_translation() for n in R};X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
rot=lambda ax,d:Mx.Rotation(math.radians(d),4,ax)
LEG={'F':['shoulder','elbow','wrist','hand','LF_toes'],'B':['hip','knee','ankle','foot','LB_toes']}
def solve(p):
    """p: root=(dx,dy,dz), rots={bone:[(axis,deg),..]} in the parent's turned frame, legs={('L','F'):[dirs]} dirs in body frame or world"""
    G={};legs={}
    for (s,k),d in p.get('legs',{}).items():
        for n,v in zip(LEG[k],d): legs[bn[s+'_'+n] if not n.startswith('L') else bn[s+n[1:]]]=(V(v).normalized(),n)
    for n in ORD:
        g=G[PA[n]].copy() if PA[n] else Mx.Identity(4)
        s=next((q for q in bn if bn[q]==n),n)
        if s=='COG': g=Mx.Translation(V(p.get('root',(0,0,0))))@g
        hd=g@H[n]
        for ax,d in p.get('rots',{}).get(s,[]):
            a=(g.to_3x3()@ax).normalized();g=Mx.Translation(hd)@Mx.Rotation(math.radians(d),4,a)@Mx.Translation(-hd)@g
        if n in legs:
            v,nm=legs[n];side=s[0];nx={'shoulder':'_elbow','elbow':'_wrist','wrist':'_hand','hip':'_knee','knee':'_ankle','ankle':'_foot'}.get(nm)
            if nx: rd=H[bn[side+nx]]-H[n]
            elif nm=='hand': rd=V((0,-1,-.55))
            elif nm=='foot': rd=V((0,-1,-.42))
            else: rd=V((0,-1,-.1))
            base=G[bn['chest' if nm in('shoulder','elbow','wrist','hand','LF_toes') else 'pelvis']].to_3x3() if p.get('legframe','yaw')=='yaw' else Mx.Identity(3)
            if p.get('legframe','yaw')=='yaw':
                f=base@V((0,-1,0));an=math.atan2(f.x,-f.y);base=Mx.Rotation(an,3,Z)
                tw=(base@v);q=(base@rd).rotation_difference(tw).to_matrix()@base
            else: q=rd.rotation_difference(v).to_matrix()
            g=Mx.Translation(hd)@q.to_4x4()@Mx.Translation(-H[n])
        for piv,ax,d in p.get('about',{}).get(s,[]):
            c=G[PA[n]]@V(piv);a=(G[PA[n]].to_3x3()@ax).normalized();g=Mx.Translation(c)@Mx.Rotation(math.radians(d),4,a)@Mx.Translation(-c)@g
        if s in p.get('scale',{}): sc=p['scale'][s];g=g@Mx.Translation(H[n])@Mx.Diagonal((sc[0],sc[1],sc[2],1))@Mx.Translation(-H[n])
        G[n]=g
    return G
def apply(G):
    o={}
    for n in ORD:
        g=G[PA[n]] if PA[n] else Mx.Identity(4);o[n]=(g@R[n]).inverted()@(G[n]@R[n])
    return o
lerp=lambda a,b,t:a+(b-a)*t
def lids(k): return {f'{s}_upper_lid':[((x,-50.9,70.1),X,k*34)] for s,x in(('L',4.9),('R',-4.9))}|{f'{s}_lower_lid':[((x,-50.9,70.1),X,-k*10)] for s,x in(('L',4.9),('R',-4.9))}
def tail_wrap(y,p0=0): return {f'tail_{i}':[(Z,y),(X,p0 if i==1 else 0)] for i in range(1,8)}
def lie(t):
    b=math.sin(t*2*math.pi)
    L={}
    for s,q in(('L',1),('R',-1)):
        L[(s,'F')]=[(q*.12,.80,-.36),(0,-1,-.06),(-q*.05,-1,-.10),(0,-1,-.22),(0,-1,-.03)]
        L[(s,'B')]=[(q*.36,-.85,-.52),(q*.10,.96,-.24),(q*.05,-1,-.10),(0,-1,-.2),(0,-1,-.05)]
    r={'spine_1':[(X,2)],'spine_2':[(X,-1+b*.6)],'chest':[(X,3)],'neck_base':[(X,12+b)],'neck_mid':[(X,14)],'head':[(X,-4-b*.5)]}
    r|={'tail_1':[(X,-45)],'tail_2':[(X,-8),(Z,-14)],**{f'tail_{i}':[(Z,-16),(X,16)] for i in(3,4,5,6,7)}}
    r|={'breathe':[(X,0)]}
    return dict(root=(0,0,-30.3+b*.25),rots=r,legs=L,about=lids(1),scale={'breathe':(1+.05*b,)*3})
def curl(t,shiv=1):
    b=math.sin(t*2*math.pi*2);sh=math.sin(t*2*math.pi*26)*shiv*(.55+.45*math.sin(t*2*math.pi*3))
    L={}
    for s,q in(('L',1),('R',-1)):
        L[(s,'F')]=[(q*.1,.80,-.34),(q*-.1,-1,-.05),(.55,-.6,-.06),(.8,-.3,-.12),(.8,-.3,-.03)]
        L[(s,'B')]=[(q*.3,-.88,-.48),(q*.08,.97,-.2),(.2,-1,-.08),(.3,-1,-.12),(.3,-1,-.05)]
    r={'pelvis':[(Z,-24+sh*.5)],'spine_1':[(Z,16)],'spine_2':[(Z,20+sh*.6)],'chest':[(Z,20)],'neck_base':[(Z,30),(X,30)],'neck_mid':[(Z,34),(X,27)],'head':[(Z,32+sh*.8),(X,12),(Y,-10)]}
    r|={'tail_1':[(X,-52),(Z,-20)],**{f'tail_{i}':[(Z,-26),(X,12)] for i in range(2,8)}}
    r|={'L_ear_base':[(X,-14)],'R_ear_base':[(X,-14)]}
    return dict(root=(sh*.22,0,-32+b*.3),rots=r,legs=L,about=lids(1),scale={'breathe':(1+.05*b,)*3})
def two(a,c,l1,l2,s):
    dy,dz=c[0]-a[0],c[1]-a[1];L=min(math.hypot(dy,dz),(l1+l2)*.999);u=(dy/ math.hypot(dy,dz),dz/math.hypot(dy,dz));x=(l1*l1-l2*l2+L*L)/(2*L);h=math.sqrt(max(0,l1*l1-x*x));return (a[0]+u[0]*x-u[1]*h*s,a[1]+u[1]*x+u[0]*h*s)
STR=62.;HR=6.1
def trot(t): return walk(t,88.,.46,{('L','B'):0,('R','F'):.02,('R','B'):.5,('L','F'):.52},1)
def walk(t,STR=62.,D=.62,ph={('L','B'):0,('L','F'):.24,('R','B'):.5,('R','F'):.74},tr=0):
    L={};w=2*math.pi
    bz=math.sin(w*2*t+.6)*(.7+tr*1.3)-1.2-tr*.8
    for (s,k),o in ph.items():
        u=(t-o)%1.;q=1 if s=='L' else -1
        if u<D: c=u/D;y=lerp(-STR*D/2,STR*D/2,c);zf=0;roll=max(0,(c-.72)/.28)
        else: c=(u-D)/(1-D);e=c*c*(3-2*c);y=lerp(STR*D/2,-STR*D/2,e);zf=math.sin(math.pi*c)*(7.5 if k=='F' else 6);roll=1-min(1,c*1.5)
        lift=0 if u<D else math.sin(math.pi*min(1,c*1.05))
        if k=='F':
            sh=(-26.5,43.9+bz);foot=(-24.6+y,4+zf+roll*.2);an=math.radians(-6+roll*30+lift*58) # hand below wrist, folds back when lifted
            wr=(foot[0]-math.sin(an)*7.7,foot[1]+math.cos(an)*7.7);el=two(sh,wr,19.6,13.6,1)
            d=[(0,el[0]-sh[0],el[1]-sh[1]),(0,wr[0]-el[0],wr[1]-el[1]),(0,foot[0]-wr[0],foot[1]-wr[1]),(0,-1,-.55-roll*.5-lift*1.1),(0,-1,-.1-lift*1.0)]
        else:
            hp=(16.69,51.1+bz);foot=(26.5+y-7-tr,3.7+zf+roll*HR);an=math.radians(4+roll*15+lift*30)
            ak=(foot[0]+math.sin(an)*13.4,foot[1]+math.cos(an)*13.4);kn=two(hp,ak,19.9,20.6,-1)
            d=[(0,kn[0]-hp[0],kn[1]-hp[1]),(0,ak[0]-kn[0],ak[1]-kn[1]),(0,foot[0]-ak[0],foot[1]-ak[1]),(0,-1,-.42-roll*.45-lift*.5),(0,-1,-.1-roll*.1-lift*.4)]
        L[(s,k)]=d
    s1=math.sin(w*t);r={'pelvis':[(Z,s1*2.5),(Y,s1*2)],'chest':[(Z,-s1*2),(Y,-s1*1.5)],'neck_base':[(X,5+math.sin(w*2*t)*1.5)],'neck_mid':[(X,3)],'head':[(X,-6-math.sin(w*2*t+.4)*1.6)]}
    r|={f'tail_{i}':[(X,26 if i==1 else 17),(Z,math.sin(w*t-i*.35)*5)] for i in range(1,8)};r['jaw']=[(X,5)]
    return dict(root=(math.sin(w*t)*.5,0,bz),rots=r,legs=L,legframe='w')
def pant(t):
    """standing, mouth open, tongue out, quick breathing"""
    w=2*math.pi;b=math.sin(w*t*4)
    r={'chest':[(X,b*.5)],'neck_base':[(X,2+b*.7)],'head':[(X,3+b*.9)],'jaw':[(X,10+b*1.2)],'tongue_1':[(X,-4)],'tongue_2':[(X,0)],'tongue_3':[(X,6+b*1.5)],'tongue_4':[(X,14+b*1.5)],'tongue_5':[(X,14)],'tongue_6':[(X,8)]}
    r|={f'tail_{i}':[(X,-7)] for i in range(2,8)};r['tail_1']=[(X,-30)]
    r|={'L_ear_base':[(Y,14),(X,-16)],'R_ear_base':[(Y,-14),(X,-16)]}
    return dict(root=(0,0,b*.15),rots=r,scale={'tongue_1':(1.15,1.12,1.0),'breathe':(1+.07*b,)*3},about=lids(.12))
def peek(t):
    p=curl(t,0);o=max(0,min(1,(t-.18)/.10))*(1-max(0,min(1,(t-.72)/.10)));p['about']={k:v for k,v in lids(1-.85*o).items()};p['rots']['head']=[(Z,32-9*o),(X,12-7*o),(Y,-10+3*o)]
    e=math.sin(t*50)*o*5;p['rots']['L_ear_base']=[(X,-14+10*o+e)];p['rots']['R_ear_base']=[(X,-14+10*o)];return p
def liepeek(t):
    p=lie(t);o=max(0,min(1,(t-.18)/.08))*(1-max(0,min(1,(t-.80)/.08)));p['about']=lids(1-.80*o);p['rots']['head']=[(X,-4-5*o),(Y,4*o)];e=math.sin(t*60)*o*4;p['rots']['L_ear_base']=[(X,-8*o+e)];p['rots']['R_ear_base']=[(X,-8*o)];return p
def orig(name):
    """the actions of the bought file, every bone keyed (place and turn), so that no paw or whisker falls back to another rest pose"""
    a=next(q for q in bpy.data.actions if name in q.name);n=int(a.frame_range[1]);D=[]
    for b in A.pose.bones:b.matrix_basis=BAS[b.name]
    A.animation_data.action=a;A.animation_data.action_slot=a.slots[0]
    for f in range(0,min(n,240)+1,2):S.frame_set(f);D.append({b.name:b.matrix_basis.copy() for b in A.pose.bones if '_end_' not in b.name})
    A.animation_data.action=None;bpy.data.actions.remove(a);k=8;m=len(D)-1
    for i in range(k):   # soft loop
        w=(i+1)/k*.999
        for b in D[0]:
            x,y=D[m-k+i+1][b].decompose(),D[0][b].decompose();D[m-k+i+1][b]=Mx.LocRotScale(x[0].lerp(y[0],w),x[1].slerp(y[1],w),x[2].lerp(y[2],w))
    global FR;FR=D;return name,m
def bake(name,f,n,step=1):
    ac=bpy.data.actions.new(name);A.animation_data.action=ac
    last={}
    for fr in range(n+1):
        B=f(fr) if step==2 else apply(solve(f(fr/n)))
        for k,m in B.items():
            if '_end_' in k: continue
            l,q,s=m.decompose();pb=A.pose.bones[k];pb.rotation_mode='QUATERNION'
            if k in last and last[k].dot(q)<0:q.negate()
            last[k]=q.copy();pb.location=l;pb.rotation_quaternion=q;pb.scale=s
            pb.keyframe_insert('rotation_quaternion',frame=fr*step);pb.keyframe_insert('location',frame=fr*step)
            if (s-V((1,1,1))).length>1e-3 or 'tongue' in k or 'breathe' in k: pb.keyframe_insert('scale',frame=fr*step)
    ac.use_fake_user=True;return ac
ALL=dict(trot=(trot,16),sleep=(lambda t:curl(t,0),96),lie=(lie,72),peek=(peek,144),liepeek=(liepeek,144),curl=(curl,96),walk=(walk,24),pant=(pant,32));want=(sys.argv[1] if len(sys.argv)>1 else 'lie,curl,sleep,walk,trot,pant').split(',')
for k in want:
    if k in ALL:bake(k,*ALL[k])
    else:nm,m=orig(k);bake(k,lambda fr:FR[fr],m,2)
if len(sys.argv)>2 and sys.argv[2]=='view':
    S.render.engine='CYCLES';S.cycles.samples=10;S.render.resolution_x=420;S.render.resolution_y=360;bpy.data.objects['Icosphere'].hide_render=True
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.8,.9,1)
    s=bpy.data.lights.new('s','SUN');s.energy=3;so=bpy.data.objects.new('s',s);so.rotation_euler=(.8,.3,.5);S.collection.objects.link(so)
    bpy.ops.mesh.primitive_plane_add(size=900);c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;c.clip_end=1e5
    i=0
    for k in want:
        a=bpy.data.actions[k];A.animation_data.action=a;A.animation_data.action_slot=a.slots[0]
        for fr,d in ([(q,(1,-.02,.06)) for q in (range(0,24,2) if k=='walk' else range(0,16,2))] if k in('walk','trot') else [(3,(1,-.3,.25)),(3,(.5,-1,.5)),(3,(.2,-.1,1))]):
            S.frame_set(fr);d=V(d).normalized();co.location=V((0,-8,32))+d*250;co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler();S.render.filepath=f'v/p{i:02d}.png';i+=1;bpy.ops.render.render(write_still=True)
else:
    for a in list(bpy.data.actions):
        if '|' in a.name: bpy.data.actions.remove(a)
        elif '|' in a.name: a.name=a.name.split('|')[1].split('_')[0]
    for o in list(bpy.data.objects):
        if o.name=='Icosphere': bpy.data.objects.remove(o)
    bpy.ops.export_scene.gltf(filepath=COAT+'0.glb',export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_optimize_animation_size=True,export_image_format='WEBP',export_image_quality=88)
