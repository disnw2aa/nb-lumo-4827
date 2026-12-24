"""gives a character bones and one looping action, baked to a light .glb:  ACT=crank python3 murugan.py  -> out/murugan_crank.glb
frame of the character: x = its left, -y = forward, z = up (metres). In three.js: x, y up, +z forward."""
from lib import *
import export
def fwd(x,y,z):return V((x,-z,y))      # three.js style (left, up, forward) -> Blender
class Act:
    def __init__(s,ch,N,fps=24):
        s.r=ch.rig;s.N=N;s.ch=ch;sc=bpy.context.scene;sc.frame_start=0;sc.frame_end=N;sc.render.fps=fps;r=s.r;s.rest={b.name:(r.matrix_world@b.matrix_local).copy() for b in r.data.bones};s.E={}
        for q in'LR':
            for nm,bone,ch_ in(('hand','lowerarm02.',4),('foot','lowerleg02.',4)):
                t=s.emp(nm+q);p=s.emp(nm+'p'+q);b=r.pose.bones[bone+q];c=b.constraints.new('IK');c.target=t;c.pole_target=p;c.chain_count=ch_;c.iterations=300;c.use_stretch=False
                for k in(bone+q,bone.replace('lowerarm02','upperarm02').replace('lowerleg02','upperleg02')+q):
                    pb=r.pose.bones[k];pb.lock_ik_x=pb.lock_ik_y=pb.lock_ik_z=True
                s.pole(c,b,p,bone,q)
            for nm,bone in(('wr','wrist.'),('an','foot.')):
                t=s.emp(nm+q);t.rotation_mode='QUATERNION';c=r.pose.bones[bone+q].constraints.new('COPY_ROTATION');c.target=t
        for b in r.pose.bones:b.rotation_mode='QUATERNION'
        s.sh={q:s.rest['upperarm01.'+q].translation.copy() for q in'LR'};s.hp={q:s.rest['upperleg01.'+q].translation.copy() for q in'LR'};s.an={q:s.rest['foot.'+q].translation.copy() for q in'LR'}
    def emp(s,n):
        o=bpy.data.objects.new(n,None);bpy.context.scene.collection.objects.link(o);s.E[n]=o;return o
    def pole(s,c,b,p,bone,q):
        """pole angle so that the joint bends towards the pole in the rest pose"""
        base=s.r.pose.bones[('upperarm01.' if 'arm' in bone else 'upperleg01.')+q];end=s.rest[bone+q[0]] if 0 else None
        s.E['c_'+bone+q]=(c,base.name)
    def handframe(s,q):
        w=s.rest['wrist.'+q].translation;a=(s.rest['finger3-1.'+q].translation-w).normalized();k=(s.rest['finger2-1.'+q].translation-s.rest['finger5-1.'+q].translation);k=(k-a*k.dot(a)).normalized();return M((a,k,a.cross(k))).transposed()
    def spine(s,f,deg,side=0,turn=0,bones=('spine05','spine04','spine03','spine02','spine01'),ax=None):
        for n in bones:
            B=s.rest[n].to_3x3();b=s.r.pose.bones[n];R=(M.Rotation(math.radians(deg/len(bones)),3,'X')@M.Rotation(math.radians(side/len(bones)),3,'Y')@M.Rotation(math.radians(turn/len(bones)),3,'Z'));b.rotation_quaternion=(B.inverted()@R@B).to_quaternion();b.keyframe_insert('rotation_quaternion',frame=f)
    def head(s,f,deg,turn=0):s.spine(f,deg,0,turn,('neck01','neck02','head'))
    def root(s,f,off):
        b=s.r.pose.bones['root'];B=s.rest['root'].to_3x3();b.location=B.inverted()@off;b.keyframe_insert('location',frame=f)
    def hand(s,f,q,pos,a,k,off=(.085,.03)):
        """pos: centre of the palm's grip; a: way the hand points; k: from little finger to first finger"""
        a=a.normalized();k=(k-a*k.dot(a)).normalized();F=M((a,k,a.cross(k))).transposed();R=F@s.handframe(q).inverted();sg=1 if q=='L' else -1;n=a.cross(k)*s.palm[q]
        w=pos-a*off[0]-n*off[1];t=s.E['hand'+q];t.location=w;t.keyframe_insert('location',frame=f);t=s.E['wr'+q];t.rotation_quaternion=(R@s.rest['wrist.'+q].to_3x3()).to_quaternion();t.keyframe_insert('rotation_quaternion',frame=f)
        p=s.E['handp'+q];p.location=s.sh[q]+V((sg*.55,.25,-.75));p.keyframe_insert('location',frame=f)
    def foot(s,f,q,x,z,lift=0,yaw=0,roll=0):
        t=s.E['foot'+q];t.location=V((x,-z,s.an[q].z+lift));t.keyframe_insert('location',frame=f);t=s.E['an'+q];t.rotation_quaternion=(M.Rotation(math.radians(yaw),3,'Z')@M.Rotation(math.radians(roll),3,'X')@s.rest['foot.'+q].to_3x3()).to_quaternion();t.keyframe_insert('rotation_quaternion',frame=f)
        p=s.E['footp'+q];p.location=V((x*1.15,-z-1.2,.6));p.keyframe_insert('location',frame=f)
    def grip(s,q,a=(52,58,38),thumb=(0,22,24)):
        for i in(2,3,4,5):
            for j,d in enumerate(a):
                b=s.r.pose.bones[f'finger{i}-{j+1}.{q}'];b.rotation_quaternion=M.Rotation(math.radians(d),3,'X').to_quaternion()
                for f in(0,s.N):b.keyframe_insert('rotation_quaternion',frame=f)
        for j,d in enumerate(thumb):
            b=s.r.pose.bones[f'finger1-{j+1}.{q}'];b.rotation_quaternion=M.Rotation(math.radians(d),3,'X').to_quaternion()
            for f in(0,s.N):b.keyframe_insert('rotation_quaternion',frame=f)
    palm={'L':1,'R':-1}
    def fixpoles(s):
        """choose each pole angle by trying: the elbow / knee must come closest to its pole"""
        sc=bpy.context.scene;sc.frame_set(0)
        for key,(c,base) in[(k,v) for k,v in s.E.items() if k.startswith('c_')]:
            mid=base.replace('upperarm01','lowerarm01').replace('upperleg01','lowerleg01');best=(9,0)
            for d in range(-180,180,15):
                c.pole_angle=math.radians(d);bpy.context.view_layer.update();h=s.r.matrix_world@s.r.pose.bones[mid].head;e=(h-c.pole_target.location).length
                if e<best[0]:best=(e,d)
            c.pole_angle=math.radians(best[1])
        bpy.context.view_layer.update()
def weights(o,ch,B,names):
    """old clothes keep their own weights; new ones take them from the body, skirts from both thighs"""
    n=o.name.split('__')[-1].lower();me=o.data;H=['head'];has=len(o.vertex_groups)>5
    def setw(f):
        o.vertex_groups.clear();G={}
        for v in me.vertices:
            for b,w in f(v.co).items():
                if w>.004:G.setdefault(b,o.vertex_groups.new(name=b) if b not in G else None) if b not in G else 0;G[b].add([v.index],float(w),'REPLACE')
    kind=o['kind'] if 'kind' in o else ''
    if kind=='tube':
        wz,kz=ch.waist,ch.knee
        def f(p):
            d=clampf((wz-.06-p.z)/(wz-.06-(kz+.18)));l=clampf(.5+p.x/.16);l=l*l*(3-2*l);lo=clampf((kz+.12-p.z)/.24)*.75;o_={'spine05':1-d}
            for q,w in(('L',l),('R',1-l)):o_['upperleg01.'+q]=d*w*(1-lo)*.5;o_['upperleg02.'+q]=d*w*(1-lo)*.5;o_['lowerleg01.'+q]=d*w*lo
            return o_
        setw(f)
    elif kind=='roll':setw(lambda p:{'spine05':1})
    elif kind=='head':setw(lambda p:{'head':1})
    elif kind=='towel':      # cloth over a shoulder: moves with the chest only, never with the arm
        zs=[ch.rig.matrix_world@ch.rig.data.bones[b].head_local for b in('spine03','spine02','spine01')];Z=[q.z for q in zs]
        def f(p):
            if p.z>=Z[2]:return{'spine01':1}
            if p.z<=Z[0]:return{'spine03':1}
            a=0 if p.z<Z[1] else 1;t=(p.z-Z[a])/(Z[a+1]-Z[a]);n_=('spine03','spine02','spine01');return{n_[a]:1-t,n_[a+1]:t}
        setw(f)
    elif kind=='pallu':      # saree end: moves with the chest and waist only, never with the arm
        bn=('spine05','spine04','spine03','spine02','spine01');Z=[(ch.rig.matrix_world@ch.rig.data.bones[b].head_local).z for b in bn]
        def f(p):
            if p.z<=Z[0]:return{bn[0]:1}
            for a in range(4):
                if p.z<Z[a+1]:t=(p.z-Z[a])/(Z[a+1]-Z[a]);return{bn[a]:1-t,bn[a+1]:t}
            return{bn[4]:1}
        setw(f)
    elif kind=='pleats':     # front end of a veshti tied between the legs
        wz=ch.waist
        def f(p):
            d=clampf((wz-.03-p.z)/.33);l=clampf(.5+p.x/.16);return{'spine05':1-.62*d,'upperleg01.L':.62*d*l,'upperleg01.R':.62*d*(1-l)}
        setw(f)
    elif kind=='body' or not has:
        gn=[g.name for g in ch.body.vertex_groups]
        def f(p):
            i=B.find_nearest(p)[2];o_={}
            for vi in ch.body.data.polygons[i].vertices:
                for g in ch.body.data.vertices[vi].groups:
                    if gn[g.group] in names:o_[gn[g.group]]=o_.get(gn[g.group],0)+g.weight
            t=sum(o_.values()) or 1;return{k:v/t for k,v in o_.items()}
        setw(f)
clampf=lambda v:max(0.,min(1.,v))
def run(ch,which):
    names={b.name for b in ch.rig.data.bones};B=tree(ch.body);keep=[];M2={}
    for o in ch.o:
        m=o.data.materials[0];kind=o.get('kind','')
        for md in list(o.modifiers):
            if md.type in('CLOTH','COLLISION'):o.modifiers.remove(md);continue
            if md.type=='SUBSURF':md.levels=0
        n=bake(o);n.data.transform(n.matrix_world);n.matrix_world=M.Identity(4)
        if m.name not in M2:M2[m.name]=export.tint(m)
        q,sc=M2[m.name];me=n.data
        if me.uv_layers:
            if sc:
                for u in me.uv_layers.active.data:u.uv=(u.uv[0]*sc[0],u.uv[1]*sc[1])
            for l in list(me.uv_layers):
                if l!=me.uv_layers.active:me.uv_layers.remove(l)
        for a in list(me.color_attributes):me.color_attributes.remove(a)
        me.materials.clear();me.materials.append(q);lim=9500
        if len(me.polygons)>lim and 'mou' not in m.name:
            d=n.modifiers.new('d','DECIMATE');d.ratio=lim/len(me.polygons);k=bake(n);bpy.data.objects.remove(n);n=k
        n.name=ch.n+'__'+m.name;n['kind']=kind;weights(n,ch,B,names);a=n.modifiers.new('arm','ARMATURE');a.object=ch.rig;n.parent=ch.rig;n.matrix_parent_inverse=ch.rig.matrix_world.inverted();keep.append(n)
    import acts,importlib
    for wh in which.split(','):
      for b in ch.rig.pose.bones:b.matrix_basis=M.Identity(4)
      A=getattr(acts,wh)(ch);A.fixpoles()
      act(ch.rig);bpy.ops.object.mode_set(mode='POSE');bpy.ops.pose.select_all(action='SELECT');bpy.ops.nla.bake(frame_start=0,frame_end=A.N,only_selected=False,visual_keying=True,clear_constraints=True,use_current_action=True,bake_types={'POSE'});bpy.ops.object.mode_set(mode='OBJECT')
      k=ch.rig.animation_data.action;k.name=wh;k.use_fake_user=True;ch.rig.animation_data.action=None
      for o in A.E.values():
          if isinstance(o,bpy.types.Object):
              q=o.animation_data.action if o.animation_data else None;bpy.data.objects.remove(o)
              if q:bpy.data.actions.remove(q)
    act(ch.rig);[o.select_set(True) for o in keep];f=f'out/{ch.n}_act.glb'
    bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',use_selection=True,export_apply=False,export_image_format='WEBP',export_image_quality=82,export_animations=True,export_force_sampling=True,export_optimize_animation_size=True,export_yup=True,export_skins=True,export_def_bones=False,export_animation_mode='ACTIONS');print('OUT',f,os.path.getsize(f)/1e6)
