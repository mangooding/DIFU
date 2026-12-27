"""Carved and polychromed portrait heads for the 18 wardens.

Dimensions in this file are millimetres, from the mid-point between the eyes.
The skull has a continuous relief for the brows, nasal bridge, orbital cavities,
cheekbones and philtrum. Lids, gaze, brows and mandible have separate joints.
"""
from math import sin,cos,pi,sqrt,exp
import numpy as np
from bronze4 import T,R,X,Y,Z,scale

_SKIN='c88766 edbda2 725450 dfceb1 b9875d bb663a 876e5f 596271 c49059 583526 818475 5b6264 a8beb4 b56c4b bdc5a7 c24b33 b78059 c7966e'.split()
def skin(n):
    return _SKIN[n-1]

INK='19151b'
BRASS='c88536'
GOLD='f5c069'
RED='9c211f'
IVORY='ead8b4'
ONYX='22202a'
JET='11131c'
H='head'
J='jaw'
TAU=2*pi
GENTLE=(2,4,5,6,9,13,15,16)
HEAVY=(3,8,10,11,12,14)
ELDER=(5,11,17,18)
def tone(c,k):
    return bytes(max(0,min(255,round(v*k))) for v in bytes.fromhex(c)).hex()
def mm(v):
    return np.asarray(v,dtype='f8')*.001

class Clay:
    """Local working units and shortcuts for sculpting varied profile surfaces."""
    def __init__(self,m,bone=H):
        self.m=m
        self.b=bone
    def on(self,bone):
        return Clay(self.m,bone)
    def ball(self,c,r,col,metal=0.,rot=(0,0,0),s=16):
        if np.isscalar(r):r=(r,r,r)
        self.m.ball(self.b,mm(c),mm(r),col,metal,rot,s,max(5,s*5//8))
    def pipe(self,p,r,col,metal=0.,s=8,loop=False):
        w=float(r)*.001 if np.isscalar(r) else mm(r).tolist()
        self.m.tube(self.b,mm(p).tolist(),w,col,metal,s,loop)
    def ring(self,c,r,w,col=GOLD,metal=.84,rot=(0,0,0),s=28):
        self.m.ring(self.b,mm(c),r*.001,w*.001,col,metal,rot,s)
    def loft(self,levels,col,metal=0.,s=36):
        self.m.loft(self.b,[tuple(mm(k)) for k in levels],col,metal,s)
    def grid(self,p,col,metal=0.,wrap=False):
        self.m.grid(self.b,mm(p),col,metal,wrap)
    def gem(self,c,r,col=RED):
        x,y,z=c
        self.ball(c,(r,r,r*.5),BRASS,.86,s=10)
        self.ball((x,y,z+r*.27),(r*.68,r*.68,r*.45),col,.4,s=10)

# (height, transverse radius, frontal extent, occipital extent).
# All faces are modelled in the round, including the underside of the jaw.
PROFILE=np.array([
 (-158,2,74,-70),(-155,26,95,-42),(-146,48,108,4),(-126,76,111,53),
 (-101,94,111,80),(-77,103,113,102),(-50,110,111,120),(-22,115,112,129),
 (1,113,110,136),(25,112,114,138),(43,115,112,136),(70,114,104,131),
 (100,105,87,116),(124,89,61,99),(143,65,36,72),(154,36,15,50),(158,1,-18,20)
],dtype='f8')
def axes(n,y):
    w,z,rear=[np.interp(y,PROFILE[:,0],PROFILE[:,i]) for i in range(1,4)]
    jaw=np.clip((-y-20.)/91.,0.,1.)
    if n in GENTLE:
        w*=.982-.076*jaw
        z-=jaw*3.
    if n in HEAVY:
        w*=1.11+.068*jaw
        z+=jaw*9.
    if n==9:
        w*=.96-.12*jaw+.13*np.clip(y/96.,0.,1.)
        rear+=np.clip(y/65.,0.,1.)*33
    if n==17:w*=.96
    if n==11:z+=np.clip(-y/58.,0.,1.)*26
    return w,z,rear

def relief(n,x,y):
    # x may run right across a latitude in the head grid or along an eyelid.
    ax=abs(x)
    def g(u,v,w,h):
        return np.exp(-((ax-u)/w)**2-((y-v)/h)**2)
    heavy=n in HEAVY
    old=n in ELDER
    arch=18+(ax-44)*.105
    f=(12 if heavy else 7)*g(45,arch,43,13)  # superciliary arch
    f-=g(46,1,27,13)*(14 if old or n==9 else 9)
    f+=g(63,-32,36,24)*(14 if old or n==9 else 9)
    f-=g(74,-66,23,28)*(12 if old or n==9 else 5)
    f+=g(0,-20,18,41)*(26 if heavy else (23 if old else 19))
    f+=g(0,-51,18 if heavy else 14,17)*(34 if old else 28 if n not in GENTLE else 23)
    f+=g(18 if heavy else 15,-56,13 if heavy else 10,10)*17
    f-=g(0,-65,15,5)*3
    f+=g(0,-79,43,20)*7+g(6,-73,4,11)*2
    f+=g(0,-130,35,19)*9-g(0,-112,29,9)*4
    fold=ax-(24+np.clip((-y-55)*.61,0.,37.))
    f-=np.exp(-(fold/6)**2-((y+78)/24)**2)*(5 if old else 2)
    if n==3:f+=g(0,-5,17,51)*16
    if n==11:f+=g(0,-44,57,24)*22
    if n==8 or n==12:f+=g(11,22,12,24)*9
    return f

def front(n,x,y):
    w,z,_=axes(n,y)
    return z*np.maximum(0.,1.-(x/w)**2)**.36+relief(n,x,y)

def form(n,y,angles):
    w,z,rear=axes(n,y)
    x=w*np.sin(angles)
    c=np.cos(angles)
    f=(z*np.maximum(c,0.)**.72+relief(n,x,y)*np.clip(c*5.,0.,1.)
       -rear*np.maximum(-c,0.)**.88)
    # taper bottom towards the chin point
    f+=np.clip((-y-126)/32.,0.,1.)**1.85*74*(1.-abs(c)**.8)
    return np.stack((x,np.full_like(x,y),f),axis=1)
def head_shell(d,n):
    col=skin(n)
    # Closer spacing at the nose and eyelids and on the frontal half.
    phi=np.r_[np.linspace(-pi,-1.13,19,endpoint=False),
              np.linspace(-1.13,1.13,72,endpoint=False),np.linspace(1.13,pi,19,endpoint=False)]
    bands=np.r_[np.linspace(-92,-70,8,endpoint=False),np.linspace(-70,35,44,endpoint=False),
                np.linspace(35,124,15,endpoint=False),np.linspace(124,158,10)]
    upper=np.array([form(n,y,phi) for y in bands])
    # A single continuous surface. Each latitude has its own jaw weight,
    # so the cheek does not split at the lip line when the mouth opens.
    lower_y=np.r_[np.linspace(-158,-107,13,endpoint=False),np.linspace(-107,-92,6,endpoint=False)]
    lower=np.array([form(n,y,phi) for y in lower_y])
    d.grid([*lower,*upper],col,.06,True)
    layer=d.m.v[-1][:,10].reshape(-1,len(phi))
    for i,y in enumerate(np.r_[lower_y,bands]):
        weight=np.clip((-y-68)/46,0,1.)
        if weight>0:
            key=J if weight>=1 else 'hinge'+str(round(weight*100))
            layer[i]=d.m.bones.setdefault(key,len(d.m.bones))
    # Medial nostrils, septum shadow and auricular cartilage.
    for s in (-1,1):
        xx=16 if n in HEAVY else 13
        d.ball((s*xx,-61,front(n,xx,-61)+1.6),(6,2.65,2.6),tone(col,.36),0,(8,0,s*14),12)
        w=axes(n,-19)[0]
        if n in (9,11,12,16):
            ear=[(s*(w+v),u,-3.-v*.51) for v,u in [(0,-50),(10,-32),(23,-7),(45,16),(71,39)]]
            d.pipe(ear,[12,24,21,12,.8],col,s=14)
            d.pipe([(x,y,z+11) for x,y,z in ear[:4]],[3,14,12,1],tone(col,.65),s=12)
        else:
            d.ball((s*(w-1),-21,-5),(18,39,17),col,.08,(0,0,-s*16))
            d.ball((s*(w+8),-18,5),(12,27,10),tone(col,.7),0,(0,0,-s*16))
            d.pipe([(s*(w+17*sin(k*.3)),-19+28*cos(k*.3),13) for k in range(12)],3.7,col,s=7)
        if n in (2,6,9,12,13,15,16):
            d.ball((s*(w+4),-50,1),7,GOLD,.8,s=10)
            d.ring((s*(w+6),-69,2),19,3.2,rot=(0,s*30,0))
            if n in (2,13,15,16):
                d.ball((s*(w+7),-99,2),(5,15,5),'5cb0aa' if n in (13,15) else RED,.27,s=9)

# Screen left and right are named from the audience, not the actor.
def pair():
    return ((-1,'L'),(1,'R'))

def eyes(d,n):
    gentle=n in GENTLE
    heavy=n in HEAVY
    luminous=n in (3,6,8,9,11,12,15,16)
    iris='96ecff' if n==8 else 'ffb03f' if luminous else '91552f'
    brow='e7d6b4' if n in (17,18) else 'b49179' if n==5 else '432931' if gentle else '21191b'
    for s,k in pair():
        eye=d.on('lid'+k)
        pupil=d.on('iris'+k)
        browd=d.on('arch'+k)
        a=np.linspace(-1.,1.,21)
        width=30 if heavy or n==9 else 26
        x=48+a*width
        slope=(4.8 if n in (3,6,8,9,12,14,16) else -2 if n in ELDER else 2.4)
        circ=np.maximum(.0001,1.-a**2)**.85
        y0=a*slope
        y1=y0+circ*(11 if heavy else 8)
        y2=y0-circ*(9 if heavy or n==9 else 6.4)
        def curve(x,y,depth):
            return np.stack((s*x,y,front(n,x,y)+depth),axis=-1)
        sclera='6d392c' if n in (3,12,16) else 'b9b5a0' if not luminous else '59402c'
        # A convex cornea section with a tapered lacrimal corner.
        eye.grid([curve(x,y2*(1-u)+y1*u,3.8+circ*(7.+2*sin(pi*u))) for u in np.linspace(0,1,8)],sclera,.14)
        z=front(n,48,0)+12.8
        ang=s*(13 if heavy else 14)
        ir=9.6 if heavy else 7.6
        pupil.ball((s*48,0.,z),(ir+2,ir,3.5),INK,.08,(0,ang,0))
        pupil.ball((s*48.3,0.,z+2.),(ir,ir*.93,2.6),iris,1.58 if luminous else .21,(0,ang,0))
        pupil.ball((s*48.8,.2,z+3.85),(ir*.52,ir*.73,1.9),JET,.11,(0,ang,0),12)
        pupil.ball((s*48.7-2.1,2.5,z+5.25),1.87,'fff6ce',2.4,s=8)
        # Raised upper eyelid, lotus-leaf liner, crease and the lower lash.
        eye.pipe(curve(x,y1,3.4+circ*5.),1.8+2.7*circ,tone(skin(n),.81),s=7)
        eye.pipe(curve(x,y1-.6,5.3+circ*7.6),.5+(2.1 if gentle else 2.55)*circ,INK,s=7)
        eye.pipe(curve(x,y2,4.6+circ*6.),.4+1.5*circ,tone(skin(n),.39),s=6)
        eye.pipe(curve(x,y2-3.,3.6+circ*6.),.6+1.5*circ,tone(skin(n),1.03),s=6)
        d.pipe(curve(x,y1+7,1.),.25+1.1*circ,tone(skin(n),.64),s=6)
        # The chiselled stroke tapers up and out toward the temple.
        xx=np.linspace(14,92,18)
        w=(xx-14)/78
        yy=(17 if heavy else 21)+18*np.sin(w*2.23)+4*w
        if n in (5,9,13,17):yy+=11-23*w
        if heavy:yy+=9*w-7
        size=np.maximum(.06,(1.-w)**.78)*(8 if gentle or n==1 else 15)*(.17+.83*np.clip(w*7,0.,1.))
        curve0=curve(xx,yy,2.6)
        browd.pipe(curve0,size,brow,s=9)
        if not gentle or n==5:
            for off in (-.58,.4):
                browd.pipe(curve(xx,yy+size*off,4.+size*.82),.22+size*.105,tone(brow,1.42),s=5)
        if n in ELDER or n in (8,9,14):
            for j in range(2):
                f=front(n,x,y2-9.-j*5.)
                d.pipe(np.stack((x*s,y2-9.-j*5.,f+1.),axis=-1),.23+1.1*circ,tone(skin(n),.71),s=6)
                x2=np.linspace(24,46+j*6.,11)
                y3=np.linspace(-55,-88-j*10.,11)
                d.pipe(curve(x2,y3,1.45),np.sin(np.linspace(.01,3.13,len(x2)))*1.41,tone(skin(n),.58),s=6)
        if n in (1,4,13):
            # Ink tears anchored to the cheek.
            yy=np.linspace(-8,-87 if n!=13 else -54,13)
            xx=56+2.*np.sin(yy*.08)
            d.pipe(curve(xx,yy,.61),np.linspace(2.,.25,13),INK if n!=13 else GOLD,.26,s=6)

def lips(d,n):
    s=skin(n)
    col='9c3936' if n in (2,4,6,9,13,15,16) else 'a64234' if n==1 else tone(s,.62)
    a=np.linspace(-1.,1.,25)
    x=a*(43 if n in HEAVY else 33 if n in GENTLE else 38)
    y=-91.+a*a*(4 if n in (5,9,17) else -4 if n in HEAVY else 1)
    z=front(n,x,y)
    thick=1.-a*a
    mouth=d.on('cavity')
    mouth.grid([np.stack((x,y+thick*f,z+3.2+thick*1.75),axis=1)
                for f in (-12.,-5.,0.,2.)],'361819')
    top=y+thick*(3.5+2.7*np.exp(-((abs(a)-.24)/.17)**2))
    d.pipe(np.stack((x,top,z+4.),axis=1),.22+thick*5.6,col,.13,s=9)
    d.on(J).pipe(np.stack((x,y-5.,z+4.1),axis=1),.51+thick*6.7,tone(col,1.32),.18,s=9)
    if n in (3,8,12,14,16):
        for side in (-1,1):
            t=side*31.
            dep=front(n,t,-91.)+8
            d.on(J).pipe([(t,-104,dep-2),(t*1.16,-89,dep+6),(t*1.18,-69,dep+11)], [7,5.2,.3],IVORY,.19,s=10)
    if n in (2,4,6,13,15,16):
        d.ball((0.,50.,front(n,0.,50.)+1.),(3.8,9.,2.5),RED if n not in (6,16) else GOLD,.64,s=12)
    if n in (6,15):
        # Inlaid channels run from the temples around the eyes and down the chin.
        seam='ffad53' if n==6 else 'c39453'
        for sign in (-1,1):
            for points in ([(56,104),(43,86),(67,54),(61,35),(83,12),(92,-9),(70,-25),(88,-47),(60,-84),(42,-92)],
                           [(44,85),(20,74),(4,50),(-10,40)],[(70,-25),(62,-35),(42,-39),(32,-54)]):
                c=[]
                for p,q in zip(points[:-1],points[1:]):
                    for t in np.linspace(.0,1.,6,endpoint=False):
                        l=p[0]*(1-t)+q[0]*t
                        v=p[1]*(1-t)+q[1]*t
                        c.append((l*sign,v,front(n,l,v)+.12))
                d.pipe(c,2.4,tone(s,.43),s=6)
                d.pipe(np.array(c)+[0,0,1.8],1.25,seam,1.54 if n==6 else .83,s=6)

def hairline(d,n):
    """Fitted cap with a cut-out contour for ears and forehead, combed into a bun."""
    hue='38222a' if n in (1,16) else 'b33a1d' if n==12 else '827565' if n==5 else '43322a' if n==17 else 'a08870' if n==18 else '201c24'
    if n==3:hue='877c70'
    if n==11:hue='707164'
    phi=np.linspace(-pi,pi,80,endpoint=False)
    base=98.-(155 if n!=17 else 113)*np.minimum(1.,np.abs(phi/1.63)**2.75)
    base+=11*np.sin(phi*4.)**2-5*cos(n)
    levels=[]
    for f in np.linspace(0.,1.,21):
        y=base+(162.-base)*f
        w,front0,back=axes(n,np.minimum(y,158.))
        puff=(1.-f)**.67
        if n in (2,5,13,15,16):puff*=1.55
        z=np.maximum(0.,np.cos(phi))**.72*front0-np.maximum(0.,-np.cos(phi))**.88*back
        x,y,z=(w+8*puff)*np.sin(phi),y+6*puff,z+11*puff*np.cos(phi)
        levels.append(np.stack((x,y,z),axis=1))
    cap=np.array(levels)
    d.grid(cap,hue,.15,True)
    for i in range(0,len(phi),2):
        a=cap[::2,i].copy()
        a[:,0]+=1.25*sin(phi[i]);a[:,2]+=1.25*cos(phi[i])
        a[:,1]+=1.1
        thick=np.sin(np.linspace(.3,3.13,len(a)))*(2.7 if n not in (2,16,13) else 3.8)
        d.pipe(a,thick,tone(hue,1.17+sin(i)*.24),.17,s=5)
    # swept locks hang behind each ear and curl over the shoulders
    if n not in (3,8,11,12,14,18):
        ends=-365 if n not in (1,5,17) else -134
        for i in range(18):
            a=1.19+(TAU-2.38)*i/17
            rr=127+7*sin(21*i)
            x=rr*sin(a);z=rr*cos(a)
            m=d.on('tressL' if x<0 else 'tressR')
            f=np.linspace(0.,1.,14)
            w=1.+.20*f+.11*np.sin(f*7.+i)*f
            p=np.stack((x*w+f*11*np.sin(f*13+i),62+(ends-62-35*sin(3.41*i))*f,
                     z-23-66*f+19*f*np.cos(f*9.+i)),axis=1)
            t=13+6*sin(i*2.)**2
            if i in (0,17):
                t=4.5
                p[:,2]+=58
            m.pipe(p,2+t*np.sin(np.linspace(.51,pi,len(p)))**1.2,tone(hue,1.04+.24*sin(i)),.1,s=7)
            if i%2==1:m.pipe(p+np.array([sin(a),0.,cos(a)])*t*.8,np.linspace(1.78,.4,len(p)),tone(hue,1.8),.16,s=5)
    if n in (1,2,5,12,13,15,16,17):
        y=191 if n in (1,2,12,15) else 152
        rad=76 if n in (2,12,15) else 54
        color=hue if n not in (5,17) else '544338'
        d.ball((0,y,-73),(rad*1.15,rad,rad),color,.14,s=22)
        for j in range(7):
            a=pi*(j+1)/9
            d.ring((0.,y+rad*cos(a),-73.),rad*sin(a),4.,tone(color,1.+.23*sin(10*j)),.19,(90.,0.,-7.),24)
        d.ring((0,y-rad*.60,-70),rad*.86,7.,GOLD,.75,(90,0,0))
        if n in (5,13,15):
            d.pipe([(-146,y-24,-89),(-34,y,-75),(116,y+19,-69),(157,y+31,-73)],[1,4,6,1],BRASS,.84,s=9)
            d.ball((122,y+21,-73),11.,GOLD,.76,s=10)
        if n==12:
            for i in range(12):
                a=i*TAU/12
                p=[(sin(a)*78,67,cos(a)*82-33),(sin(a)*98,146,cos(a)*88-46),
                   (sin(a)*77+14,211,cos(a)*64-66),(sin(a)*71-15,246,cos(a)*95-81),
                   (sin(a)*104-18,282+33*sin(a*5),cos(a)*112-90)]
                d.pipe(p,[17,23,18,9,.2],tone(hue,1.+.20*sin(i*3.7)),.09,s=9)
    if n==2:
        # Lacquered wedding mantle; real inside and outside edges in silhouette.
        for j,sg in enumerate((-1,1)):
            veil=[]
            for t in np.linspace(0.,1.,20):
                row=[]
                for i in range(25):
                    a=pi-(1.68+.32*t)*i/24.
                    r=(90+178*t)*(1.+.10*sin(18*a-1.1*t))
                    row.append((sg*r*sin(a),239-558*t-78*(1.-t)*(i/24)**3,
                                r*cos(a)-72-91*t+19*sin(9*t+4*a)))
                veil.append(row)
            d.on('tressL' if sg<0 else 'tressR').grid(veil,'981e25',.18)
            for i in (23,24):
                d.on('tressL' if sg<0 else 'tressR').pipe(np.asarray(veil)[:,i],2.6 if i==24 else 1.2,GOLD,.77,s=6)
    if n in (2,13,15):
        for i in range(-3,4):
            if n==13 and i>0:continue
            a=i*.35
            center=(113*sin(a),138+16*cos(3*a),109*cos(a))
            size=21 if i==0 else 12+5*cos(i)
            d.gem(center,size*.67,'83c5a4' if n!=2 else RED)
            for j in range(6):
                f=j*TAU/6
                d.ball((center[0]+size*.9*sin(f),center[1]+size*.90*cos(f),center[2]),(size*.27,.62*size,3.5), GOLD if j%2==0 else BRASS,.81,(0,0,-j*60),9)
            if abs(i)==3:
                d.pipe([center,(162*np.sign(i),174,69),(184*np.sign(i),186,68)],[6,4,1],GOLD,.83)
                for f in range(3):
                    h=-44+27*f
                    x=np.sign(i)*(129+18*f)
                    d.pipe([(x,158,73),(x,h,67)],1.2,GOLD,.84,s=5)
                    d.ball((x,h,67),(4,10,4),IVORY,.3,s=8)
    if n==1:
        d.loft([(124,74,77),(145,68,71),(225,57,58),(253,41,41),(254,.5,.5)],'784333',.61)
        for i in range(9):
            a=TAU*i/9.
            d.pipe([(72*sin(a),129,74*cos(a)),(59*sin(a),229,60*cos(a)),(38*sin(a),259,42*cos(a))],[4,5,1],GOLD,.73)
        d.gem((0,199,63),15)

def beard(d,n):
    hue={3:'a59b8d',5:'b99e7a',8:'252331',11:'bfb8a4',14:'2d1c16',17:'c4ab8a',18:'e2c7ac'}[n]
    if n==5:return
    if n in (3,8,11,14,18):
        thick=n in (3,8,14)
        # Twenty-six fluted locks, all rooted around the edge of the jaw.
        for i in range(23):
            t=-1.+i/11
            x=t*(121 if thick else 109)
            z=123.-86*(abs(t)**2.25)+(29 if n==11 else 0.)
            top=-123.+87*t*t
            length=(262 if n not in (3,11,18) else 209 if n!=18 else 351)*(1.-.4*abs(t)**1.7)
            length*=1.+.11*sin(i*2.71)
            w=20. if thick else 16.
            a=np.linspace(0,1,14)
            disp=14*np.sin(a*8.+i*1.6)*a
            line=np.stack((x*(1.+(.58 if thick else -.44)*a)+disp,top-length*a,z+93*a**.61+disp*.78),axis=1)
            chord=d.on('beardL' if t<0 else 'beardR')
            rr=w*np.sin(.5+2.59*a)**.74
            if n in (11,18):rr*=1.19
            chord.pipe(line,rr,tone(hue,.72+.24*cos(i*3.84)),.13,s=8)
            chord.pipe(line+np.stack((rr*t*.46,0*a,rr*.94),axis=1),rr*.127,tone(hue,1.02+.16*sin(i*2.6)),.2,s=5)
    if n in (3,8,14,17,18):
        for sign in (-1,1):
            for j in range(3):
                start=front(n,9.,-73.)+3
                long=n in (8,14,18)
                p=[(sign*1,-73+j*3,start),(sign*29,-79+j*3,134),(sign*54,-89+j*4,120),
                   (sign*73,-118+j*5,132),(sign*104,-157+j*5,168),(sign*136,-152+j*6,175)]
                if not long:p[3:]=[(sign*91,-91+j*6,104),(sign*129,-64+j*3,93)]
                d.pipe(p,[4,10,11,8,4,.4] if long else [3,9,8,4,.3],tone(hue,.8+.19*j),.1,s=8)
    if n==17:
        for s in (-1.,1.):
            d.on(J).pipe([(11*s,-127,110),(21*s,-143,121),(36*s,-211,172),(27*s,-262,191)],[7,18,13,.1],hue,.13,s=10)
    if n in (3,11):
        d.ball((0,41,-24),(137,131,129),tone(hue,.61),.11,s=25)
        for side in (-1,1):
            for i in range(7):
                p=np.linspace(0.,1.,11)
                line=np.stack((side*(89+41*p+7*i+9*np.sin(p*7+i)),56-211*p+4*i,
                                  68-22*i+19*np.sin(p*6+i*.4)),axis=1)
                d.pipe(line,2.+18*np.sin(.34+2.78*p),tone(hue,.66+.14*sin(i*3)),.1,s=8)
            d.on('archL' if side<0 else 'archR').pipe([(side*9,12,120),(side*39,28,118),
                    (side*69,38,107),(side*100,45,81),(side*142,78,63)],[2,10,10,9,1],hue,.13,s=10)
        for i in range(37):
            phi=i*TAU/37.
            x,z=sin(phi),cos(phi)
            p=np.linspace(0,1,12)
            radius=89+76*np.sin(p*1.78)+29*p
            high=1.-max(0.,z)**3
            path=np.stack((x*radius+11*np.sin(8*p+i),141-288*high*p+14*sin(4*i)+17*np.sin(7*p),z*radius-53*p),axis=1)
            if z>.75:
                path[:,2]-=143*p;path[:,1]+=24*p
            d.pipe(path,2+np.sin(.6+2.54*p)*23,tone(hue,.6+.15*sin(i*4)),.12,s=8)
    if n==3:
        d.ball((0,-22,131),(17,50,22),'a0493e',.06,s=18)
        d.ball((0,-54,152),(27,19,14),'b04639',.1,s=16)
        for s in (-1,1):d.ball((s*11,-57,163),(6,6,4),'321d20',s=10)

def headgear(d,n):
    if n in (4,8,14,18):
        white=n==4
        wide=n in (8,18)
        shade='ece2bf' if white else '211d23' if n==18 else '171722'
        trim='b89258' if white else BRASS if n in (14,18) else '586071'
        y={4:446,8:304,14:213,18:324}[n]
        r={4:42,8:125,14:126,18:172}[n]
        d.loft([(57,129,136),(83,137,138),(103,132,138),(y-11,r,r*.81),(y,r*.96,r*.79),(y+4,.1,.1)],shade,.18,s=48)
        for h,r1,r2 in ((58,131,138),(92,137,141),(y-6,r,r*.82)):
            d.pipe([(r1*sin(a),h,r2*cos(a)) for a in np.arange(40)*TAU/40],3.1,trim,.77,s=7,loop=True)
        if n!=4:d.gem((0,76,141),12,'7aa18d' if n==18 else '71221d')
        if wide:
            for j in range(12):
                a=j*pi/6.
                d.pipe([(132*sin(a),94,139*cos(a)),(r*sin(a),y-8,r*.82*cos(a))],2.3,trim,.68,s=6)
        if n==14:
            for s in (-1,1):
                d.ball((s*230,112,-55),(163,60,26),shade,.26,(0,s*9,s*15),20)
                d.pipe([(s*(231+162*sin(a)),112+60*cos(a)+42*sin(a),-54-24*sin(a))
                        for a in np.arange(35)*TAU/35],3.1,'8d6647',.74,s=7,loop=True)
                d.gem((s*319,140,-42),15)
        if n==18:
            d.pipe([(-228,83,-49),(228,83,-49)],9,GOLD,.8)
            for s in (-1,1):
                d.ball((s*232,83,-49),15,BRASS,.9,s=12)
                d.pipe([(s*178,86,-60),(s*217,64,-59),(s*223,58,-87),(s*203,-137,-141)],5,RED,.1)
        if n in (4,8):
            for s,k in pair():
                f=np.linspace(0.,1.,22)
                x=s*(104+224*f)
                y=78-134*f+36*np.sin(8*f)
                z=-16.-189*f+11*np.sin(13*f)
                ribbon=d.on('tress'+k)
                ribbon.grid([np.stack((x,y+i*(22-16*f),z+12*i*np.sin(6*f)),axis=1)
                            for i in np.linspace(-1,1,5)],shade,.19)
                ribbon.pipe(np.stack((x,y+22-16*f,z+12*np.sin(6*f)),axis=1),1.5,trim,.58,s=5)
    if n==16:
        for s in (-1,1):
            h=np.linspace(0,1,31)
            line=np.stack((s*(89.+74*np.sin(h*2.57)),78.+183*h,-3.-69*np.sin(h*4.33)),axis=1)
            d.pipe(line,1.2+40.*(1.-h)**.78*(.93+.08*np.cos(h*18*pi)),'563020',.23,s=14)
            for i in (4,5,11):
                d.pipe(line[i:i+2],43*(1-h[i])**.78,GOLD,.84,s=14)
    if n==17:
        # Herringbone grinding furrows on the rotating upper mill stone.
        m=d.on('millcrown')
        stone='776456'
        d.loft([(119,91,93),(132,102,102),(167,104,104)],'503523',.16)
        m.loft([(162,0,0),(163,263,263),(176,282,282),(237,282,282),(256,260,260),(256,48,48),(162,48,48)],stone,.12,s=44)
        for j in range(30):
            a=TAU*j/30
            m.pipe([(50*sin(a),256,50*cos(a)),(262*sin(a+.23),256,262*cos(a+.23))],4.7,'51473f',.09,s=6)
        for h in (181,192,233):
            m.ring((0,h,0),282,3.,'afa085',.32,(90,0,0),48)
        m.ball((0,252,0),(47,14,47),'322c24',.17)
    if n in (6,9):
        # Fine cracks in the fired surface of the bald skull.
        for i in range(7):
            ang=np.linspace(-1.9,1.9,17)+pi
            y=4.+18*i+np.sin(ang*4.+i)*7.
            p=form(n,y,ang)
            p[:,0]*=1.002;p[:,2]*=1.004
            d.pipe(p,1.,tone(skin(n),.64),.48,s=5)

def steed(d,n):
    bull=n==10
    fur=skin(n)
    size=167 if bull else 127
    muzzle=237 if bull else 348
    jaw=J
    width=111 if bull else 81
    dip=-143 if bull else -189
    d.ball((0,1,-7),(size,162,173),fur,.12,s=28)
    d.ball((0,dip*.45,muzzle*.48),(width*1.15,106,muzzle*.68),tone(fur,1.16),.1,(31,0,0),24)
    d.ball((0,dip+17,muzzle-42),(width,68,73),tone(fur,.65),.18,s=22)
    d.on(J).ball((0,dip-27,muzzle-45),(width*.88,44,68),tone(fur,.95),.09,s=20)
    d.on(J).ball((0,dip*.74-36,muzzle*.47),(width,64,muzzle*.49),tone(fur,.88),.13,(28,0,0),21)
    d.pipe([(-width*.82,dip-11,muzzle+3),(-width*.44,dip-16,muzzle+24),(0,dip-18,muzzle+27),
            (width*.44,dip-16,muzzle+24),(width*.82,dip-11,muzzle+3)],[1,4,5,4,1],INK,.1)
    for s,k in pair():
        p=(s*width*.58,dip+27,muzzle+17)
        d.ball(p,(width*.24,17,10),JET,.21,(0,27*s,31*s),14)
        d.pipe([(s*width*.35,dip+25,muzzle+23),(s*width*.51,dip+47,muzzle+24),(s*width*.75,dip+56,muzzle+11),(s*width*.82,dip+13,muzzle-2)],
               [5,10,9,2],tone(fur,.82),.2,s=10)
        h=size*.72
        d.on('lid'+k).ball((s*h,2,104),(34,23,24),tone(fur,.58),.21,(0,32*s,14*s))
        d.on('lid'+k).ball((s*(h+6),2,109),(25,17,25),INK,.23,(0,32*s,13*s))
        d.on('iris'+k).ball((s*(h+15),1,129),(13,13,8),GOLD,1.52 if bull else .47,(0,32*s,0),14)
        d.on('iris'+k).ball((s*(h+18),1,135),(8,6,3),JET,.12,s=12)
        d.on('iris'+k).ball((s*(h+20),5,138),2.,'fff5d3',2.47,s=8)
        d.on('arch'+k).pipe([(s*55,6,158),(s*(h-14),20,134),(s*(h+25),37,82),(s*size,38,6)],
                    [6,20,22,3],tone(fur,.74),.16,s=10)
        for i in range(5):
            d.pipe([(s*33,88-i*8,149),(s*52,47-i*7,153),(s*73,32-i*7,142),(s*84,20-i*8,129)],
                   [1.,3.,3.,1.],tone(fur,.84+.09*i),.16,s=6)
        if bull:
            d.ball((s*185,-14,-32),(83,36,33),fur,.05,(0,0,-24*s))
            d.ball((s*204,-14,-9),(61,21,13),tone(fur,.5),.06,(0,0,-24*s))
            t=np.linspace(0.,1.,51)
            x=109+228*np.sin(2.11*t)
            y=79+236*t**2.41-32*np.sin(t*4.)
            z=-34+57*np.sin(t*3.7)
            line=np.stack((s*x,y,z),axis=1)
            rad=2.+68*(1.-t)**.65*(1+.044*np.sin(97*t))
            d.pipe(line,rad,'694630',.25,s=16)
            for j in (8,11,15,23,34,37):
                d.pipe(line[j:j+2],rad[j]*1.072,GOLD if j!=11 else RED,.84,s=16)
            d.pipe(line[43:],rad[43:]*1.07,IVORY,.52,s=14)
        else:
            d.on('ear'+k).pipe([(s*62,83,10),(s*78,154,0),(s*84,199,-12),(s*98,245,-13)],[21,41,28,2],fur,.09,s=12)
            d.on('ear'+k).pipe([(s*66,101,35),(s*78,149,32),(s*89,183,15),(s*96,229,0)],[5,26,16,1],tone(fur,.47),.07,s=10)
            # Leather bridle, gilt buckles and the cheek tassels.
            path=[(s*28,76,149),(s*98,94,84),(s*121,82,22),(s*146,14,-17),
                  (s*133,-63,37),(s*90,-126,163),(s*79,-155,260)]
            d.pipe(path,10,'7b3324',.21,s=9)
            d.pipe(np.array(path)+[s*8,1,6],2.3,GOLD,.8,s=6)
            d.ring((s*126,54,38),23,4.2,rot=(0,s*51,0))
            d.ring((s*96,-142,182),24,5.4,rot=(0,s*67,0))
            d.on('tress'+k).pipe([(s*96,-142,180),(s*128,-177,156),(s*141,-231,131),(s*184,-316,114)],[4,11,22,4],RED,.12,s=11)
            d.ball((s*131,-182,150),13,GOLD,.84)
    if bull:
        d.ring((0,dip-29,muzzle+41),53,9.8,rot=(9,0,0),s=37)
        d.ball((0,dip+14,muzzle+31),11,BRASS,.81)
    else:
        d.gem((0,73,151),22)
        d.pipe([(i,-102-36*(i/90)**2,278.-34*(i/90)**2) for i in np.linspace(-86,86,18)],11.,'5a2b21',.07,s=9)
        d.pipe([(i,-104-36*(i/90)**2,288.-34*(i/90)**2) for i in np.linspace(-86,86,18)],3.,GOLD,.74,s=7)
    for i in range(38):
        a=TAU*i/38
        # Mane roots under the poll, longer on the nape than the forelock.
        p=np.linspace(0.,1.,14)
        s=sin(a)
        x=s*(size*.88+122*p)+19*np.sin(8*p+i)*p
        y=104.-244*p+92*cos(a)+34*np.sin(p*7.+i)*p
        z=-91+86*cos(a)-p*186+28*np.sin(p*5.+i)
        d.on('tressL' if s<0 else 'tressR').pipe(np.stack((x,y,z),axis=1),2.+np.sin(.64+2.49*p)*25,
              tone('34241d' if bull else '2c2124',1.+.21*cos(i*7.2)),.09,s=8)
    if bull:
        for j in range(13):
            x=j*16-96
            d.on(J).pipe([(x,dip-32,muzzle-49),(x*1.1,-221,161),(x*1.17,-304-19*sin(j),147),(x*1.7,-338-31*sin(j*1.8),90)],
                        [14,17,13,1],tone('443020',1.+.22*sin(j*9)),.12,s=8)

def build(m,n):
    d=Clay(m)
    if n in (7,10):
        steed(d,n)
        return
    head_shell(d,n)
    eyes(d,n)
    lips(d,n)
    if n not in (6,9):hairline(d,n)
    if n in (3,8,11,14,17,18):beard(d,n)
    headgear(d,n)

def animate(n,t,b):
    base=b['head']
    impulse=(1.5,3.) if n==3 else (1.5,4.5) if n==12 else (3.,)
    def beat(delay,size):
        return sum(exp(-((t-q-delay)/size)**2) for q in impulse)
    # Quiet concentration precedes the effort; focus snaps to the recipient,
    # brows contract, and the jaw follows a fraction of a beat later.
    focus=beat(-.57,.49)
    act=beat(.075,.406)
    release=beat(.72,.74)
    breath=sin(3.1*t+.68*n)
    close=exp(-((t-.65-.245*(n%5))/.089)**2)+exp(-((t-4.73-.13*(n%7))/.103)**2)
    lids=max(.056,(1.-.98*close)*(.89-.24*focus+.27*act+.052*breath))
    if n in (4,5,9,13,15):lids*=.92-.28*release
    force=(4.9,1.95,6.,1.4,2.7,4.2,4.2,4.9,2.7,10.8,6.,6.1,1.7,3.4,1.4,4.1,2.6,3.25)[n-1]
    gape=(5.25 if n==1 else .55)+force*beat(.14,.42)+.76*release+.38*breath
    hinge=T(0.,-.041,-.014)@X(gape)@T(0.,.041,.014)
    b[J]=base@hinge
    if n not in (7,10):
        for y in np.r_[np.linspace(-158,-107,13,endpoint=False),np.linspace(-107,-92,6,endpoint=False),
                       np.linspace(-92,-70,8,endpoint=False),np.linspace(-70,35,44,endpoint=False)[:2]]:
            part=round((-y-68)/.46)
            if 0<part<100:
                b['hinge'+str(part)]=base@T(0.,-.041,-.014)@X(gape*part*.01)@T(0.,.041,.014)
    b['mouth']=base@T(0.,-.090-.00116*gape,.127-.0006*gape)
    b['cavity']=base@T(0.,-.09,0.)@scale(1.,.38+.19*gape,1.)@T(0.,.09,0.)
    for s,k in pair():
        pivot=.115 if n==10 else .091 if n==7 else .048
        tilt=s*(4*focus+7*act-3*release)+2*breath
        reach=(3.9*act-3.6*focus+2.9*release+sin(3*t+s))
        b['arch'+k]=base@T(s*pivot,.027+.001*reach,.1)@Z(tilt)@T(-s*pivot,-.027,-.1)
        b['lid'+k]=base@scale(1.,lids,1.)
        b['iris'+k]=b['lid'+k]@T(.0026*sin(2.*t+n)+.003*focus*s,-.0024*focus+.0015*act,0.)
        b['ear'+k]=base@T(s*.07,.105,0.)@X(-7.+15.*focus+12.*sin(5*t+s))@T(-s*.07,-.105,0.)
        gust=sin(3.7*t+.46*n+s)+1.92*beat(.39,.44)
        b['tress'+k]=base@T(s*.08,.09,-.06)@R(3+gust*2.5,s*2.*gust,3.7*sin(2.*t+s*.45))@T(-s*.08,-.09,.06)
        b['beard'+k]=b[J]@T(0.,-.1,.095)@R(-2.2*gust,0.,3.7*sin(2.4*t+s*.55))@T(0.,.1,-.095)
    b['millcrown']=base@Y(64*t+120*release)
