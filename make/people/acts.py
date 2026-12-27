from anim import *
S=math.sin
def free(s,i,q,sway=0,out=0):
    sg=1 if q=='L' else -1;s.hand(i,q,fwd(sg*(.29+out),.80,.05+sway),fwd(-sg*.05,-1,.22),fwd(-sg*.15,.1,1),off=(.085,0))
def stand(s,i,w=.0):
    s.root(i,fwd(w,-.012,0))
    for q,sg in(('L',1),('R',-1)):s.foot(i,q,sg*.12,.03 if q=='L' else -.03,yaw=sg*9)
def crank(ch):
    """turning a lever: handle circle centre .46 m ahead, 1.05 m up, radius .38; handle runs left-right. angle 0 = far side, then up"""
    s=Act(ch,24)
    for i in range(25):
        p=2*math.pi*i/24;z=.46+.38*math.cos(p);y=1.05+.38*math.sin(p)
        s.root(i,fwd(.0,-.06+(y-1.05)*.18,.02+(z-.46)*.36));s.spine(i,17-(y-1.05)*44+(z-.46)*46);s.head(i,-6+(y-1.05)*16-(z-.46)*16)
        for q,sg in(('L',1),('R',-1)):
            s.hand(i,q,fwd(sg*.125,y,z),fwd(0,-.35-(1.2-y)*.4,.95),fwd(-sg,0,0));s.foot(i,q,sg*.13,.24 if q=='L' else -.30,yaw=sg*8)
    for q in'LR':s.grip(q)
    return s
def pull(ch):
    """pulling a rope down hand over hand; the rope runs through (0,1.25,.5) towards (0,.87,.49)"""
    s=Act(ch,32);d=V((0,.872,.49));g=lambda k:(0,1.20+d.y*k,.48+d.z*k)
    for i in range(33):
        u=i/32;s.root(i,fwd(.0,-.03+.012*S(4*math.pi*u),-.03));s.spine(i,3+4*S(4*math.pi*u),0,6*S(2*math.pi*u));s.head(i,-10,-4*S(2*math.pi*u))
        for q,sg in(('L',1),('R',-1)):
            v=(u+(0 if sg>0 else .5))%1
            if v<.6:k=.24-.42*(v/.6);k=.24-.42*(3*(v/.6)**2-2*(v/.6)**3);lift=0
            else:w=(v-.6)/.4;k=-.18+.42*(3*w*w-2*w**3);lift=.09*S(math.pi*w)
            x,y,z=g(k);s.hand(i,q,fwd(sg*(.012+lift),y,z),fwd(-sg*.8,.12,.55),fwd(0,d.y,d.z),off=(.075,.028));s.foot(i,q,sg*.11,.12 if q=='L' else -.14,yaw=sg*12)
    for q in'LR':s.grip(q,(60,66,44))
    return s
def button(ch):
    """right first finger presses a button at (-.03,.99,.667): above it at 0, down from .5 on"""
    s=Act(ch,24)
    for i in range(25):
        u=i/24;k=max(0,min(1,(u-.12)/.36));k=k*k*(3-2*k);h=.075*(1-k)
        stand(s,i);s.root(i,fwd(0,-.03,.03));s.spine(i,13+2*k,0,6);s.head(i,16);free(s,i,'L')
        s.hand(i,'R',fwd(-.03,.992+h,.667-h*.4),fwd(.10,-.52,.86),fwd(1,.05,.05),off=(.172,-.004))
    s.grip('R',(66,72,50));s.grip('L',(18,26,14),(0,8,8))
    for j,d in enumerate((8,10,6)):
        b=s.r.pose.bones[f'finger2-{j+1}.R'];b.rotation_quaternion=M.Rotation(math.radians(d),3,'X').to_quaternion()
        for f in(0,24):b.keyframe_insert('rotation_quaternion',frame=f)
    return s
def touch(ch):
    """standing with the right hand resting on a machine ahead, looking at it"""
    s=Act(ch,24)
    for i in range(25):
        u=2*math.pi*i/24;stand(s,i,.01*S(u));s.spine(i,9+1.2*S(u),0,8);s.head(i,10+2*S(u),6*S(u));free(s,i,'L',.01*S(u));s.hand(i,'R',fwd(-.10,1.02+.004*S(u),.52),fwd(.12,-.18,.95),fwd(1,.05,.1),off=(.085,.012))
    s.grip('R',(8,10,6),(0,6,6));s.grip('L',(20,28,16),(0,8,8));return s
def idle(ch):
    s=Act(ch,24)
    for i in range(25):
        u=2*math.pi*i/24;stand(s,i,.012*S(u));s.spine(i,2+1.1*S(u),.8*S(u),3*S(u));s.head(i,2,10*S(u));[free(s,i,q,.012*S(u+(q=='L'))) for q in'LR']
    for q in'LR':s.grip(q,(20,28,16),(0,8,8))
    return s
def guide(ch):
    """guiding a hanging load down with both hands"""
    s=Act(ch,24)
    for i in range(25):
        u=2*math.pi*i/24;stand(s,i);s.spine(i,4+3*S(u));s.head(i,-8+4*S(u))
        for q,sg in(('L',1),('R',-1)):s.hand(i,q,fwd(sg*.24,1.32+.09*S(u+sg*.3),.42),fwd(-sg*.1,.45,.85),fwd(-sg,0,0),off=(.08,.0))
    for q in'LR':s.grip(q,(10,14,8),(0,6,6))
    return s
def wave(ch):
    s=Act(ch,24)
    for i in range(25):
        u=2*math.pi*i/24;stand(s,i,.01*S(u));s.spine(i,-2,-3+1.5*S(u));s.head(i,-6,-8);free(s,i,'L',.01*S(u));k=.13*S(2*u);s.hand(i,'R',fwd(-.40-k,1.80,.10),fwd(-k*2.2,1,.05),fwd(1,k*2.2,0),off=(.05,0))
    s.grip('R',(5,6,4),(0,4,4));s.grip('L',(20,28,16),(0,8,8));return s

# ───── natural, longer actions (sizes follow the person's height; several slow rhythms on top of each other, never one plain sine)
def KK(s):return s.ch.H/1.70
def sst(a,b,x):x=max(0.,min(1.,(x-a)/(b-a)));return x*x*(3-2*x)
def arm(s,i,q,ang,L=.965,out=.05,off=(0,0,0),curl=.16):
    """relaxed arm: swings from the shoulder by ang degrees (+ = forward)"""
    sg=1 if q=='L' else -1;k=KK(s);sh=s.sh[q];A=(s.rest['wrist.'+q].translation-sh).length*L;a=math.radians(ang)
    p=fwd(sh.x+sg*out*k+off[0],sh.z-A*math.cos(a)+off[1],-sh.y+A*S(a)+off[2]);s.hand(i,q,p,fwd(-sg*.10,-math.cos(a+curl),S(a+curl)),fwd(-sg*.12,S(a)*.6+.05,1),off=(0,0))
    e=s.E['handp'+q];e.location=sh+fwd(sg*(.10+out*1.2)*k,-.45*k,-1.0*k);e.keyframe_insert('location',frame=i)
def walk(ch):
    s=Act(ch,26);k=KK(s);St=1.25*k;w=.62
    for i in range(27):
        u=i/26;c=math.cos(2*math.pi*u);rx=.020*k*math.cos(2*math.pi*(u-.31));ry=(-.042+.016*math.cos(4*math.pi*(u-.31)))*k;s.root(i,fwd(rx,ry,.012*k*S(4*math.pi*u)))
        s.spine(i,4.5+1.2*math.cos(4*math.pi*(u-.1)),-2.2*math.cos(2*math.pi*(u-.31)),-7*c);s.head(i,-3+1.0*math.cos(4*math.pi*u),5*c)
        for q,sg in(('L',1),('R',-1)):
            p=(u+(0 if sg>0 else .5))%1
            if p<w:
                z=St*w*(.5-p/w);ro=-17*(1-sst(0,.10,p))+40*sst(.38,w,p)**1.3;li=0
            else:
                v=(p-w)/(1-w);e=v*v*(3-2*v);z=St*w*(-.5+e);ro=40*(1-sst(0,.55,v))-17*sst(.55,1,v);li=.055*k*S(math.pi*v)**1.2
            r=math.radians(ro);h=(.135 if r>0 else .055)*k*abs(S(r));z+=(.135*k*(1-math.cos(r)) if r>0 else 0)
            s.foot(i,q,sg*.085*k,z,lift=li+h,yaw=sg*6,roll=ro);t=-sg*c
            arm(s,i,q,3+21*t+(5 if t>0 else 0),L=.992-.035*max(0,t),out=.035,off=(rx,ry,0),curl=.16+.25*max(0,t))
    for q in'LR':s.grip(q,(22,30,18),(0,8,10))
    return s
def rest_(ch,N=144,look=((0,0),(.18,16),(.42,16),(.55,-12),(.82,-12),(1,0)),arms=True):
    """standing at ease: weight goes from one leg to the other, breathing, looking round with pauses"""
    s=Act(ch,N);k=KK(s)
    for i in range(N+1):
        u=i/N;b=S(2*math.pi*u*4);w=math.tanh(2.2*S(2*math.pi*u))/.976;rx=.034*k*w;ry=(-.014-.006*(1-w*w))*k;s.root(i,fwd(rx,ry,.006*k*S(2*math.pi*u*2+1)))
        s.spine(i,2.2+.9*b,-3.0*w,3*S(2*math.pi*u+.6))
        h=0
        for (a,x),(c,y) in zip(look,look[1:]):
            if a<=u<=c:h=x+(y-x)*sst(0,1,(u-a)/(c-a))
        s.head(i,2+1.2*S(2*math.pi*u*2+.4),h)
        for q,sg in(('L',1),('R',-1)):
            s.foot(i,q,sg*.105*k,(.05 if q=='L' else -.03)*k,yaw=sg*(12 if q=='L' else 8))
            if arms:arm(s,i,q,3+2.0*S(2*math.pi*u*2+sg)+1.5*b,L=.985+.006*S(2*math.pi*u+sg),out=.035+.01*S(2*math.pi*u*2+sg*2),off=(rx*1.4,ry,.0))
    for q in'LR':s.grip(q,(24,32,20),(0,8,10))
    return s
def ease(ch):return rest_(ch)
def hello(ch):
    """waving from the elbow, body leaning a little with it, other arm loose"""
    s=rest_(ch,72,((0,0),(.3,6),(.7,-4),(1,0)));k=KK(s)
    for i in range(73):
        u=i/72;m=S(2*math.pi*u*6);sh=s.sh['R'];s.hand(i,'R',fwd(sh.x-(.17+.085*m)*k,sh.z+(.235-.025*m*m)*k,-sh.y+.13*k),fwd(-.38*m,1,.10),fwd(1,.38*m,.12),off=(0,0))
        s.root(i,fwd(.016*k*S(2*math.pi*u),(-.014+.008*abs(S(2*math.pi*u*2)))*k,0));s.spine(i,-1+.8*S(2*math.pi*u*2),-3+2.0*S(2*math.pi*u*2),-4)
    s.grip('R',(9,11,7),(0,5,5));return s
def lookup(ch):
    """once: looks ahead, then slowly up at the sky, hands opening a little"""
    s=Act(ch,48);k=KK(s)
    for i in range(49):
        u=i/48;e=sst(.12,.62,u);b=S(2*math.pi*u*1.5);rx=.02*k*S(math.pi*u);s.root(i,fwd(rx,-.012*k,-.02*k*e));s.spine(i,2-9*e+.8*b,2*e,-3*e);s.head(i,3-34*e,-7*S(math.pi*u))
        for q,sg in(('L',1),('R',-1)):
            s.foot(i,q,sg*.10*k,(.04 if q=='L' else -.03)*k,yaw=sg*10);arm(s,i,q,2+13*sst(.25+.05*sg,.8,u),L=.99-.05*e,out=.035+.09*e,off=(rx,0,0),curl=.16+.35*e)
    for q in'LR':s.grip(q,(17,22,14),(0,6,8))
    return s
def lower(ch):
    """letting a heavy pipe down hand over hand. pipe stands .40 m ahead; a held hand goes down .36 m in .6 of the loop"""
    s=Act(ch,30)
    for i in range(31):
        u=i/30;d=S(4*math.pi*u);rx=.018*S(2*math.pi*u);s.root(i,fwd(rx,-.075+.016*d,-.03));s.spine(i,10+3.2*S(4*math.pi*u+.5),0,7*S(2*math.pi*u));s.head(i,13+3*S(4*math.pi*u),-5*S(2*math.pi*u))
        for q,sg in(('L',1),('R',-1)):
            v=(u+(0 if sg>0 else .5))%1
            if v<.6:y=1.32-.36*(v/.6);o=0
            else:w=(v-.6)/.4;e=w*w*(3-2*w);y=.96+.36*e;o=S(math.pi*w)
            s.hand(i,q,fwd(sg*(.012+.05*o),y,.395-.05*o),fwd(-sg*.62,.10+.12*o,.78),fwd(0,1,-.06),off=(.078,.062+.02*o));s.foot(i,q,sg*.15,.17 if q=='L' else -.19,yaw=sg*14)
    for q in'LR':s.grip(q,(44,48,30),(0,16,18))
    return s
def levers(ch):
    """working two levers, eyes going between the levers and the drill on the left"""
    s=Act(ch,96)
    for i in range(97):
        u=i/96;b=S(2*math.pi*u*3);w=S(2*math.pi*u);s.root(i,fwd(.02*w,-.03,.01));p=.5-.5*math.cos(2*math.pi*u*2);r=.5-.5*math.cos(2*math.pi*u*3+1.2);s.spine(i,10+1.0*b,-1.5*w,5*S(2*math.pi*u*2))
        l=sst(.22,.34,u)-sst(.62,.74,u);s.head(i,16-20*l,6+38*l)
        for q,sg,pp in(('L',1,p),('R',-1,r)):
            s.hand(i,q,fwd(sg*.13,1.06+.02*S(pp*3.1),.44-.10*pp),fwd(-sg*.18,.05,.98),fwd(-sg*.95,.25,0),off=(.085,.02));s.foot(i,q,sg*.14,.12 if q=='L' else -.10,yaw=sg*11)
    for q in'LR':s.grip(q,(50,56,36),(0,20,22))
    return s
def press(ch):
    """reaches from the side, presses the button at (-.03,.99,.667) at .5, holds, lets go"""
    s=Act(ch,40)
    for i in range(41):
        u=i/40;e=sst(.0,.36,u);d=sst(.36,.5,u)-sst(.72,.84,u);g=sst(.84,1,u);s.root(i,fwd(-.012*e,-.02-.012*e,.012+.035*e));s.spine(i,5+9*e+1.5*d,0,2+6*e);s.head(i,12+5*e,-3*e)
        for q,sg in(('L',1),('R',-1)):s.foot(i,q,sg*.12,.10 if q=='L' else -.10,yaw=sg*10)
        arm(s,i,'L',4-5*e,L=.985,out=.035,off=(0,-.02,0))
        z=.36+.307*e-.03*(1-d)*e;y=.96+.03*e+.085*(1-d)*e+.05*S(math.pi*min(1,u/.36));s.hand(i,'R',fwd(-.20+.17*e+.03*g,y+.002+.05*g,z-.05*g),fwd(.10*e+.05,-.42-.10*d,.86),fwd(1,.05,.05),off=(.172,-.004))
    s.grip('R',(66,72,50));s.grip('L',(22,30,18),(0,8,8))
    for j,dg in enumerate((8,10,6)):
        b=s.r.pose.bones[f'finger2-{j+1}.R'];b.rotation_quaternion=M.Rotation(math.radians(dg),3,'X').to_quaternion()
        for f in(0,40):b.keyframe_insert('rotation_quaternion',frame=f)
    return s

# ───── farmer (dragon-backbone pump reel)
def carry(ch):
    """walking with a pot on the right shoulder: pot centre (-.215,1.60,.02)*k, right hand over it"""
    s=walk(ch);k=KK(s)
    for i in range(27):
        u=i/26;c=math.cos(2*math.pi*u);rx=.020*k*math.cos(2*math.pi*(u-.31));ry=(-.042+.016*math.cos(4*math.pi*(u-.31)))*k
        s.spine(i,3+1.2*math.cos(4*math.pi*(u-.1)),4-2.2*math.cos(2*math.pi*(u-.31)),-3*c);s.head(i,-2+1.0*math.cos(4*math.pi*u),9+3*c)
        s.hand(i,'R',fwd(-.29*k+rx,1.72*k+ry,.13*k),fwd(.45,.55,-.55),fwd(.6,.0,.6),off=(.08,.02));e=s.E['handpR'];e.location=fwd(-.62*k,1.15*k,.25*k);e.keyframe_insert('location',frame=i)
    s.grip('R',(20,26,16),(0,10,12));return s
def potpath(u):
    """pot held in both hands: height, forward, tilt (0 upright, 1 pouring) for the pour action"""
    e=sst(.10,.42,u)-sst(.80,.98,u);return 1.00-.02*e,.40+.06*e,e
def pour(ch):
    s=Act(ch,60);k=KK(s)
    for i in range(61):
        u=i/60;y,z,e=potpath(u);t=math.radians(112*e);b=S(4*math.pi*u);s.root(i,fwd(0,-.03-.02*e,-.03*e));s.spine(i,8+12*e+.8*b);s.head(i,16+6*e,3*S(2*math.pi*u))
        for q,sg in(('L',1),('R',-1)):
            s.hand(i,q,fwd(sg*.150,y*k,z*k),fwd(-sg*.05,-.25*math.cos(t)-.75*S(t)*.6,.95-.35*e),fwd(0,math.cos(t*.45),S(t*.45)),off=(.09,.012));s.foot(i,q,sg*.12,.10 if q=='L' else -.12,yaw=sg*10)
    for q in'LR':s.grip(q,(16,20,12),(0,12,12))
    return s
def pushp(ch):
    """pushing an upright plank forward along the ground: its top edge is held at (+-.17, .86, .44..80)"""
    s=Act(ch,36);k=KK(s)
    for i in range(37):
        u=i/36;e=.5-.5*math.cos(2*math.pi*u);s.root(i,fwd(0,-.10-.05*e,-.06+.16*e));s.spine(i,24+16*e);s.head(i,-4-8*e,4*S(2*math.pi*u))
        for q,sg in(('L',1),('R',-1)):
            s.hand(i,q,fwd(sg*.17,.86*k,(.44+.36*e)*k),fwd(-sg*.06,-.30,.92),fwd(-sg,.0,.0),off=(.085,.02))
            s.foot(i,q,sg*.13,.22 if q=='L' else -.34,yaw=sg*10,roll=0)
    for q in'LR':s.grip(q,(44,50,32),(0,16,18))
    return s
def tired(ch):
    """hands on the knees, breathing hard"""
    s=Act(ch,48);k=KK(s)
    for i in range(49):
        u=i/48;b=S(4*math.pi*u);s.root(i,fwd(0,-.13+.010*b,-.13));s.spine(i,40-3.6*b,0,2*S(2*math.pi*u));s.head(i,-10-5*b+4*S(2*math.pi*u),10*S(2*math.pi*u))
        for q,sg in(('L',1),('R',-1)):
            s.hand(i,q,fwd(sg*.20,.545*k,.16*k),fwd(-sg*.28,-.72,.42),fwd(-sg*.8,0,.45),off=(.07,.012));s.foot(i,q,sg*.17,.06 if q=='L' else -.02,yaw=sg*18)
            e=s.E['handp'+q];e.location=fwd(sg*.62*k,.95*k,-.05);e.keyframe_insert('location',frame=i)
    for q in'LR':s.grip(q,(26,30,18),(0,4,4))
    return s
PR,PSP,PW=.30,90,.62
def pedal(ch):
    """treading round a pedal wheel: y=0 is the top of the wheel, wheel centre (y -.30, z .06), one loop = 90 degrees; pegs of the left foot stand at 0 at u=0 -> a=+28.. the right ones 45 degrees behind"""
    s=Act(ch,28);k=KK(s);hal=PSP*PW/2
    for i in range(29):
        u=i/28;c=math.cos(2*math.pi*u);s.root(i,fwd(.026*math.cos(2*math.pi*(u-.31)),-.055+.012*math.cos(4*math.pi*u),-.03));s.spine(i,15+1.5*math.cos(4*math.pi*u),-2*c,4*c);s.head(i,-2,4*S(2*math.pi*u))
        for q,sg in(('L',1),('R',-1)):
            p=(u+(0 if sg>0 else .5))%1
            if p<PW:a=hal-PSP*p;li=0
            else:v=(p-PW)/(1-PW);e=v*v*(3-2*v);a=-hal+2*hal*e;li=.17*S(math.pi*v)**1.1
            r=math.radians(a);s.foot(i,q,sg*.115,.06+PR*S(r)-.045,lift=PR*math.cos(r)-PR+li,yaw=sg*4,roll=(-a*-.35 if p<PW else 10*S(math.pi*v)))
            s.hand(i,q,fwd(sg*.23,1.06*k,.47),fwd(-sg*.08,-.28,.94),fwd(-sg,.0,.0),off=(.085,.02))
    for q in'LR':s.grip(q,(54,60,40))
    return s
def shade(ch):
    """looking far away with a hand above the eyes, other hand on the hip"""
    s=rest_(ch,96,((0,-8),(.3,-14),(.6,12),(.85,10),(1,-8)),arms=False);k=KK(s)
    for i in range(97):
        u=i/96;b=S(4*math.pi*u);h=s.head
        s.hand(i,'R',fwd(-.055*k+.012*S(2*math.pi*u),1.565*k+.003*b,.200*k),fwd(.93,.12,.22),fwd(.12,.30,.92),off=(.10,.0));e=s.E['handpR'];e.location=fwd(-.60*k,1.30*k,.30);e.keyframe_insert('location',frame=i)
        s.hand(i,'L',fwd(.185*k,1.02*k+.002*b,.05),fwd(-.55,-.45,.62),fwd(-.35,.8,.35),off=(.06,.012));e=s.E['handpL'];e.location=fwd(.65*k,1.15*k,-.12);e.keyframe_insert('location',frame=i)
    s.grip('R',(6,8,5),(0,5,5));s.grip('L',(24,30,18),(0,6,6));return s
def hammer(ch):
    """striking with a mallet: grip goes from (-.10,1.28,.36) down to (-.08,.98,.52); left hand rests on the work at (.17,.86,.45)"""
    s=Act(ch,24);k=KK(s)
    for i in range(25):
        u=i/24;e=.5+.5*math.cos(2*math.pi*u) if u<.5 else .5+.5*math.cos(2*math.pi*u);d=(1-sst(.30,.50,u)) if u<.5 else sst(.56,1,u)
        s.root(i,fwd(-.01,-.06,.01));s.spine(i,24-8*d,0,4-8*d);s.head(i,12+4*(1-d),-2)
        s.hand(i,'R',fwd(-.09*k,(.98+.30*d)*k,(.50-.12*d)*k),fwd(.10,-.25+.9*d,.95-.4*d),fwd(.55,.75-.2*d,.1),off=(.085,.02));s.hand(i,'L',fwd(.17*k,.872*k,.45*k),fwd(-.25,-.22,.94),fwd(-1,.05,-.1),off=(.085,.012))
        for q,sg in(('L',1),('R',-1)):s.foot(i,q,sg*.14,.12 if q=='L' else -.14,yaw=sg*12)
    s.grip('R',(56,62,42),(0,24,26));s.grip('L',(8,12,8),(0,6,6));return s

# ───── petrol bunk worker
def show(ch):
    """once: stands, looks at the viewer, then swings the left arm out with an open palm towards the thing beside him and looks at it, nodding"""
    s=Act(ch,96);k=KK(s)
    for i in range(97):
        u=i/96;e=sst(.18,.42,u);b=S(2*math.pi*u*2);n=S(2*math.pi*(u-.62)*4)*sst(.62,.68,u)*(1-sst(.86,.95,u));sh=s.sh['L'];rx=.03*k*e;s.root(i,fwd(rx,-.014*k,0))
        s.spine(i,2+.9*b,2.0*e,9*e);s.head(i,2+5*n,14*e*(1-sst(.62,.75,u))+2*S(math.pi*u))
        d0=fwd(sh.x+.06*k,sh.z-.50*k,-sh.y+.05*k);d1=fwd(sh.x+.40*k,sh.z-.13*k+.012*k*b,-sh.y+.24*k);p=d0.lerp(d1,e);p.z+=.06*k*S(math.pi*e)
        a=fwd(-.1,-1,.16).lerp(fwd(.88,.55,.25),e);kk=fwd(-.12,.05,1).lerp(fwd(-.35,.25,.9),e);s.hand(i,'L',p,a,kk,off=(.0,0));arm(s,i,'R',3+2*b,L=.985,out=.035,off=(rx,0,0))
        for q,sg in(('L',1),('R',-1)):s.foot(i,q,sg*.105*k,(.05 if q=='L' else -.03)*k,yaw=sg*(13 if q=='L' else 8))
    s.grip('L',(-2,3,2),(0,3,3));s.grip('R',(24,32,20),(0,8,10));return s

def crawl(ch):
    """crawling on hands and knees, forward = +z, 30 frames a loop, about .52 m (times k) a loop. Move the person that far. Hips at z=0"""
    s=Act(ch,30);k=KK(s);St=.52*k;w=.62;hip=s.hp['L'].z;R=s.rest['root'].to_3x3()
    for i in range(31):
        u=i/30;c=math.cos(2*math.pi*u);a=math.radians(66)
        b=s.r.pose.bones['root'];b.location=R.inverted()@fwd(.018*k*c,.50*k-hip+.008*k*math.cos(4*math.pi*u),0);b.keyframe_insert('location',frame=i)
        q0=M.Rotation(a,3,'X')@M.Rotation(math.radians(4*c),3,'Z');b.rotation_quaternion=(R.inverted()@q0@R).to_quaternion();b.keyframe_insert('rotation_quaternion',frame=i)
        s.spine(i,10+2*math.cos(4*math.pi*u),2.5*c,3*c);s.head(i,-46+3*math.cos(4*math.pi*u),4*c)
        for q,sg in(('L',1),('R',-1)):
            def ph(o):
                p=(u+o)%1
                if p<w:return St*w*(.5-p/w)*1.0,0
                v=(p-w)/(1-w);e=v*v*(3-2*v);return St*w*(-.5+e),S(math.pi*v)
            z,l=ph(0 if sg>0 else .5);zz,ll=ph(.5 if sg>0 else 0)
            s.foot(i,q,sg*.12*k,-.42*k+zz,lift=.035*k+.03*k*ll,yaw=sg*4,roll=82);p=s.E['footp'+q];p.location=fwd(sg*.16*k,-.10*k,.35*k+zz);p.keyframe_insert('location',frame=i)
            s.hand(i,q,fwd(sg*.19*k,.035*k+.07*k*l,.60*k+z),fwd(-sg*.05,-.06+.25*l,1),fwd(-sg,0,0),off=(.06,.0));e=s.E['handp'+q];e.location=fwd(sg*.55*k,.45*k,.15*k);e.keyframe_insert('location',frame=i)
    for q in'LR':s.grip(q,(4,6,4),(0,2,2))
    return s

def kneel_(s,i,k,lean=0,down=0):
    R=s.rest['root'].to_3x3();hip=s.hp['L'].z;b=s.r.pose.bones['root'];b.location=R.inverted()@fwd(0,(.47-down)*k-hip,.0);b.keyframe_insert('location',frame=i)
    for q,sg in(('L',1),('R',-1)):
        s.foot(i,q,sg*.12*k,-.40*k,lift=.03*k,yaw=sg*4,roll=80);p=s.E['footp'+q];p.location=fwd(sg*.18*k,.02*k,.75*k);p.keyframe_insert('location',frame=i)
def pet(ch):
    """kneeling, stroking an animal in front: right palm runs from (-.02,.50,.30) to (-.02,.46,.58) and back, looks down at it"""
    s=Act(ch,60);k=KK(s)
    for i in range(61):
        u=i/60;e=.5-.5*math.cos(2*math.pi*u*2);b=S(2*math.pi*u);kneel_(s,i,k);s.spine(i,16+4*e);s.head(i,16+2*b,5*b)
        s.hand(i,'R',fwd(-.03*k,(.52-.05*e+.03*max(0,-S(2*math.pi*u*2)))*k,(.32+.24*e)*k),fwd(.12,-.18,1),fwd(1,.05,.05),off=(.07,.01))
        s.hand(i,'L',fwd(.17*k,.40*k,.20*k),fwd(-.25,-.55,.8),fwd(-.8,.2,.3),off=(.07,.01))
    s.grip('R',(10,14,8),(0,6,6));s.grip('L',(16,20,12),(0,6,6));return s
def lay(ch):
    """once: bends down and lays a cloth on something low in front, then comes up a little"""
    s=Act(ch,60);k=KK(s)
    for i in range(61):
        u=i/60;e=sst(.05,.5,u)-.45*sst(.72,1,u);b=S(2*math.pi*u);s.root(i,fwd(0,(-.03-.13*e)*k,(-.10*e)*k));s.spine(i,8+50*e);s.head(i,10-8*e,4*b)
        for q,sg in(('L',1),('R',-1)):
            s.foot(i,q,sg*.13*k,(.10 if q=='L' else -.12)*k,yaw=sg*8);s.hand(i,q,fwd(sg*(.26+.04*e)*k,(1.02-.50*e)*k,(.36+.20*e)*k),fwd(-sg*.1,-.55-.2*e,.75),fwd(-sg,.1,.05),off=(.08,.012))
    for q in'LR':s.grip(q,(34,40,26),(0,16,18))
    return s
def spread(ch):
    """cooking: right hand turns a ladle in circles over a flat pan at (0,.92,.46), left hand on the edge of the table"""
    s=Act(ch,48);k=KK(s)
    for i in range(49):
        u=i/48;a=2*math.pi*u*2;b=S(2*math.pi*u);stand(s,i,.01*b);s.root(i,fwd(.01*b,-.03,.02));s.spine(i,12+1.2*b,0,-3*math.cos(a));s.head(i,22+1.5*b,3*b)
        s.hand(i,'R',fwd((-.03+.07*math.cos(a))*k,1.02*k,(.44+.06*S(a))*k),fwd(.25,-.45,.85),fwd(.9,.35,.05),off=(.085,.02));s.hand(i,'L',fwd(.24*k,.93*k,.34*k),fwd(-.15,-.35,.9),fwd(-.95,.1,.1),off=(.08,.012))
    s.grip('R',(50,56,38),(0,20,22));s.grip('L',(14,18,10),(0,6,6));return s
def sit(ch):
    """sitting on something .44 m high (front edge at z=.10), hands on the knees, looking round"""
    s=Act(ch,144);k=KK(s);R=s.rest['root'].to_3x3();hip=s.hp['L'].z
    for i in range(145):
        u=i/144;b=S(2*math.pi*u*4);w=S(2*math.pi*u);r=s.r.pose.bones['root'];r.location=R.inverted()@fwd(.004*w,.53*k-hip,-.06*k);r.keyframe_insert('location',frame=i)
        s.spine(i,9+.9*b,1.2*w,3*w);s.head(i,-2+1.5*S(2*math.pi*u*2),16*S(2*math.pi*u+.5))
        for q,sg in(('L',1),('R',-1)):
            s.foot(i,q,sg*.13*k,(.42 if q=='L' else .36)*k,yaw=sg*10);p=s.E['footp'+q];p.location=fwd(sg*.20*k,.80*k,1.3*k);p.keyframe_insert('location',frame=i)
            s.hand(i,q,fwd(sg*.15*k,.555*k+.003*b,.30*k),fwd(-sg*.12,-.22,.95),fwd(-sg,.05,.05),off=(.07,.012));e=s.E['handp'+q];e.location=fwd(sg*.50*k,.65*k,-.25*k);e.keyframe_insert('location',frame=i)
    for q in'LR':s.grip(q,(16,22,14),(0,8,8))
    return s
def flower(ch):
    """sitting on something .44 m high and stringing flowers: left hand holds the string in front of the belly, right hand brings a bud, winds the thread round and pulls it tight"""
    s=Act(ch,72);k=KK(s);R=s.rest['root'].to_3x3();hip=s.hp['L'].z
    for i in range(73):
        u=i/72;a=2*math.pi*u*2;b=S(2*math.pi*u*2);w=S(2*math.pi*u);r=s.r.pose.bones['root'];r.location=R.inverted()@fwd(.003*w,.53*k-hip,-.06*k);r.keyframe_insert('location',frame=i)
        s.spine(i,13+.8*b,1.0*w,2*w);s.head(i,20+1.5*S(2*math.pi*u*2),-4+4*S(2*math.pi*u+.5));pl=max(0,S(a+1.2))
        for q,sg in(('L',1),('R',-1)):
            s.foot(i,q,sg*.13*k,(.42 if q=='L' else .36)*k,yaw=sg*10);p=s.E['footp'+q];p.location=fwd(sg*.20*k,.80*k,1.3*k);p.keyframe_insert('location',frame=i)
            e=s.E['handp'+q];e.location=fwd(sg*.52*k,.62*k,-.20*k);e.keyframe_insert('location',frame=i)
        s.hand(i,'L',fwd(.055*k,(.86+.004*b)*k,.31*k),fwd(-.70,.05,.70),fwd(-.35,.85,-.30),off=(.09,.0))
        s.hand(i,'R',fwd((-.060-.035*pl+.022*math.cos(a))*k,(.865+.028*S(a)+.02*pl)*k,(.315+.018*math.cos(a+1))*k),fwd(.72,.0,.66),fwd(.35,.85,-.25),off=(.09,.0))
    s.grip('L',(30,46,30),(0,14,18));s.grip('R',(28,48,32),(0,16,20));return s
# ───── tractor driver. Person stands at (0,.63,-.72) of the tractor: seat .44 m high, steering wheel centre (0,.705,.685) radius .185, tilted 25 degrees
def _seat(s,i,u,k,lean=11):
    R=s.rest['root'].to_3x3();hip=s.hp['L'].z;b=S(2*math.pi*u*4);w=S(2*math.pi*u);r=s.r.pose.bones['root'];r.location=R.inverted()@fwd(.006*w,(.535+.006*b)*k-hip,.07*k);r.keyframe_insert('location',frame=i)
    for q,sg in(('L',1),('R',-1)):
        s.foot(i,q,sg*.25,.52 if q=='L' else .50,lift=.05,yaw=sg*8,roll=-14);p=s.E['footp'+q];p.location=fwd(sg*.42,.95,1.4);p.keyframe_insert('location',frame=i)
def _rim(s,i,q,sg,th,back=.50):
    c=(0,.705,.685);r=.188;a=back;x=sg*math.cos(a);f=-S(a);ct,st=math.cos(th),S(th);X=x*ct-f*st*1.0;F=f*ct+x*st;p=(X*r,c[1]+F*r*.4226,c[2]+F*r*.906);t=(-F,X) # tangent
    tx,tf=(t if sg>0 else (-t[0],-t[1]));sgn=1
    s.hand(i,q,fwd(p[0]+sg*.004,p[1]+.004,p[2]),fwd(-sg*.62,-.42,.66),fwd(-F*sg,(X*sg)*.4226,(X*sg)*.906),off=(.082,.020))
    e=s.E['handp'+q];e.location=fwd(sg*.62,.45,.0);e.keyframe_insert('location',frame=i)
def drive(ch):
    """driving: both hands on the wheel, small corrections (th = 14 degrees * sin 2 pi u), body moves with the ground"""
    s=Act(ch,96);k=KK(s)
    for i in range(97):
        u=i/96;w=S(2*math.pi*u);b=S(2*math.pi*u*4);_seat(s,i,u,k);s.spine(i,20+1.2*b,1.6*w,2*w);s.head(i,-14+1.5*S(4*math.pi*u),9*S(2*math.pi*u+.6))
        for q,sg in(('L',1),('R',-1)):_rim(s,i,q,sg,math.radians(14)*w)
    for q in'LR':s.grip(q,(58,64,42),(0,24,26))
    return s
def drivelev(ch):
    """once: right hand pulls the lift lever beside the seat (knob from (-.37,.60,.20) to (-.37,.56,-.02)), looks back"""
    s=Act(ch,48);k=KK(s)
    for i in range(49):
        u=i/48;e=sst(.18,.62,u);b=S(2*math.pi*u*2);_seat(s,i,u,k);s.spine(i,17-6*e,3,-8-10*e);s.head(i,-2-6*e,-14-32*e);_rim(s,i,'L',1,0)
        s.hand(i,'R',fwd(-.37,.605-.045*e,.20-.22*e),fwd(-.05,-.62,.78),fwd(.94,.05,.06),off=(.08,.015));q=s.E['handpR'];q.location=fwd(-.85,.75,-.45);q.keyframe_insert('location',frame=i)
    s.grip('L',(58,64,42),(0,24,26));s.grip('R',(52,58,38),(0,22,24));return s
def laugh(ch):
    """laughing: left hand on the belly, right hand points at the thing ahead, shoulders shake, head goes back"""
    s=Act(ch,96);k=KK(s)
    for i in range(97):
        u=i/96;w=S(2*math.pi*u);env=.5+.5*S(2*math.pi*u-1.2);h=S(2*math.pi*u*12)*(.35+.65*env);stand(s,i,.012*w);s.root(i,fwd(.012*w,-.02+.004*h,0));s.spine(i,2-9*env+1.8*h,-2*w,4*w);s.head(i,-4-11*env+2.0*h,-6+7*w)
        s.hand(i,'L',fwd(.05*k,1.02*k+.006*h,.155*k-.02*env),fwd(-.86,.06,.30),fwd(.05,.98,.1),off=(.08,.014));e=s.E['handpL'];e.location=fwd(.62*k,.95*k,-.10);e.keyframe_insert('location',frame=i)
        s.hand(i,'R',fwd(-.20*k,(1.24+.03*env)*k+.010*h,(.50-.03*env)*k),fwd(.12,.02,.98),fwd(.30,.92,0),off=(.085,.0));e=s.E['handpR'];e.location=fwd(-.62*k,.92*k,-.05);e.keyframe_insert('location',frame=i)
    s.grip('L',(16,22,14),(0,8,8));s.grip('R',(66,72,50),(0,22,24))
    for j,d in enumerate((4,6,4)):
        b=s.r.pose.bones[f'finger2-{j+1}.R'];b.rotation_quaternion=M.Rotation(math.radians(d),3,'X').to_quaternion()
        for f in(0,96):b.keyframe_insert('rotation_quaternion',frame=f)
    return s
