exec(open('base.py').read())
W3=['dwoodA','dwoodB','dwoodC'];T=.024
def rows(h,p=.125):
    n=max(2,round(h/p));return [(i*h/n,h/n) for i in range(n)]
def plank(g,m,x0,x1,z,h,y,th=T):
    j=random.uniform(-.0015,.0015);g.box(m,(x1-x0-.004+random.uniform(-.002,.002),th,h-.005),((x0+x1)/2,y+j,z+h/2),(0,0,0),.004)
def nail(g,x,z,y,s): g.cyl('dnail',(x,y,z),(x,y+s*.004,z),.006,8)
def build(p,W,D,H,rise,doors,dw=.38,dh=.50,part=None,vent=False):
    F=.045;hw=W/2;hd=D/2;wm=lambda:random.choice(W3)
    g=G(p+'floor');n=round(D/.12)
    for y in(-hd+.12,0,hd-.12): pass
    for x in(-hw+.12,0,hw-.12): g.box('dwoodC',(.06,D-.02,.05),(x,0,-.025+0),None,.004)
    for i in range(n): g.box(wm(),(W-.004,D/n-.004,.022),(0,-hd+(i+.5)*D/n,.011),None,.003)
    g.done(dist=.6,rays=16)
    z0=.022
    def corner(g,x,y): g.box('dtrim',(.05,.05,H+z0),(x,y,(H+z0)/2),None,.005)
    # back
    g=G(p+'back')
    for z,h in rows(H):
        plank(g,wm(),-hw,hw,z0+z,h,hd-T/2)
        for x in(-hw+.05,0,hw-.05): nail(g,x,z0+z+h/2,hd,1)
    corner(g,-hw-.012,hd+.0);corner(g,hw+.012,hd+.0);g.done(dist=.6,rays=16)
    # gable ends
    for s,nm,vent in((-1,'left',0),(1,'right',0))+(((-1,'leftV',1),(1,'rightV',1)) if vent else ()):
        g=G(p+nm);Rm=M.Translation((s*(hw-T/2),0,0))@M.Rotation(pi/2,4,'Z')
        for z,h in rows(H): 
            q=bmesh.new();bmesh.ops.create_cube(q,size=1);bmesh.ops.scale(q,vec=(D-2*T-.004,T,h-.005),verts=q.verts);bmesh.ops.bevel(q,geom=q.edges[:],offset=.004,segments=1,affect='EDGES');g.add(wm(),q,Rm@M.Translation((0,random.uniform(-.0015,.0015),z0+z+h/2)))
        nr=max(2,round(rise/.12))
        for i in range(nr):
            a,b=i*rise/nr,(i+1)*rise/nr-.004;wa,wb=hd*(1-a/rise),max(.004,hd*(1-b/rise));ho=vent and i==nr-2
            if ho:
                r=.032
                for u,v in((-wa+.004,-.085),(-.021,.021),(.085,wa-.004)):
                    g.poly(wm(),[(u if u>-wa+.01 else -wa+.002,z0+H+a),(v if v<wa-.01 else wa-.002,z0+H+a),(v if v<wa-.01 else wb-.002,z0+H+b),(u if u>-wa+.01 else -wb+.002,z0+H+b)],T,Rm,.003)
            else: g.poly(wm(),[(-wa+.002,z0+H+a),(wa-.002,z0+H+a),(wb,z0+H+b),(-wb,z0+H+b)],T,Rm,.003)
        g.done(dist=.6,rays=16)
    # fronts
    for tag,dx in doors:
        g=G(p+'front'+tag);a,b=dx-dw/2,dx+dw/2;y=-hd+T/2
        for z,h in rows(H):
            if z<dh-.01:
                for u,v in((-hw,a),(b,hw)):
                    if v-u>.02: plank(g,wm(),u,v,z0+z,h if z+h<=dh+.02 else h,y)
            else: plank(g,wm(),-hw,hw,z0+z,h,y)
            for x in(-hw+.05,hw-.05): nail(g,x,z0+z+h/2,-hd,-1)
        k=[z for z,h in rows(H) if z>=dh-.01][0]
        for x in(a-.022,b+.022): g.box('dtrim',(.05,.02,k+.0),(x,-hd-.008,z0+k/2),None,.005)
        g.box('dtrim',(dw+.12,.022,.055),(dx,-hd-.009,z0+k+.02),None,.005);corner(g,-hw-.012,-hd);corner(g,hw+.012,-hd);g.done(dist=.6,rays=16)
        g=G(p+'sill'+tag);g.box('dlime',(dw+.02,.03,.11),(dx,-hd+.014,z0+.055),None,.006);g.done(ao=False) if False else g.done(dist=.6,rays=12)
    # roof slopes
    ov,ox=.10,.10;L=math.hypot(hd,rise);sl=math.atan2(rise,hd)
    for s,nm in((-1,'roofF'),(1,'roofB')):
        g=G(p+nm);tot=L+ov;n=round(tot/.13)
        for i in range(n):
            d=(i+.5)*tot/n;cy=s*(d*math.cos(sl));cz=z0+H+rise-d*math.sin(sl)+.016;g.box(random.choice(('droofA','droofB')),(W+2*ox+random.uniform(-.006,.006),tot/n+.022,.02),(0,cy,cz),(-s*sl*1.0-s*.05,0,0),.004)
            for x in(-hw,0,hw): g.cyl('dnail',(x,cy,cz+.008),(x,cy+s*math.sin(sl)*.006,cz+.015),.007,8)
        for x in(-hw-ox+.0,hw+ox-.0): g.beam('dtrim',(x,0,z0+H+rise+.004),(x,s*tot*math.cos(sl),z0+H+rise-tot*math.sin(sl)+.004),.022,.075,.004)
        if s<0: g.box('dtrim',(W+2*ox+.02,.09,.022),(0,-.03,z0+H+rise+.03),(sl,0,0),.005)
        else: g.box('dtrim',(W+2*ox+.02,.09,.022),(0,.03,z0+H+rise+.031),(-sl,0,0),.005)
        g.done(dist=.6,rays=16)
    if part is not None:
        g=G(p+'part');dp=D*.56
        for z,h in rows(H):
            q=bmesh.new();bmesh.ops.create_cube(q,size=1);bmesh.ops.scale(q,vec=(dp-T,T,h-.005),verts=q.verts);bmesh.ops.bevel(q,geom=q.edges[:],offset=.004,segments=1,affect='EDGES');g.add('dlime',q,M.Translation((part,-hd+T+dp/2-T/2,z0+z+h/2))@M.Rotation(pi/2,4,'Z'))
        g.box('dtrim',(.05,.035,H),(part,-hd+dp+.0,z0+H/2),None,.005);g.done(dist=.6,rays=16)
build('s_',1.50,.96,.72,.36,(('M',0),('S',.50)),part=.255,vent=True)
build('b_',2.75,1.75,1.25,.6,(('M',0),))
# bricks and bowl
g=G('brick');g.box('dbrick',(.23,.11,.075),(0,0,.0375),None,.006);g.box('dmortar',(.12,.05,.004),(0,0,.0745),None,.001);g.done(dist=.4,rays=12)
g=G('bowl');g.lathe('dsteel',[(.0,.012),(.10,.012),(.125,.075),(.131,.077),(.133,.072),(.118,.0),(.0,.0)],40);g.done(ao=False) if False else g.done(dist=.3,rays=12)
bpy.ops.export_scene.gltf(filepath='house0.glb',export_animations=False)
