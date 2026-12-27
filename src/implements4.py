"""The eighteen relics and their answering machines.

All drawings are 3-D, in metres. prop and second are the hand sockets. The
mechanism is sampled directly at shutter time, including the moving chains.
No billboard geometry, no cached pictures, no previous-frame state.
"""
from math import sin, cos, pi, exp, sqrt, atan2, degrees
from random import Random
from bronze4 import T, R, X, Y, Z, scale
import numpy as np

TAU = 2*pi
BASE='world'
HAND='prop'
OTHER='second'
GOLD='e8af54'
LIGHT='ffda86'
BRASS='9b6333'
OXIDE='41645d'
INK='251e21'
RUST='713c2b'
RED='c21b16'
VERMILION='fa4414'
PAPER='ffe1a1'
SILVER='d4dfde'
STONE='4e5052'
IRON='3e4c5c'
JADE='599d83'
WICK='ffbd52'

def key(i):return 'mechanism'+str(i)

def ease(t,start,end):
    x=min(1.,max(0.,(t-start)/(end-start)))
    return x*x*(3.-2.*x)

def spring(t,w=10,d=3):
    return sin(w*t)*exp(-d*t) if t>0 else 0.

def xy(radius,a,z=0):return (radius*cos(a),radius*sin(a),z)

def ellipse(m,b,x,y,z,rx,ry,r,col=GOLD,metal=.82,samples=28):
    m.tube(b,[(x+rx*cos(i*TAU/samples),y+ry*sin(i*TAU/samples),z)
              for i in range(samples)],r,col,metal,seg=7,closed=True)

def lathe(m,b,rings,col,metal=.35,sections=32):
    m.loft(b,[(y,r,r) for y,r in rings],col,metal,seg=sections)

def belt(m,b,y,rad,wire,col=GOLD,metal=.91,num=32):
    m.ring(b,(0,y,0),rad,wire,col,metal,rot=(90,0,0),seg=num)

def pin(m,b,pt,r,col=GOLD,metal=.85):
    m.ball(b,pt,r,col,metal,seg=8,rings=5)

def studded(m,b,y,rad,count,size,col=GOLD):
    for j in range(count):
        a=TAU*j/count
        pin(m,b,(rad*cos(a),y,rad*sin(a)),size,col)

def halo(m,b,r,thickness,depth,c,metal=.75,steps=56):
    m.ring(b,(0,0,depth),r,thickness,c,metal,seg=steps)

def cog(m,b,r,amount,l,w,z,col):
    for j in range(amount):
        a=TAU*j/amount
        m.box(b,xy(r,a,z),(l,w,w*.82),col,.66,rot=(0,0,degrees(a)))

def band(m,b,r1,r2,z0,z1,lo,hi,c,metal=.26,steps=20):
    # closed arc of an annulus, with separate faceted end walls
    a=np.linspace(lo,hi,steps+1)
    def arc(r,z):
        return np.stack((np.cos(a)*r,np.sin(a)*r,np.full_like(a,z)),axis=1)
    spans=[arc(r2,z0),arc(r2,z1),arc(r1,z1),arc(r1,z0)]
    for i in range(4):m.grid(b,[spans[i],spans[(i+1)%4]],c,metal)
    if hi-lo<TAU-.0001:
        for j in (0,-1):
            m.grid(b,[[spans[0][j],spans[1][j]],[spans[3][j],spans[2][j]]],c,metal)

def plate(m,b,outline,depth,c,metal=.7):
    # convex polygon, hard bevels with a slightly raised central ridge
    ring=[[(x,y,z) for x,y in outline] for z in (-depth,depth)]
    for z,pts in zip((-1,1),ring):
        apex=(sum(pt[0] for pt in pts)/len(pts),sum(pt[1] for pt in pts)/len(pts),z*depth*1.7)
        for j,p in enumerate(pts):m.tri(b,p,pts[j-1],apex,c,metal)
    m.grid(b,ring,c,metal,wrap=True)

def bell(m,b,s,small=False):
    # Top is the handle. Wide turned lip makes a real cavern for the striker.
    def curve(points,c,metal):
        lathe(m,b,[(y*s,r*s) for y,r in points],c,metal,12 if small else 36)
    curve([(-1,.446),(-.96,.43),(-.87,.37),(-.57,.32),(-.35,.291),
           (-.27,.244),(-.235,.053),(-.235,.001)],OXIDE,.64)
    curve([(-.32,.001),(-.35,.233),(-.84,.331),(-1,.393),(-1,.446)],BRASS,.72)
    for h,r in [(-.976,.44),(-.852,.37),(-.327,.283)]:
        belt(m,b,h*s,r*s,.015*s,GOLD,.81,12 if small else 36)
    m.rod(b,(0,-.16*s,0),(0,-1.02*s,0),.029*s,BRASS,.56,seg=8)
    pin(m,b,(0,-1.015*s,0),.083*s,LIGHT)
    ellipse(m,b,0,-.155*s,0,.078*s,.119*s,.027*s,BRASS,samples=12)
    if small:return
    for h,r in [(-.73,.345),(-.41,.301),(-.264,.24)]:
        belt(m,b,h*s,r*s,.009*s,BRASS)
    for row in range(3):
        studded(m,b,(-.47-.09*row)*s,(.301+.012*row)*s,18,.029*s,GOLD)
    wave=[]
    for j in range(81):
        a=TAU*j/80
        r=(.364 if j%2 else .352)*s
        wave.append((r*cos(a),(-.753-(j%2)*.082)*s,r*sin(a)))
    m.tube(b,wave,.007*s,LIGHT,.86,seg=5)

def lantern(m,b,r,glow,details=True):
    def stack(rows,c,metal=0):
        lathe(m,b,[(y*r,x*r) for y,x in rows],c,metal,24 if details else 12)
    profile=[(-1.4,.36),(-1.21,.77),(-.9,.956),(-.44,1.),(.44,1.),(.9,.956),(1.21,.77),(1.4,.36)]
    stack(profile,PAPER,glow)
    for i in (-1,1):
        stack([(1.35*i,.001),(1.35*i,.59),(1.46*i,.59),(1.55*i,.47),(1.55*i,.001)],BRASS,.67)
        belt(m,b,1.44*i*r,.593*r,.034*r,LIGHT,.72,16)
    for i in range(12 if details else 6):
        a=TAU*i/(12 if details else 6)
        m.tube(b,[(r*rr*cos(a),r*y,r*rr*sin(a)) for y,rr in profile],r*.016,BRASS,.7,seg=5)
    if details:
        for j in range(-4,5):belt(m,b,.225*j*r,(1.-.044*(abs(j)/4)**3)*r,.011*r,'b8581e',.38,24)
    ellipse(m,b,0,1.86*r,0,.42*r,.58*r,.058*r,BRASS,samples=16)
    m.rod(b,(0,-r*1.54,0),(0,-r*1.86,0),r*.088,BRASS,.68)
    pin(m,b,(0,-1.82*r,0),r*.151,LIGHT)
    for i in range(-2,3):
        m.tube(b,[(0,-r*1.84,0),(r*i*.025,-2.15*r,0),(.068*r*i,-2.84*r,0)],
            [r*.035,r*.043,r*.012],RED,.18,seg=4)

def shears(m,b,s,side):
    k=side*s
    plate(m,b,[(0,0),(-.023*k,.079*s),(-.003*k,.354*s),(.025*k,.283*s),(.031*k,.067*s)],.009*s,SILVER,.87)
    m.tube(b,[(0,.044*s,.010*s),(.021*k,.16*s,.011*s),(-.003*k,.354*s,.009*s)],
        [.009*s,.005*s,.001*s],GOLD,.86,seg=6)
    stem=[(0,.05*s,0),(.01*k,-.032*s,0),(-.038*k,-.087*s,0),(-.056*k,-.107*s,0)]
    m.tube(b,stem,[.017*s,.018*s,.01*s,.011*s],BRASS,.76)
    ellipse(m,b,-.058*k,-.16*s,0,.049*s,.077*s,.011*s,GOLD,samples=24)
    ellipse(m,b,-.058*k,-.16*s,0,.036*s,.064*s,.004*s,RUST,samples=24)
    pin(m,b,(0,0,.011*s),.029*s,GOLD)
    pin(m,b,(0,0,.031*s),.014*s,RED)

def mirror(m,b,r,sun=True):
    m.rod(b,(0,0,-.061*r),(0,0,.029*r),r,'b58b5d',.92,seg=48)
    m.ball(b,(0,0,.033*r),(.889*r,.889*r,.044*r),'9ebdb6',.82,seg=36,rings=10)
    for radius,width,c in [(1.,.029,BRASS),(.963,.017,GOLD),(.878,.027,GOLD),(.822,.008,LIGHT)]:
        halo(m,b,radius*r,width*r,.056*r,c)
    cog(m,b,.924*r,36,.059*r,.035*r,.051*r,LIGHT)
    for i in range(12):
        a=TAU*i/12
        pin(m,b,xy(r*.993,a,.05*r),r*.052,GOLD)
        pin(m,b,xy(r*.993,a,.084*r),r*.027,JADE)
    if sun:
        for i in range(2):
            halo(m,b,(.303+.23*i)*r,.008*r,.081*r,GOLD,1.51)
        pin(m,b,(0,0,.075*r),.119*r,PAPER,2.4)
        cog(m,b,r*.415,16,.154*r,.012*r,.082*r,LIGHT)

def folded(m,b,r,med):
    # double gunwales, a crease and a three-sided central sail
    for side in (-1,1):
        prow=(-r,.53*r,0);stern=(r,.53*r,0)
        p=(-.5*r,.03*r,.15*side*r);q=(.5*r,.03*r,.15*side*r)
        tip=(0,.34*r,.46*side*r)
        for u,v,c in [(prow,p,'d78636'),(p,q,PAPER),(q,stern,'e39742')]:
            m.tri(b,u,v,tip,c,med)
        m.tri(b,prow,tip,stern,LIGHT,med)
        m.tri(b,(-.35*r,.44*r,0),(.35*r,.44*r,0),(0,.87*r,.13*side*r),PAPER,med+.18)
        m.tube(b,[prow,tip,stern],.012*r,WICK,1.73,seg=5)

def flame(m,b,r):
    m.loft(b,[(h*r,s*r,s*.69*r,r*x,0) for h,s,x in [
        (0,.04,0),(.21,.33,0),(.48,.27,.11),(.64,.187,.093),(.82,.131,-.02),(1.1,.002,-.094)]],WICK,2.16,seg=12)
    m.ball(b,(0,.31*r,.15*r),(.147*r,.295*r,.14*r),PAPER,2.61,seg=10)

def sword(m,b):
    # Ring-pommeled curved dao. The two halves share a thick ridge.
    path=[(.0,.137,.037),(.0,.39,.046),(.021,.613,.052),(.054,.794,.06),(.103,.92,.049),(.179,1.028,.003)]
    for side in (-1,1):
        spine=[(x,y,.016*side) for x,y,r in path]
        for d,col in [(-1,SILVER),(1,'759396')]:
            edge=[(x+d*r,y,0) for x,y,r in path]
            m.grid(b,[spine,edge],col,.89)
            m.tube(b,edge,.003,LIGHT if d==1 else SILVER,.92,seg=6)
        m.tube(b,spine,.003,GOLD,.66,seg=5)
    m.rod(b,(0,-.18,0),(0,.177,0),.025,RUST,.47)
    m.ball(b,(0,.14,0),(.128,.032,.065),GOLD,.87)
    pin(m,b,(0,.143,.055),.024,JADE)
    ellipse(m,b,0,-.224,0,.054,.055,.013,GOLD)
    for h in [-.161,-.14,-.11,.08,.103,.173]:belt(m,b,h,.027,.006,GOLD,.8,18)

def steamer(m,b,lid=False):
    if lid:
        lathe(m,b,[(-.093,.002),(-.093,.216),(-.075,.218),(-.045,.143),(-.042,.001)],'a45921',.22)
        ellipse(m,b,0,-.027,0,.065,.045,.014,BRASS)
        for j in range(28):
            a=TAU*j/28
            m.tube(b,[(.02*cos(a),-.039,.02*sin(a)),(.141*cos(a),-.039,.141*sin(a)),
                (.21*cos(a),-.071,.21*sin(a))],.004,LIGHT,.41,seg=5)
        for h,r in [(-.045,.145),(-.063,.194),(-.078,.217)]:belt(m,b,h,r,.005,BRASS)
    else:
        lathe(m,b,[(.013,.005),(.014,.172),(.024,.215),(.154,.215),(.158,.20),(.041,.2),(.041,.001)],'b47734',.19)
        for h in [.032,.064,.108,.145]:belt(m,b,h,.216,.005,BRASS)
        for j in range(42):
            a=TAU*j/42
            m.rod(b,(.215*cos(a),.029,.215*sin(a)),(.215*cos(a),.147,.215*sin(a)),.0031,'74431e',.28,seg=5)
        m.rod(b,(0,.044,0),(0,.085,0),.192,PAPER,1.52)

def coin(m,b,r):
    # Disc with a true square opening, visible from either side.
    for sd in (-1,1):
        ring=[]
        for j in range(48):
            a=TAU*j/48
            ring.append(xy(.28*r/max(abs(cos(a)),abs(sin(a))),a,sd*.078*r))
        m.grid(b,[ring,[xy(.977*r,j*TAU/48,sd*.078*r) for j in range(48)]],BRASS,.77,wrap=True)
        m.tube(b,ring,.046*r,GOLD,.84,seg=7,closed=True)
        halo(m,b,.944*r,.068*r,.073*r*sd,GOLD)
        cog(m,b,.658*r,16,.29*r,.081*r,.092*r*sd,LIGHT)
        if sd==1:m.grid(b,[first,ring],BRASS,.77,wrap=True)
        first=ring
    halo(m,b,.902*r,.099*r,0,GOLD)

def ledger(m,b,width,height,thick,ornamental):
    # A stitched lacquer cover and parallel ragged fore-edges of the leaves.
    m.box(b,(0,0,0),(width*.975,height*.984,thick),PAPER,.16)
    for d in (-1,1):
        m.box(b,(0,0,.553*thick*d),(width,height,.102*thick),RUST,.43)
        for dx in (-1,1):
            m.box(b,(width*.44*dx,0,.613*thick*d),(width*.016,.913*height,.025*thick),GOLD,.74)
            m.box(b,(0,height*.444*dx,.613*thick*d),(.894*width,height*.011,.025*thick),GOLD,.74)
    for j in range(7):
        m.box(b,(-.436*width,(j-3)*.126*height,0),(.153*width,.021*height,thick*1.32),GOLD,.72)
    if ornamental:
        for j in range(7):
            x=(j-3)*width*.099
            m.box(b,(x,0,thick*.63),(.008*width,.79*height,.025*thick),BRASS,.72)
            for i in range(-3,4):
                m.box(b,(x+width*.025,i*.111*height,thick*.638),(.038*width,.014*height,.038*thick),
                    WICK if i==j-3 else PAPER,1.55 if i==j-3 else .37)

def limb(i):
    s=1 if i%2 else -1
    return (s*(.79+.36*(i//2)),2.32+.94*sin(i*2.74)+.28*abs(s),-2.86+.48*sin(i*1.75))

def build(m,n):
    h=HAND
    a=OTHER
    w=BASE
    k=key
    rng=Random(4021+n)
    if n==1:
        bell(m,k(0),3.16)
        for i in range(26):
            t=TAU*i/26
            r=.25+.96*rng.random()
            x,z=r*cos(t),r*sin(t)
            m.tube(k(1+i),[(0,0,0),(.07*x,-.45,.02*z),(.31*x,-1.20,.13*z),
                   (.49*x,-2.22,.21*z),(.94*x,-2.99,.54*z)],[.006,.007,.009,.014,.021],
                   RED if i%3 else VERMILION,.35 if i%3 else 1.28,seg=5)
    elif n==2:
        for side in (-1,1):
            shears(m,k(side+2),1.,side)
            shears(m,k(side+5),5.7,side)
            for j in range(6):
                y=j*.035
                m.tube(k(side+8),[(.0,y,0),(1.3*side,.08-y,.1),(3.1*side,y*2-.07,.2),(5*side,y*3,.04)],
                    .008,RED if j%2 else VERMILION,1.31 if j%2 else .29,seg=5)
    elif n==3:
        bell(m,h,.338)
        m.rod(h,(0,-.09,0),(0,.073,0),.014,RUST,.33)
        m.tube(a,[(0,-1.27,0),(-.018,-.65,0),(.026,-.36,.012),(0,0,0),(0,.31,0),
              (.039,.442,.011),(.133,.519,.031),(.184,.503,.01),(.213,.41,-.023),(.156,.369,-.04),(.105,.399,-.014)],
              [.029,.022,.035,.024,.026,.051,.043,.031,.023,.018,.003],RUST,.42,seg=10)
        bell(m.part(a,T(.136,.402,0)),a,.156,True)
        for y in [-.13,-.11,.10,.12,.30]:belt(m,a,y,.029,.006)
        m.tube(w,[(0,0,-3),(.18,.8,-3),(-.1,1.55,-3.12),(0,2.33,-3.22),(-.18,3.5,-3.33),
              (.09,4.11,-3.18),(-.21,4.49,-3.05)], [.64,.46,.39,.3,.21,.114,.03],IRON,.56,seg=10)
        for i in range(14):
            x,y,z=limb(i)
            m.tube(w,[(.01,1.6+.5*sin(i*3),-3.1),(.52*x,y+.33,z-.14),
                  (.83*x,y+.52,z-.24),(x,y+.48,z),(1.18*x,y+.77,z)],
                  [.145,.122,.076,.055,.005],OXIDE,.6)
            m.rod(w,(x,y+.48,z),(x,y,z),.009,RED,.46)
            bell(m,k(i),.20+.06*(i%3),True)
            m.tube(k(i),[(0,0,0),(.09,-.19,.04),(.032,-.46,.012),(.071,-.8,-.029)],
                   [.021,.036,.026,.009],RED,.23,seg=5)
    elif n==4:
        m.rod(h,(0,-.169,0),(0,.208,0),.0171,BRASS,.7)
        for y in [-.157,-.122,.09,.119,.147]:belt(m,h,y,.023,.005)
        pin(m,h,(0,-.184,0),.029,JADE)
        mirror(m.part(h,T(0,.29,0)),h,.152)
        mirror(m,k(0),1.76)
        halo(m,k(1),1.805,.017,.126,LIGHT,1.84)
        for i in range(6):
            m.rod(k(2+i),(0,0,-.07),(0,0,.06),.85,OXIDE,.76,seg=28)
            halo(m,k(2+i),.788,.031,.065,GOLD)
            halo(m,k(2+i),.569,.016,.073,GOLD)
    elif n==5:
        steamer(m,h,True);steamer(m,a)
        for j in range(8):
            b=k(j)
            band(m,b,1.41,1.73,-.085,.085,0,TAU,BRASS,.55,40)
            cog(m,b,1.566,32,.212,.074,.093,LIGHT)
            halo(m,b,1.418,.026,.082,LIGHT,1.48)
    elif n==6:
        for i in range(10):
            b=k(i)
            lathe(m,b,[(-.2,.68),(.18,.68),(.32,.531),(.62,.472),(3.19,.472),(3.37,.578),
                        (3.67,.622),(5.32,.612)],BRASS,.68)
            for y,rad in [(.31,.545),(.51,.49),(.61,.474),(1.56,.478),(2.03,.472),(2.97,.478),(3.32,.57)]:
                belt(m,b,y,rad,.028,GOLD,.85,24)
            for j in (1,2):
                studded(m,b,1.58+.151*j,.477,12,.048,OXIDE)
            for j in range(6):
                ang=TAU*j/6
                path=[(.481*cos(ang+.2*sin(p*1.56)),.628+p*.113,.481*sin(ang+.2*sin(p*1.56))) for p in range(9)]
                m.tube(b,path,.023,INK,.65,seg=5)
            for y in (1.,1.94,2.84):belt(m,k(20+i),y,.471,.013,VERMILION,1.96,24)
    elif n==7:
        sword(m,h)
        for side in (-1,1):
            for j in range(11):
                blade=k(12+side*11+j)
                height=2.34+.6*sin(j*1.43)+.16*j
                for sd in (-1,1):
                    m.grid(blade,[[(0,-.41,.157*sd),(.0,height*.76,.104*sd),(.27*side,height,.001)],
                        [(-.23,-.41,.01),(-.17,.74*height,.01),(.27*side,height,.001)]],IRON,.76)
                    m.grid(blade,[[(0,-.41,.157*sd),(.0,height*.76,.104*sd),(.27*side,height,.001)],
                        [(.23,-.41,.0),(.17,.74*height,.01),(.27*side,height,.001)]],SILVER,.91)
                m.rod(blade,(0,-.02,.157),(0,height*.76,.104),.011,SILVER,1.51)
    elif n==8:
        for i in range(21):
            ellipse(m,k(i),0,0,0,.035,.052,.011,SILVER if not i%3 else IRON,.74,samples=16)
        for i in range(24):
            b=k(22+i)
            ht=rng.uniform(1.83,5.6)
            m.loft(b,[(-.54,.59,.62),(.74,.52,.5),(.69*ht,.48,.366),
                   (.91*ht,.33,.26,.101,.072),(ht,.004,.004,.115,.116)],'509bb8' if i%3 else 'a4d7da',.58,seg=5)
            m.tube(b,[(.0,.01,.54),(.20,.38*ht,.439),(.01,.52*ht,.384),
                  (.157,.73*ht,.376),(.12,ht,.126)],.009,'befaff',1.7,seg=4)
    elif n==9:
        lathe(m,h,[(0,.004),(.008,.078),(.018,.086),(.031,.049),(.059,.057),
             (.086,.154),(.134,.179),(.134,.158),(.085,.041)],BRASS,.91)
        m.rod(h,(0,.086,0),(0,.115,0),.149,'ff812b',1.54)
        for r,y in [(.08,.01),(.144,.082),(.178,.128)]:belt(m,h,y,r,.007,LIGHT)
        flame(m,k(0),.149)
        for j in range(7):
            belt(m,k(j+1),1.2,.849,.018,GOLD,1.67)
        m.ball(w,(.2,.353,-3.2),(1.69,1.69,1.69),'55381f',.965,seg=44,rings=20)
        for j in range(22):
            pin(m,w,(rng.uniform(-4.,4.),.015,-rng.uniform(2.,5.)),rng.uniform(.13,.51),BRASS,.97)
    elif n==10:
        m.rod(k(0),(0,0,-.18),(0,0,.13),1.21,INK,.16,seg=48)
        for j in range(3):
            halo(m,k(0),1.17+.102*j,.029,.16,VERMILION if j else LIGHT,2.2)
            halo(m,k(0),1.58+.187*j,.021,.07,GOLD)
        for j in range(42):
            phi=TAU*j/42
            m.tube(k(1),[xy(1.22,phi,.04),xy(1.63,.08+phi,.08),xy(2.14+.31*sin(j*17),phi,.185)],
                   [.073,.04,.003],GOLD if j%2 else WICK,1.75,seg=6)
        for j in range(7):
            r=2.26+j*.41
            for s in (-1,1):
                for i in range(12):
                    q=Y(s*(i+1)*6.4)@T(0,j*.32,-r)
                    m.part(w,q).box(w,(0,0,0),(r*.101,.54,.39),STONE,.31)
                    m.part(w,q).box(w,(0,.252,.20),(r*.093,.032,.021),GOLD,.82)
    elif n==11:
        block=m.part('chest',T(0,.493,-.357)@X(-13))
        block.box(w,(0,0,0),(.566,1.049,.238),STONE,.22)
        block.box(w,(0,.522,0),(.634,.122,.29),OXIDE,.41)
        block.box(w,(0,-.5,0),(.64,.125,.32),OXIDE,.41)
        for side in (-1,1):
            block.box(w,(.229*side,0,-.129),(.027,.942,.037),BRASS,.67)
        for j in range(9):
            block.box(w,(0,.345-j*.085,-.129),(.24-.101*(j%2),.022,.02),GOLD,.73)
        bell(block.part(w,T(.31,.431,0)),w,.216,True)
        for j in range(17):
            x=(j-8)*.53
            m.box(k(0),(x,.17+rng.random()*.47,rng.uniform(-.36,0.)),(.76,1.06+rng.random(),1.29),STONE,.20,
                  rot=(1,7*sin(j*3),6*cos(j)))
            m.box(k(0),(x,.92+rng.random()*.47,rng.uniform(-.36,0.)),(.9,.93,1.5),OXIDE,.21)
    elif n==12:
        lathe(m,h,[(-.575,.001),(-.571,.079),(-.531,.089),(-.426,.072),(-.309,.04),(-.19,.028),
               (.245,.028),(.321,.037),(.41,.072),(.516,.088),(.565,.061),(.585,.002)],'875033',.33)
        for y,r in [(-.439,.077),(-.301,.041),(.309,.033),(.44,.083),(.47,.087)]:belt(m,h,y,r,.006)
        bowl=m.part(w,T(0,0,.64))
        lathe(bowl,w,[(0,.205),(.063,.233),(.12,.208),(.379,.283),(.49,.297),
            (.513,.285),(.509,.242),(.37,.209),(.267,.001)],STONE,.2)
        for y,r in [(.081,.227),(.326,.275),(.434,.292)]:belt(bowl,w,y,r,.012,BRASS)
        bowl.rod(w,(0,.381,0),(0,.411,0),.218,'db984a',.35)
        for i in range(123):
            phi=rng.random()*TAU;r=.207*sqrt(rng.random())
            bowl.ball(w,(r*cos(phi),.41+rng.random()*.015,r*sin(phi)),(.005,.005,.014),PAPER,.23,rot=(11,301.*r,i),seg=6,rings=4)
        for i in range(15):
            rod=m.part(w,T(-3.5+.5*i,1.7,-3.1-.1*(i%2))@Z(11))
            rod.rod(w,(0,-2.63,0),(0,2.29,0),.213,RUST,.35)
            for y in (-1.23,.8,1.85):belt(rod,w,y,.217,.04)
    elif n==13:
        folded(m,h,.207,1.58)
        for j in range(24):
            folded(m,k(j),.20+.024*(j%5),1.48)
        for j in range(3):
            belt(m,k(31+j),0,1.,.012,PAPER,1.75,60)
    elif n==14:
        lantern(m.part(h,T(0,-.341,0)),h,.149,1.89)
        for i in range(16):
            side=1 if i%2 else -1
            z=-1.59-.71*(i//2)
            x=side*(1.71+.1*(i%3))
            m.rod(w,(x*1.19,0,z),(x*1.19,3.4,z),.061,RUST,.48)
            m.rod(w,(x*1.24,2.98,z),(x*.87,2.98,z),.041,GOLD,.68)
            m.rod(w,(x,2.98,z),(x,2.39,z),.01,IRON,.66)
            lantern(m,k(i),.181,1.63,False)
            # The watchman's light raises the lacquer shutters. A second
            # silhouette, outside the paper shell, slides up under its cap.
            lathe(m,k(i+20),[(-.25,.072),(-.223,.15),(-.16,.182),(-.074,.19),
                (.074,.19),(.16,.182),(.223,.15),(.25,.072)],'583327',.48,16)
            belt(m,k(i+20),-.224,.148,.008,BRASS,.77,16)
    elif n==15:
        m.rod(h,(0,-.122,0),(0,.257,0),(.009,.003),LIGHT,.89)
        ellipse(m,h,0,-.143,0,.012,.039,.004,GOLD)
        for i in range(12):
            b=k(i)
            band(m,b,.61,1.66,-.16,.16,-.24,.24,JADE if i%2 else OXIDE,.43)
            for radius in (.625,.71,1.54,1.64):
                m.tube(b,[xy(radius,.24*j/10,.17) for j in range(-10,11)],.014,GOLD,.67,seg=5)
            for sign in (-1,1):
                m.tube(b,[xy(.61,.24*sign,.177),xy(1.66,.24*sign,.177)],.021,LIGHT,1.63,seg=6)
            ellipse(m,b,1.16,0,.179,.24,.16,.019,GOLD,samples=20)
            pin(m,b,(1.16,0,.194),.064,'acd9af')
        m.rod(k(19),(0,0,0),(0,1,0),.004,LIGHT,1.7,seg=6)
    elif n==16:
        for j in range(18):
            b=k(j)
            petals=[]
            for i in range(13):
                f=i/12
                hh=f*.221
                half=.058*sin(pi*f)**.81+.0002
                petals.append([(q*half,hh,.051*sin(f*pi*.79)+.011*q*q*sin(pi*f)) for q in np.linspace(-1,1,7)])
            m.grid(b,petals,VERMILION if j%2 else WICK,1.58)
            m.tube(b,[p[0] for p in petals]+[p[-1] for p in reversed(petals)],.0024,LIGHT,1.83,seg=4,closed=True)
        flame(m.part(h,T(0,.059,0)),h,.185)
        for i in range(15):
            a=TAU*i/15
            stone=m.part(w,T(1.63*cos(a),0,-3.78+1.41*sin(a)))
            stone.rod(w,(0,-.14,0),(0,1.04+.41*cos(5*a),0),(.57,.426),IRON,.3,seg=6)
        for i in range(3):
            belt(m,k(20+i),0,1.,.029,VERMILION,2.31,40)
    elif n==17:
        coin(m.part(h,T(-.038,.068,.013)),h,.096)
        for i in range(3):
            b=k(i);r=.53+i*.58
            band(m,b,r,r+.43,-.154,.164,0,TAU,STONE,.39,42)
            for j in range(36):
                a=TAU*j/36
                m.box(b,xy(r+.212,a,.201),(.47,.119+.04*i,.162),BRASS if j%6==0 else OXIDE,.58,rot=(0,0,degrees(a)+11.))
            halo(m,b,r,.016,.233,GOLD,.68)
            halo(m,b,r+.47,.014,.173,LIGHT,1.45)
        coin(m.part(w,T(0,1.8,-2.59)),w,.487)
    elif n==18:
        lathe(m,h,[(-.287,.001),(-.224,.028),(-.18,.029),(-.163,.023),(.322,.018),(.327,.001)],INK,.37)
        lathe(m,h,[(-.317,.001),(-.24,.029),(-.193,.029)],RED,.34)
        for y,r in [(-.19,.028),(-.159,.024),(.111,.022),(.284,.018),(.314,.02)]:belt(m,h,y,r,.0045)
        pin(m,h,(0,-.311,0),.008,RED)
        ledger(m.part(a,T(0,.103,0)@X(-52)),a,.249,.324,.057,False)
        for i in (0,1):
            ledger(m,k(i),1.936,3.51,.288,True)
            side=1 if i else -1
            for j in range(8):
                m.box(k(i),(side*(1.24+.4*j),-.41,0),(.376,2.74+.83*sin(j*2),.79),IRON,.57,rot=(0,0,-.86*side*j))
        m.box(k(2),(0,0,0),(1.,3.9,.085),PAPER,2.46)

def along(p,q):
    # Positive local Y points down the line. X and Z stay unscaled.
    d=q-p
    L=max(.0001,np.linalg.norm(d))
    y=d/L
    x=np.cross(y,[0.,0.,1.])
    x=x/max(.0001,np.linalg.norm(x))
    m=T(*p)
    m[:3,:3]=np.stack((x,d,np.cross(x,y)),1)
    return m

def animate(n,t,b):
    g=b.get(HAND,b.get('handR',T()))
    a=b.get(OTHER,b.get('handL',T()))
    b.setdefault(HAND,g)
    b.setdefault(OTHER,a)
    b.setdefault('world',T())
    spark=g
    k=key
    wind=ease(t,.27,1.52)
    cue=ease(t,2.27,3.08)
    after=ease(t,3.02,4.32)
    rest=ease(t,4.51,5.96)
    heave=cue-.65*rest
    dt=t-3.
    tail=spring(dt,9.,1.42)
    if n==1:
        spark=b['head']@T(0,-.09,.15)
        M=b[k(0)]=T(.04,4.14,-3.24)@Z(2*sin(2*t)+7.6*tail)
        for j in range(26):
            b[k(j+1)]=M@T(.923*cos(j*TAU/26),-2.94,.923*sin(j*TAU/26))@Z(8*sin(j*3+t*2.2)-16*tail)
    elif n==2:
        phi=13.+6.*wind-18*ease(t,2.52,3.04)+8*rest+1.31*tail
        spark=g@T(0,.269,0)
        for side in (-1,1):
            b[k(side+2)]=g@T(0,.132,.012*side)@Z(-side*phi)
            b[k(side+5)]=T(-.21,1.526,-2.97+.08*side)@Z(-side*(phi*1.87+5.))
            b[k(side+8)]=T(side*.448*after,2.37-.71*after,-2.73)@Z(side*(8*after-6*tail))
    elif n==3:
        spark=g@T(0,-.306,0)
        for i in range(14):
            s=(i%2)*2-1
            lag=abs(limb(i)[0])*.138
            swing=spring(t-1.5-lag,13,.96)+spring(dt-lag,12.,.96)
            b[k(i)]=T(*limb(i))@Z(s*31*swing+6*cos(i+t*3.4))@X(7*sin(t*6.+i))
    elif n==4:
        spark=g@T(0,.29,.012)
        b[k(0)]=T(.19,1.79,-2.93)@Y(21*(wind-2*cue+rest))@Z(23*heave)
        b[k(1)]=b[k(0)]@scale(1+.34*after)
        for j in range(6):
            side=1 if j%2 else -1
            b[k(2+j)]=T(side*(2.23+.4*(j//2)),1.38+.372*sin(j+t*1.4),-1.47-1.88*(j//2))@Y(-side*(41+35*heave))
    elif n==5:
        spark=a@T(0,.143,0)
        for j in range(8):
            b[k(j)]=T(0,2.58,-2.67-.61*j)@Z((-1)**j*(7*t+66*cue))@scale(1-j*.068)
    elif n==6:
        for i in range(10):
            d=i//2;side=1 if i%2 else -1
            at=t-.295*d
            b[k(i)]=T(2.09*side,0,-1.31-1.721*d)@Y(side*(8*sin(.9*t)+23*ease(at,2.45,3.19)))
            b[k(20+i)]=b[k(i)]@T(0,.14*sin(3*at),0)@scale(.871+.158*ease(at,2.5,3.12))
    elif n==7:
        spark=g@T(.14,.959,0)
        for side in (-1,1):
            for j in range(11):
                q=t-.101*j
                stroke=ease(q,2.86,3.44)-.42*rest
                b[k(12+side*11+j)]=T(side*(1.47+.17*j+.38*stroke),0,-1.07-.629*j)@Z(-side*(4+12*stroke+.19*j))
    elif n==8:
        p=g[:3,3];q=a[:3,3]
        # Resample the calculated hanging line by arc length for stable link spacing.
        u=np.linspace(0.,1.,61)[:,None]
        ctrl=(p+q)*.5+np.array([.114*tail,-.82+.48*cue-.38*rest,.165])
        pts=(1.-u)**2*p+2.*u*(1-u)*ctrl+u*u*q
        L=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
        x=np.linspace(0,L[-1],22)
        joints=np.stack([np.interp(x,L,pts[:,i]) for i in range(3)],axis=1)
        for j in range(21):
            m=along(joints[j],joints[j+1])
            m[:3,3]=(joints[j]+joints[j+1])*.5
            b[k(j)]=m@Y(90*j+12*t)@scale(.86,15.,.86)
        spark=T(*joints[11])
        for i in range(24):
            side=1 if i%2 else -1
            j=i//2
            lift=ease(t-.061*j,2.85,3.56)
            b[k(i+22)]=T(side*(1.13+.19*(j%4)+.68*lift),-.28*(j%3),-1.94-.51*j)@Z(-side*(3+15*lift))@Y(i*19)
    elif n==9:
        spark=g@T(0,.144,0)
        b[k(0)]=g@T(0,.109,0)@Z(6*sin(t*9.1))@scale(1.,.85+.13*cos(t*13.)+.66*heave,1.)
        for j in range(7):
            v=(t*.27+.154*j)%1.
            b[k(j+1)]=T(.21,.072+v*.02,-3.2)@scale(1.31+v*3.14+after*.66,.01+sin(pi*v)*.87,1.31+v*3.14+after*.66)@T(0,-1.2,0)
    elif n==10:
        spark=b['head']@T(0,-.109,.23)
        b[k(0)]=T(0,2.24+.45*heave,-3.18)@Z(19*t)
        b[k(1)]=T(0,2.24+.45*heave,-3.18)@Z(-17*t-21*after)@scale(.87+.25*heave+.033*tail)
    elif n==11:
        b[k(0)]=T(0,1.23+.97*heave+.12*tail,-2.94)@Z(1.7*sin(t*.82)+3*tail)
    elif n==12:
        spark=g@T(0,-.547,0)
    elif n==13:
        spark=g@T(.177,.083,0)
        for j in range(24):
            wave=sin(2.74*t+j*3.26)
            b[k(j)]=T((j%8-3.5)*1.09-.38*sin(.7*t),.139+.081*wave,-1.72-1.17*(j//8)-after*.62)@Y(12*t+47*j)@Z(8*wave)
        for j in range(3):
            d=t-3.-.23*j
            b[k(31+j)]=T(.036,.055,.5)@scale(.01+max(d,0)*.99,max(.001,ease(d,.0,.25)-ease(d,1.58,2.29)),.01+max(d,0)*.99)
    elif n==14:
        spark=g@T(0,-.341,0)
        for i in range(16):
            side=1 if i%2 else -1
            shift=t-.17*(i//2)
            lit=ease(shift,2.29,3.08)
            b[k(i)]=T(side*(1.71+.1*(i%3)),2.39,-1.59-.71*(i//2))@Z(5*cos(shift*2+i)+12*spring(shift-3))@T(0,-.393,0)
            b[k(i+20)]=b[k(i)]@T(0,.232*lit,0)@scale(1-.74*lit,1-.964*lit,1-.74*lit)
    elif n==15:
        spark=g@T(0,.259,0)
        for i in range(12):
            b[k(i)]=T(.258,1.90,-3.)@Z(30*i+15*cue-t*2.)@T(.281*(1.-after),0,(1.-after)*.316*sin(i*3))
        b[k(19)]=along((g@T(0,-.163,0))[:3,3],(b[k(0)]@T(1.1,0,.163))[:3,3])
    elif n==16:
        spark=g@T(0,.203,0)
        for i in range(18):
            b[k(i)]=g@Y(40*i+20*t+20*(i//9))@T(0,.01,.041)@X(17+(i//9)*19+26*heave+3*cos(i+t*5.))
        for i in range(3):
            b[k(20+i)]=T(0,1.16+(.76+.35*i)*heave,-3.78)@scale(1.37+.48*heave-i*.31)
    elif n==17:
        spark=g@T(-.038,.068,0)
        for i in range(3):
            b[k(i)]=T(0,1.8,-2.99)@Z((-1)**i*(9*t+11*i+53*ease(t,1.6,4.2)))
    elif n==18:
        spark=g@T(0,-.317,0)
        gap=ease(t,2.92,5.14)
        for i in (0,1):
            s=i*2-1
            b[k(i)]=T(s*(.98+1.41*gap),1.74,-2.89)@Y(-s*(12+12*gap))@Z(-s*5*gap)
        b[k(2)]=T(0,1.71,-3.64)@scale(.025+gap*3.39,1.,1.)
    b['spark']=spark
