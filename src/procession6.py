"""Night crossings. Processional bridges between the courts and the city.

Distances are in metres; each road uses arc length as both a construction
coordinate and the clock for foot contact. +Z is forward on the local deck.
"""
from functools import lru_cache
from math import sin, cos, pi, tau, radians, degrees, atan, hypot
from random import Random
from bronze4 import np, X, Y, Z, T, scale

W = 'world'
INK, STONE, JADE, OX, GOLD = '1a1a22', '41404b', '33505a', '6c2620', 'bf8746'
# bridge family, radius, angular endpoints, pier heights, rise, bays, direction.
# A separate side gallery leaves axial machinery (pistons, blades, pillars) free.
ROADS = (
 ('arch',10.2,-65, 33,1.52,1.89,1.15,4, 1),
 ('silk',10.2, 69,-41,3.78,2.67,-1.17,5,-1),
 ('pine', 9.5,-71, 23,1.69,3.12,.43,5,-1),
 ('arch', 8.7, 49,-72,.27,.43,1.10,5,1),
 ('pine',10.35,-78,-13,3.87,1.77,.18,4,1),
 ('wall', 9.2, 22, 83,1.36,2.39,.00,4,-1),
 ('silk', 8.0,-75,-32,3.84,2.92,-.60,3,1),
 ('arch', 9.97,28, 80,2.34,2.03,1.33,3,-1),
 ('silk',10.82,-68, 44,3.58,4.83,-1.93,5,-1),
 ('wall', 8.6, 73,-58,1.60,1.71,.00,6,1),
 ('arch', 9.1, 12, 76,1.54,2.11,1.98,3,1),
 ('pine', 9.9,-79,-12,1.45,2.18,.34,4,-1),
 ('arch', 8.4,-62, 60,.43,.55,1.37,5,-1),
 ('pine', 9.27,71,-36,2.19,.62,.55,6,1),
 ('arch', 9.85,38,-67,1.4,2.56,1.71,4,-1),
 ('silk', 9.35,-72, 38,4.46,3.37,-1.81,5,1),
 ('pine', 8.4, 74,-19,1.32,1.27,.41,5,1),
 ('wall', 9.3,-76, 68,2.28,2.51,.21,7,-1),
)

@lru_cache(None)
def road(n):
    kind,r,a,b,h,j,rise,count,direction=ROADS[n-1]
    if a>b:
        a,b=b,a
        h,j=j,h
        direction*=-1
    length=r*radians(b-a)
    def frame(s,radial=0):
        u=s/length
        y=h+(j-h)*u+rise*4*u*(1-u)
        # local X points radially outward, local Z along the curved street
        return Y(-a-degrees(s/r))@T(0,y,-r-radial)@Y(90)
    def pitch(s):
        return degrees(atan((j-h+4*rise*(1-2*s/length))/length))
    return kind, length, count, direction, frame, pitch

def stonework(m,n):
    kind,L,count,_,frame,pitch=road(n)
    cold=n in (4,7,8,13,15)
    color=JADE if cold else STONE
    wood=kind in ('silk','pine')
    edge=OX if wood else color
    width=.54 if kind=='wall' else .42 if kind=='arch' else .34
    span=L/count
    def line(a,b,x,y,dy=0,steps=20):
        out=[]
        for u in np.linspace(0,1,steps+1):
            p=frame(a+u*(b-a),x)[:3,3]
            p[1]+=y+dy*4*u*(1-u)
            out.append(p)
        return out
    # Continuous fascia, cap and hand rails. All trim follows the deck slope.
    for side in (-1,1):
        x=side*width
        for y,w,r,c,mat in ((-.106,.058,.087,edge,.35),(.151,.014,.019,'9a6939',.67)):
            points=np.array([line(0,L,x+dx,y+dy,steps=count*7)
                             for dx,dy in ((-w,-r),(w,-r),(w,r),(-w,r),(-w,-r))])
            m.grid(W,points,c,mat)
        if kind=='wall':
            m.grid(W,[line(0,L,x,-.1,steps=count*7),line(0,L,x,.10,steps=count*7)],edge,.28)
    m.grid(W,[line(0,L,-width,0,steps=count*9),line(0,L,width,0,steps=count*9)],'553836' if wood else color,.24)
    if n in (2,3,8,9,14,15):
        for t in np.linspace(.15,L-.15,round(L/(.126 if wood else .31))):
            q=m.part(W,frame(t)@X(-pitch(t)))
            q.box(W,(0,.004,0),(width*1.94,.004,.009),INK,.32)
            for j in (-1,1):
                q.box(W,(j*width*.81,.008,0),(.027,.005,.023),GOLD,.73)
    for k in range(3*count+1):
        s=k*span/3
        q=m.part(W,frame(s))
        for side in (-1,1):
            x=width*side
            q.box(W,(x,.066,0),(.063,.214,.063),edge,.36)
            q.box(W,(x,.185,0),(.081,.034,.081),GOLD,.69)
            if kind=='wall' and k<3*count:
                q.box(W,(x,.106,span/6),(.091,.214,.39),color,.2)
    for k in range(count+1):
        s=k*span
        q=m.part(W,frame(s))
        if kind!='silk' or k in (0,count):
            for side in (-1,1):
                x=side*(width-.05)
                if wood:
                    q.rod(W,(x,-4.98,0),(x,-.045,0),.067,OX,.26,6)
                else:
                    q.box(W,(x,-3.51,0),(.21,6.93,.32),color,.25)
                q.box(W,(x,-.28,0),(.28,.137,.49),edge,.25)
            q.box(W,(0,-.23,0),(2*width+.37,.14,.30),edge,.36)
            q.box(W,(0,-.165,0),(2*width+.4,.048,.33),GOLD,.64)
        for side in (-1,1):
            x=side*width
            if kind=='silk':
                q.rod(W,(x,-.13,0),(x,.75,0),.024,OX,.29,6)
                q.box(W,(x,.73,0),(.077,.072,.078),GOLD,.74,(0,45,0))
            if k==count:
                continue
            if kind=='arch':
                upper=line(s,s+span,x,-.17,steps=13)
                lower=line(s,s+span,x,-1.48,1.16,steps=13)
                m.grid(W,[upper,lower],color,.24)
                m.tube(W,lower,.042,'956540',.63,5)
            if kind=='silk':
                m.tube(W,line(s,s+span,x,.722,-.23,steps=9),.016,'a73e20',.54,5)
                m.tube(W,line(s,s+span,x,-.11,-.21,steps=9),.034,'713128',.47,5)
            if kind=='pine':
                for sign in (-1,1):
                    v=frame(s+span*(.5+sign*.48),x)[:3,3]
                    u=frame(s+span*(.5-sign*.48),x)[:3,3]
                    m.rod(W,v-[0,1.26,0],u-[0,.19,0],.043,OX,.27,5)
    # Capped gatehouses at the abutments. Entry / exit remain hidden inside.
    for s in (0,L):
        q=m.part(W,frame(s))
        q.box(W,(0,-3.12,0),(1.26,6.24,1.05),color,.27)
        q.box(W,(0,-.14,0),(1.48,.19,1.22),edge,.25)
        q.box(W,(0,.45,0),(1.11,.90,.94),INK,.24)
        q.box(W,(0,.017,0),(1.31,.06,1.15),GOLD,.72)
        q.box(W,(0,.883,0),(1.34,.079,1.18),GOLD,.79)
        for side in (-1,1):
            for z in (-.32,.32):
                q.box(W,(side*.55,.46,z),(.13,.91,.084),OX,.25)
            for z in (-.16,0,.16):
                q.box(W,(side*.57,.511,z),(.06,.31,.104),'ed9950',1.14)
            for x in (-.35,.35):
                q.box(W,(x,.49,side*.48),(.104,.97,.102),OX,.26)
        for a in range(4):
            g=q.part(W,Y(90*a))
            u=np.linspace(-1,1,9)
            roof=np.array([np.stack([u*w,y+f*u**4,u*0+w],axis=1) for w,y,f in
                          ((.858,.91,.17),(.877,.96,.17),(.52,1.09,.037),(.031,1.37,0))])
            g.grid(W,roof,JADE if cold else INK,.33)
            g.tube(W,roof[:,-1],.022,GOLD,.74,5)
        q.rod(W,(0,1.31,0),(0,1.55,0),(.074,.009),GOLD,.77,7)

def bone(i,tag=''):
    return 'crossing6_'+str(i)+tag

def pilgrims(n):
    kind,L,count,direction,frame,pitch=road(n)
    total=min(17,int((L-2.75)/.61)+1)
    for i in range(total):
        # Enough road at both ends for a complete six-second travelling shot.
        s=.60+i*(L-2.77)/(total-1)
        if direction<0:s=L-s
        h=.89+.12*(1.+sin(i*8.41+n))
        role='chief' if i in (total-1,0) else 'lamp' if i%3==1 else 'soul'
        yield i,s,direction,h,role

def figures(m,n):
    cold=n in (4,7,8,13,15)
    rng=Random(6221+n)
    for i,s,direction,h,role in pilgrims(n):
        chief=role=='chief'
        fabric=rng.choice(('8d8886','938878','62747c','4e6265','8b705d'))
        if chief:fabric=OX if n not in (5,6,16) else JADE
        p=m.part(bone(i),T())
        p.loft(W,[(.077,.079,.069,0,-.009),(.105,.079,.066),
                  (.234,.054,.044),(.306,.071,.048),(.369,.083,.039),
                  (.396,.029,.027)],fabric,.14,8)
        p.loft(W,[(.239,.06,.05),(.259,.06,.05)],GOLD if chief else '3d3230',.48,8)
        if n in (2,3,8,9,14,15):
            p.loft(W,[(.133,.079,.073),(.147,.077,.071)],'884137',.28,18)
            for side in (-1,1):
                p.tube(W,[(side*.024,.393,.028),(-side*.027,.321,.052),(-side*.043,.267,.035)],.006,'cbbb96',.26,6)
            for j in range(16):
                v=p.part(W,Y(j*22.5))
                v.tube(W,[(0,.094,.076),(0,.143,.066),(.003,.218,.047)],.0024,'51403b',.21,4)
        p.ball(W,(0,.437,.009),(.041,.054,.043),'c79669',.1,seg=7,rings=4)
        p.loft(W,[(.417,.047,.039,0,-.009),(.463,.048,.048),
                  (.485,.033,.033),(.496,.005,.005)],INK,.17,7)
        if chief:
            p.loft(W,[(.479,.046,.04),(.555,.055,.042),(.566,.001,.001)],INK,.23,6)
            p.rod(W,(0,.54,0),(0,.548,0),.056,GOLD,.74,6)
        elif i%4==3 or n in (2,3,8,9,14,15):
            p.loft(W,[(.445,.117,.117),(.468,.105,.105),(.536,.004,.004)],'96714b',.23,18)
            p.ring(W,(0,.445,0),.117,.0038,'d59e53',.42,(90,0,0),20)
            for j in range(9):
                v=p.part(W,Y(j*40))
                v.rod(W,(0,.538,0),(0,.448,.117),.0022,OX,.37,4)
        else:p.ball(W,(0,.50,-.018),(.027,.029,.028),INK,.18,seg=6,rings=3)
        for side in (-1,1):
            p.rod(W,(.073*side,.348,0),(.094*side,.211,.052),(.029,.050),fabric,.18,6)
            leg=m.part(bone(i,'L' if side<0 else 'R'),T())
            leg.rod(W,(0,0,-.011),(0,.154,0),(.021,.026),INK,.17,5)
            leg.box(W,(0,.011,.008),(.044,.023,.088),INK,.26)
        if chief:
            p.rod(W,(.1,.044,.052),(.1,.825,.052),.009,GOLD,.74,5)
            p.rod(W,(.1,.815,.052),(.1,.92,.052),(.036,.001),GOLD,.77,5)
            p.rod(W,(.1,.787,.088),(.1,.787,-.145),.009,GOLD,.78,5)
            # Bifid pennant carried by the ushers.
            u,v=np.meshgrid(np.linspace(0,1,6),np.linspace(0,1,8))
            q=m.part(bone(i,'votive'),T())
            q.grid(W,np.stack([.025*np.sin(7*u+6*v),-.31*v+.06*v*abs(2*u-1),
                                -.185*u-.066*v],axis=-1),'af3821' if not cold else '356a76',.19)
            q.box(W,(0,-.093,-.10),(.022,.062,.064),GOLD,.71,(45,0,0))
        elif role=='lamp':
            p.rod(W,(.094,.22,.041),(.091,.257,.077),.024,'bc8855',.14,7)
            p.rod(W,(.09,.206,.052),(.104,.612,.148),.009,OX,.33,5)
            p.rod(W,(.104,.615,.148),(.104,.615,.261),.01,GOLD,.67,5)
            q=m.part(bone(i,'votive'),T())
            q.rod(W,(0,0,0),(0,-.062,0),.006,GOLD,.61,4)
            q.loft(W,[(-.201,.04,.04),(-.17,.065,.065),(-.093,.064,.064),(-.065,.045,.045)],
                   'ffb466' if not cold else 'ffce86',1.24,8)
            for y in (-.207,-.070):
                q.rod(W,(0,y,0),(0,y+.017,0),.049,OX,.43,7)
            for j in range(8):
                v=q.part(W,Y(45*j))
                v.tube(W,[(0,-.20,.044),(0,-.17,.067),(0,-.093,.067),(0,-.062,.049)],.0037,OX,.43,4)
            q.rod(W,(0,-.203,0),(0,-.294,0),(.009,.017),'af3c21',.24,4)

def build(m,n):
    stonework(m,n)
    figures(m,n)

def animate(n,t,b):
    kind,L,count,direction,frame,pitch=road(n)
    for i,s,d,h,role in pilgrims(n):
        # The left and right shoes alternate half cycles. During stance the
        # heel has zero world velocity; swing clears the sloping deck.
        speed=1.53/6
        s+=d*speed*t
        u=.069*sin(i*3.46+n)
        reach=.056*h
        stride=speed*t/(4.*reach)+i*.87
        phase=tau*stride
        yaw=Y(180 if d<0 else 0)
        rock=.012*abs(sin(phase))
        tilt=3.+2.*sin(phase+i)-.34*d*pitch(s)
        sway=2.9*sin(phase)
        body=frame(s,u)@yaw@T(0,rock,0)@X(tilt)@Z(sway)@scale(h)
        b[bone(i)]=body
        for j,tag in enumerate(('L','R')):
            f=(stride+.5*j)%1.
            if f<.5:
                along=reach*(1.-4.*f)
                height=0.
            else:
                k=2.*f-1.
                along=reach*(2*k-1.-.54*sin(tau*k))
                height=.037*sin(pi*k)**2*h
            where=s+d*along
            b[bone(i,tag)]=frame(where,u+d*(2*j-1)*.026*h)@yaw@T(0,height,0)@X(-d*pitch(where))@scale(h)
        if role=='lamp':
            b[bone(i,'votive')]=body@T(.104,.615,.261)@Z(-sway)@X(-tilt+17*sin(phase-.64))
        elif role=='chief':
            b[bone(i,'votive')]=body@T(.1,.783,.047)@Z(11*sin(t*4+i))@X(6*sin(3*t+i))
