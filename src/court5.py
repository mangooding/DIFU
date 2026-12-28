"""Ground topologically open around the bore. No fragment clipping."""
from bronze4 import np,T,Y,X,Z,pigment
from descent5 import anchor,well
from math import pi
from random import Random
W='world'
ICE=(4,7,8,13,15)
LAVA=(6,9,10,16)
def ground(m,n,ribbon=True):
    origin=anchor(n+1) if n<18 else np.zeros(3)
    a=np.linspace(0,2*pi,193)[None,:]
    r=np.geomspace(1.65 if n!=18 else .001,31,88)[:,None]
    x=origin[0]+r*np.cos(a);z=origin[2]+r*np.sin(a)
    rho=np.sqrt(x*x+z*z)
    y=np.sin(x*3.3+z)*np.sin(z*2.9-x)*.45+.28*np.sin(x*6+z*5.25)+.16*np.sin(16*z+x*12)
    q=np.clip((rho-2.1)*.35,0,1)
    if n in (4,9,13): y=-.079+y*.025;mat=-2
    elif n in LAVA:y=-.42+.28*y;mat=-3
    elif n==8:y=-.146+q*(y*.54-.27);mat=-4
    else:y=-.26+q*(y*.78-.56);mat=-1
    y=-.18+np.clip((r-1.68)*2.1,0,1)*(y+.18)
    c={13:'711828',9:'694224',4:'326478',8:'7db7c8'}.get(n,'642815' if n in LAVA else '333741')
    m.grid(W,np.stack((x,y,z),-1),c,mat)
    if n>1:well(m,n,18)
    if n<18:well(m,n+1,0)
    if n==1 and ribbon:
        for i in range(34):m.rod('ribbon'+str(i),(0,0,0),(0,1,0),1.,'ed2718',.34,8)

def bridge(m,n,rng):
    metal='ba9156' if n not in ICE else '81a4af'
    col=pigment('403437 603830 353a36 304455 825534 6f3520 424d5c 689198 453032 3c3133 586266 756756 342e38 373744 2c5757 573438 564f49 472528'.split()[n-1])
    width={2:1.13,3:1.04,5:1.27,9:1.12,13:1.06,14:.98,16:1.26,18:1.46}.get(n,1.38)
    planks=n in (1,2,5,13,14,18)
    if n in (4,10,12,15,17):
        sides={4:8,10:10,12:16,15:6,17:40}[n]
        for k in range(4):
            rad=1.72+.253*k
            m.rod(W,(0,-.7,0),(0,-.07*k,0),rad,col*(1-k*.09),.46,sides)
            m.ring(W,(0,-.07*k-.006,0),rad,.019,metal,.69,(90,0,0),sides)
        for j in range(sides):
            p=m.part(W,Y(j*360/sides))
            p.box(W,(0,.002,1.12),(.012,.004,.87),metal,.74)
            p.box(W,(0,.003,1.45),(.082,.006,.082),metal,.87,(0,45,0))
        m.ring(W,(0,0,0),.91,.009,metal,.81,(90,0,0),96)
    else:
        for j in range(19):
            d=.318 if planks else .55
            z=1.61-d*j
            if planks:
                p=m.part(W,T(0,-.134,z)@Y(rng.uniform(-.38,.38)))
                p.box(W,(0,0,0),(width*2+rng.random()*.14,.268,d-.012),col*rng.uniform(.77,1.22),.33)
                for side in (-1,1):
                    p.box(W,(side*(width-.09),.134,0),(.06,.009,.06),metal,.84,(0,45,0))
            else:
                for i in range(4):
                    m.box(W,((i-1.5)*width*.5,-.35,z),(.5*width-.012,.70,d-.014),col*rng.uniform(.78,1.18),-.99 if n!=8 else -4)
        for s in (-1,1):
            m.box(W,(width*s,-.124,-1.13),(.049,.264,5.63),metal,.76)
            m.box(W,((width-.18)*s,-.012,-1.13),(.011,.028,5.63),metal,.79)
            for i in range(17):
                p=m.part(W,T(s*(width-.268),.003,1.53-.312*i))
                for x,z,sx,sz in ((0,.084,.103,.009),(.05,0,.008,.17),(0,-.084,.108,.009),(-.05,-.035,.008,.10),(-.02,.01,.068,.008)):
                    p.box(W,(x,0,z),(sx,.005,sz),metal,.77)
    if n in (1,2,5,14,18):
        for side in (-1,1):
            for j in range(6):
                p=m.part(W,T((1.46 if n!=18 else 1.7)*side,0,-.62-1.19*j))
                p.rod(W,(0,-1.67,0),(0,.54,0),(.125,.083),'32262a',.32,8)
                p.rod(W,(0,.51,0),(0,.58,0),.125,metal,.7,8)
                p.loft(W,[(.56,.052,.052),(.645,.099,.099),(.84,.072,.072),(.864,.02,.02)],'ffc777',1.56,8)
                p.rod(W,(0,.81,0),(0,.908,0),(.139,.02),'422f2b',.68,8)
                if j:p.box(W,(0,.432,.595),(.072,.059,1.19),'783a2a',.46)

def islands(m,n,rng):
    cold=n in ICE
    for i in range(118):
        side=1 if i%2 else -1
        x=side*rng.uniform(2.12,8.8);z=rng.uniform(-8.3,.28)
        if n in (4,13,15,17):z-=2.
        if n in (2,5,10,14,18):
            y=rng.uniform(.06,1.62)
            p=m.part(W,T(x,-.28,z)@Y(rng.uniform(-35,35))@Z(rng.uniform(-21,21)))
            p.box(W,(0,-1+y/2,0),(.36,y+2,.32),'40404a',-.99)
            if i%3==1:
                p.box(W,(0,y-.09,0),(.38,.04,.33),'a6703b',.75)
                p.box(W,(0,y-.16,.165),(.027,.23,.012),'ee9e4f',1.45)
        else:
            y=rng.uniform(.11,2.5 if n in (7,8,11,16) else .92)
            r=rng.uniform(.09,.58)
            p=m.part(W,T(x,-.36,z)@Y(rng.random()*90)@Z(rng.uniform(-22,22)))
            p.loft(W,[(-1.6,r,r),(.04,r*.94,.89*r),(y*.78,r*.62,r*.8),(y,.04,.016,-r*.25,0)],
                pigment('6d8893' if cold else '3c353a')*rng.uniform(.65,1.26),-4 if cold else -1,5 if cold else 7)
            if i%4==1:p.rod(W,(0,.02,r*.84),(-r*.22,y*.9,r*.37),(.019,.004),'a5efff' if cold else 'ff6031',1.5,5)
    for s in (-1,1):
        for i in range(8):
            x=s*rng.uniform(3.8,7.6);z=rng.uniform(-7.6,-.6)
            y=rng.uniform(1.35,4.7);w=rng.uniform(.26,.78)
            seam='eec67d' if not cold else 'b8e7ed'
            m.rod(W,(x-w*.71,y+4,z),(x+w*.71,y+4,z),.037,'ad824f',.78,6)
            for a,d,c in ((-.5,1,'215967' if cold else '871e16'),(-.45,.026,seam),(.425,.026,seam),(-.17,.32,seam)):
                u=np.linspace(0,1,36)[:,None];v=np.linspace(a,a+d,6)[None,:]
                if a==-.17:u=u*.32+.18
                U,V=np.broadcast_arrays(u,v)
                px=x+V*w;py=y+4-U*4+.11*V*V
                pz=z+.023*np.cos(13*V)+(.006 if d<1 else 0)
                if a==-.17:px=x+V*w*(.57+.38*np.cos(U*52))
                m.grid(W,np.stack([px,py,pz],-1),c,-5)
def build(m,n,ribbon=True):
    rng=Random(879+n)
    ground(m,n,ribbon)
    bridge(m,n,rng)
    islands(m,n,rng)
