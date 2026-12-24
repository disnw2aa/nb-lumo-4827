import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from lib import *
P0=W;rnd=random.Random(3)
SK=D+'sys/skins/'
def rot(r,name,axis,deg):
    p=r.pose.bones[name];bpy.context.view_layer.update();m=p.matrix.copy();t=M.Translation(m.translation);p.matrix=t@M.Rotation(math.radians(deg),4,V(axis))@t.inverted()@m;bpy.context.view_layer.update()
def curl(r,s,k=1):
    for f in(2,3,4,5):
        for j,a in((1,16),(2,24),(3,14)):
            p=r.pose.bones.get(f'finger{f}-{j}.{s}');p.rotation_mode='XYZ';p.rotation_euler.x=math.radians(a*k)
def wave(th,seed,n):
    q=random.Random(seed);return sum(q.uniform(.5,1)*np.sin(th*round(q.uniform(*n))+q.uniform(0,6.28)) for _ in range(6))/3
class Ch:
    def __init__(s,name,macro,tg,skinfile,tone,hair=None,brow='eyebrow001',lash='eyelashes02',haircol=None,arms=34,shape=None):
        s.n=name;s.b=human(macro,tg);s.r=H.add_builtin_rig(s.b,'default');s.o=[]
        s.eye=asset('high-poly',s.b,'Eyes',mat(name+'eye',tex=brown(),rough=.12,spec=.35,alpha=True),1)
        s.hc=haircol or(.035,.028,.024)
        s.brow=asset(brow,s.b,'Eyebrows',mat(name+'brow',tex=glob.glob(D+'sys/eyebrows/'+brow+'/*.png')[0],alpha=True,rough=.8,mul=[min(1,c*4+.05) for c in s.hc]),0)
        s.lash=asset(lash,s.b,'Eyelashes',mat(name+'lash',tex=glob.glob(D+'sys/eyelashes/'+lash+'/*.png')[0],alpha=True,rough=.8,mul=(.05,.04,.04)),0)
        s.hair=None
        if hair:s.hair=asset(hair,s.b,'Hair',mat(name+'hair',tex=glob.glob(os.path.dirname(fd(hair))+'/*diffuse*.png')[0] if glob.glob(os.path.dirname(fd(hair))+'/*diffuse*.png') else [x for x in glob.glob(os.path.dirname(fd(hair))+'/*.png')][0],alpha=True,rough=.62,spec=.2,mul=hairmul(hair,s.hc)),0)
        s.skin=mat(name+'skin',tex=skin(skinfile,W+f'sk_{name}.jpg',tone),rough=.56,sss=.08,spec=.3);setm(s.b,s.skin);s.clo=[];s.arms=arms
    def wear(s,n,m=None,sub=1):
        o=asset(n,s.b,'Clothes',m,sub);s.clo.append(o);return o
    def pose(s,extra=None):
        r=s.r
        for q,k in(('L',1),('R',-1)):
            rot(r,'upperarm01.'+q,(0,1,0),k*s.arms);rot(r,'lowerarm01.'+q,(1,0,0),-14);rot(r,'upperleg01.'+q,(0,1,0),k*4.5);rot(r,'foot.'+q,(0,1,0),-k*4.5);curl(r,q)
        if extra:extra(r)
        bpy.context.view_layer.update()
        hid=set()
        for m in list(s.b.modifiers):
            if m.type=='MASK':
                gi=s.b.vertex_groups.get(m.vertex_group)
                if gi and m.invert_vertex_group:hid|={v.index for v in s.b.data.vertices if any(g.group==gi.index and g.weight>.5 for g in v.groups)}
                s.b.modifiers.remove(m)
        print('hidden',len(hid))
        body=bake(s.b);w=bw(s.b,['body'])
        s.tor=None
        # keep only the real body, drop the helper shapes
        gi=s.b.vertex_groups['body'].index;keep=np.array([any(g.group==gi and g.weight>.5 for g in v.groups) for v in s.b.data.vertices])
        s.wt=bw(s.b,['spine','neck','breast','clavicle','pelvis','upperleg01','shoulder01'])*keep;s.wa=bw(s.b,['upperarm','lowerarm','wrist','finger','metacarpal'])
        bm=bmesh.new();bm.from_mesh(body.data);bm.verts.ensure_lookup_table()
        ly=bm.verts.layers.float.new('wt');la=bm.verts.layers.float.new('wa');lh=bm.verts.layers.float.new('hid')
        for i,v in enumerate(bm.verts):v[ly]=s.wt[i];v[la]=s.wa[i];v[lh]=1. if i in hid else 0.
        bmesh.ops.delete(bm,geom=[v for i,v in enumerate(bm.verts) if not keep[i]],context='VERTS');bm.to_mesh(body.data);bm.free();body.data.update()
        for p in body.data.polygons:p.use_smooth=True
        s.body=body;s.o=[body]+[bake(x) for x in(s.eye,s.brow,s.lash,s.hair) if x]
        s.co=[bake(x) for x in s.clo];s.o+=s.co
        for x in s.o:
            for p in x.data.polygons:p.use_smooth=True
        at=body.data.attributes;s.vt=np.array([a.value for a in at['wt'].data]);s.va=np.array([a.value for a in at['wa'].data])
        s.T=tree(body);s.TT=tree(body,lambda p:min(s.va[i] for i in p.vertices)<.35);s.TL=tree(body,lambda p:max(s.va[i] for i in p.vertices)<.05)
        bh={p.name:(r.matrix_world@p.head).copy() for p in r.pose.bones};R=lambda n:bh[n]
        s.waist=R('spine04').z+.01;print('hand',R('finger3-1.L'),R('wrist.L'),'waist',s.waist);s.neck=R('neck01').z;s.knee=R('lowerleg01.L').z;s.ax=R('spine04');s.H=max(v.co.z for v in body.data.vertices);s.R=R;s.mz=R('oris05').z+(MO:=.0)
        if 'ACT' in os.environ:
            act(r);bpy.ops.object.mode_set(mode='POSE');bpy.ops.pose.select_all(action='SELECT');bpy.ops.pose.armature_apply(selected=False);bpy.ops.object.mode_set(mode='OBJECT');s.rig=r;s.r=None
        for x in[s.r,s.b,s.eye,s.brow,s.lash,s.hair]+s.clo:
            if x:bpy.data.objects.remove(x)
        return s
    def ring(s,z,n,off=.01,T=None):
        c=(0,s.ax.y);T=T or s.TL;a=np.array([hull(T,2*math.pi*j/n-math.pi/2,z,c) or np.nan for j in range(n)]);ok=~np.isnan(a);a=np.interp(np.arange(n),np.arange(n)[ok],a[ok],period=n);return a+off
    def tube(s,name,z0,z1,m,rows=46,n=220,flare=.02,pleat=.014,folds=(9,22),front=0,off=.008,seed=1,sim=True,frames=30,hem=None):
        """wrapped cloth (veshti / lungi / saree skirt) shaped on the body, then settled with cloth physics"""
        th=np.arange(n)*2*math.pi/n-math.pi/2;P=np.zeros((rows,n,3));prev=None
        for i in range(rows):
            u=i/(rows-1);z=z0+(z1-z0)*u;r=s.ring(z,n,off)
            ker=np.ones(15)/15;r=np.maximum(r,np.convolve(np.tile(r,3),ker,'same')[n:2*n])
            if prev is not None:r=np.maximum(r,prev-.0025)
            prev=r
            if i==0:print('ring',r.min(),r.max())
            f=1.8*u**.7;w=wave(th,seed,folds);rr=r+flare*u+pleat*(w+.9)*min(1,f)
            if front:
                d=(th+math.pi/2+math.pi)%(2*math.pi)-math.pi;g=np.exp(-(d/.34)**2);rr+=g*(.012+.016*np.abs(((d*7.2)%1)-.5)*2)*min(1,.35+u*1.2)
            zz=z+(hem(th)*u if hem else 0);P[i]=np.stack([rr*np.cos(th),s.ax.y+rr*np.sin(th),np.broadcast_to(zz,rr.shape)],1)
        o=grid(name,P,True,m)
        if sim:
            pin=np.zeros((rows,n));pin[:3]=1;pin[3:7]=.35;o=cloth(o,pin.reshape(-1),s.body,frames)
        solid(o,.0025,1);o['kind']='tube';s.o.append(o);return o
    def roll(s,z,m,h=.028,t=.012,n=120,seed=2,tilt=0,T=None):
        """rolled cloth edge at the waist"""
        r=s.ring(z,n,.004,T);th=np.arange(n)*2*math.pi/n-math.pi/2;R=[]
        for a in range(12):
            q=a/12*2*math.pi;w=1+.18*np.sin(th*9+seed+a*.7)+.1*np.sin(th*23+a);rr=r+t*.6+t*np.cos(q)*w;R.append(np.stack([rr*np.cos(th),s.ax.y+rr*np.sin(th),z+h*.5*np.sin(q)*w+tilt*np.cos(th)],1))
        R.append(R[0]);o=grid('roll',np.array(R),True,m);solid(o,.001,1);o['kind']='roll';s.o.append(o);return o
    def shell(s,name,m,off,flt,cuts=(),snap=None):
        """tight cloth made from the body surface itself (blouse)"""
        me=s.body.data.copy();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);bm=bmesh.new();bm.from_mesh(me);la=bm.verts.layers.float['wa']
        for co,no in cuts:bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no)
        bm.normal_update();bmesh.ops.delete(bm,geom=[f for f in bm.faces if not flt(f.calc_center_median(),sum(v[la] for v in f.verts)/len(f.verts))],context='FACES')
        if snap:
            for v in bm.verts:
                if v.is_boundary:snap(v,s)
        bm.normal_update()
        for v in bm.verts:v.co+=v.normal*off
        bm.to_mesh(me);bm.free();me.materials.clear();me.materials.append(m)
        for p in me.polygons:p.use_smooth=True
        solid(o,.002,1);s.o.append(o);return o
    def moustache(s,kind='thick',grey=0,n=800):
        """hair by hair, planted on the upper lip"""
        b=s.body.data;R=s.R;c=s.mz;roots=[];q=random.Random(5)
        for i in range(n):
            u=q.uniform(-1,1);wid=.031 if kind=='thick' else .026;x=u*wid;zt=c-abs(u)**1.6*.010;v=q.random();z=zt+v*(.0085*(1-abs(u)**2.2*.75)+.001)
            h=s.T.ray_cast(V((x,-.6,z)),V((0,1,0)),.8)
            if not h[0]:continue
            p,no=h[0],h[1];sd=1 if x>0 else -1;d=(V((sd*(.35+abs(u)*.75),0,-(.95-abs(u)*.5)))+V((q.uniform(-.2,.2),0,q.uniform(-.15,.15)))).normalized();ln=q.uniform(.007,.0125)
            pts=[p+no*(.0004+.0022*math.sin(min(1,k/3)*1.9))+d*ln*k/4 for k in range(5)];roots.append((pts,.0003,d.cross(no).normalized()))
        m=mat(s.n+('mougrey' if grey else 'mou'),col=[c*(1 if grey else .35) for c in s.hc],rough=.9,spec=.05);o=strands('mou',roots,m);o['kind']='head';s.o.append(o);return o
def brown():
    """dark brown Tamil eyes: the iris is darkened, the white stays white"""
    from PIL import Image
    f=P0+'eye_brown.png'
    if not os.path.exists(f):
        a=np.asarray(Image.open(D+'sys/eyes/materials/brown_eye.png').convert('RGBA')).astype(np.float32);c=a[...,:3]/255;l=c.max(2,keepdims=True);sat=(l-c.min(2,keepdims=True))/np.maximum(l,.01);k=np.clip((sat-.18)/.22,0,1)*np.clip((.85-l)/.15,0,1);lum=c@np.array([.3,.6,.1]);d=lum[...,None]*np.array([.62,.36,.20]);a[...,:3]=np.clip(c*.93*(1-k)+d*k,0,1)*255;Image.fromarray(a.astype('u1')).resize((512,512)).save(f)
    return f
def hairmul(h,c):
    from PIL import Image
    f=(glob.glob(os.path.dirname(fd(h))+'/*diffuse*.png') or glob.glob(os.path.dirname(fd(h))+'/*.png'))[0];a=np.asarray(Image.open(f).convert('RGBA')).reshape(-1,4).astype(float);a=a[a[:,3]>128][:,:3].mean(0)/255;lin=[float((a**2.2)@[.3,.6,.1])]*3;return[min(2.6 if c[0]>.3 else 1.,x/max(.03,y)*(1.3 if c[0]>.3 else .8)) for x,y in zip(c,lin)]
def stage(cam=(0,-4.2,1.05),look=(0,0,.88),lens=62,res=(540,960),sp=24):
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=sp;sc.cycles.use_denoising=True;sc.cycles.max_bounces=5;sc.render.resolution_x,sc.render.resolution_y=res;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.35
    if not sc.world:sc.world=bpy.data.worlds.new('w')
    w=sc.world;w.use_nodes=True;n=w.node_tree;n.nodes.clear();e=n.nodes.new('ShaderNodeTexEnvironment');e.image=bpy.data.images.load(next((f for f in(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../sky/day.hdr'),os.path.expanduser('~/skill-full/assets/sky/day.hdr')) if os.path.exists(f)),'day.hdr'),check_existing=True);bg=n.nodes.new('ShaderNodeBackground');bg.inputs[1].default_value=.8;o=n.nodes.new('ShaderNodeOutputWorld');mp=n.nodes.new('ShaderNodeMapping');tc=n.nodes.new('ShaderNodeTexCoord');mp.inputs['Rotation'].default_value=(0,0,2.2);n.links.new(tc.outputs['Generated'],mp.inputs[0]);n.links.new(mp.outputs[0],e.inputs[0]);n.links.new(e.outputs[0],bg.inputs[0]);n.links.new(bg.outputs[0],o.inputs[0])
    l=bpy.data.lights.new('s','SUN');l.energy=3.6;l.angle=.03;l.color=(1,.93,.82);k=bpy.data.objects.new('s',l);k.rotation_euler=(math.radians(48),0,math.radians(-38));sc.collection.objects.link(k)
    bpy.ops.mesh.primitive_plane_add(size=60);bpy.context.object.data.materials.append(mat('gnd',col=(.42,.31,.19),rough=.95))
    c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'));sc.collection.objects.link(c);sc.camera=c;c.data.lens=lens;c.data.sensor_fit='VERTICAL';c.location=cam;c.rotation_euler=(V(look)-V(cam)).to_track_quat('-Z','Y').to_euler();return c
def shot(c,f,cam,look,lens,res):
    sc=bpy.context.scene;c.location=cam;c.rotation_euler=(V(look)-V(cam)).to_track_quat('-Z','Y').to_euler();c.data.lens=lens;sc.render.resolution_x,sc.render.resolution_y=res;sc.render.filepath=f;sc.render.image_settings.file_format='JPEG';bpy.ops.render.render(write_still=True)

def turban(s,m,m2=None,seed=1,h=.075,lift=.0):
    """long cloth wound round the head, band over band"""
    hz=s.R('head').z;top=s.H if not s.o else max(v.co.z for v in s.body.data.vertices);c=s.R('head');cy=c.y-.0;n=140;q=random.Random(seed);base=top-.05+lift
    def rr(z,th):
        z=min(z,top-.012);d=V((math.cos(th),math.sin(th),0));o=V((0,cy,z));x=s.T.ray_cast(o+d*.4,-d,.5);return (o-x[0]).length if x[0] else .04
    for b in range(6):
        tilt=q.uniform(-.016,.016)+(.012 if b%2 else -.012);ph=q.uniform(0,6.28);z0=base+.0105*b;w=.019-.001*b;R=[];lift2=.004+.0035*b
        A=[]
        for j in range(n):
            th=2*math.pi*j/n;z=z0+tilt*math.cos(th-ph)-.016*math.sin(th);A.append((th,z,rr(z,th)))
        rad=np.array([a[2] for a in A]);k=np.ones(21)/21;rad=np.maximum(rad,np.convolve(np.tile(rad,3),k,'same')[n:2*n])
        for a in range(15):
            u=a/14*2*math.pi;row=[]
            for j,(th,z,_) in enumerate(A):
                f=1+.13*math.sin(u*5+th*2+b)+.07*math.sin(th*17+b*3+u*2);r=rad[j]+lift2+.010*(1+math.cos(u))*f;row.append((r*math.cos(th),cy+r*math.sin(th),z+w*math.sin(u)*f))
            R.append(row)
        o=grid('turb',np.array(R),True,m2 if(m2 and b in(2,5)) else m);solid(o,.0008,1);o['kind']='head';s.o.append(o)
    R=[]
    for i in range(16):
        a=i/15*math.pi/2;row=[]
        for j in range(n):
            th=2*math.pi*j/n;r=(rr(base+.028,th)+.016)*math.cos(a);row.append((r*math.cos(th),cy+r*math.sin(th),base+.05+.044*math.sin(a)+.0035*math.sin(th*9+a*7)*math.cos(a)))
        R.append(row)
    o=grid('turbtop',np.array(R),True,m);solid(o,.0008,1);o['kind']='head';s.o.append(o)
