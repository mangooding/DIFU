"""The eighteen horizons. All coordinates in metres, all silhouettes in geometry.

Local +Z faces the actor at the centre of each ring of buildings. A terrace
thus uses +X for its own right, independent of the camera position. Kinetic
architecture is keyed by absolute shot time, including on reverse seeks.
"""
from math import cos, sin, pi, tau, radians, exp
from random import Random
from bronze4 import np, T, X, Y, Z, scale, pigment

W = 'world'
INK, OX, GILT, RED, ASH = '20212a', '39615a', 'e7af63', '943326', '565262'
BRONZE, JADE, ICE, LAMP, EMBER = '855034', '629b86', '8accdf', 'ffb765', 'ff5324'

def key(i):
    return 'world5_' + str(i)

def place(angle, radius, height=0):
    return Y(-angle) @ T(0,height,-radius)

def row(count, offset=0):
    for i in range(count):
        yield i,offset + i*360/count

def lathe(m, profile, color, mat=.35, sides=24):
    m.loft(W,[(y,r,r) for y,r in profile],color,mat,sides)

def struts(m, centres, size, color, mat=.35):
    """Flat-shaded beams / tiny illuminated windows in a single mesh."""
    centres=np.asarray(centres).reshape(-1,1,3)
    if not len(centres):
        return
    p=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],
                [-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])*.5
    sides=np.array([[3,2,1,0],[4,5,6,7],[0,1,5,4],[3,7,6,2],[0,4,7,3],[1,2,6,5]])
    points=centres+p[sides.ravel()]*np.array(size).reshape(-1,1,3)
    faces=np.arange(6*len(centres))[:,None]*4+np.array([0,1,2,0,2,3])
    m.mesh(W,points,faces,color,mat)

def shrine(m, floors, wall, light, height=1):
    """A bracketed tower, four concave hip surfaces per eave."""
    for k in range(floors):
        y=k*1.6*height
        q=m.part(W,T(0,y,0)@scale(.92**k,height,.92**k))
        q.box(W,(0,.5,0),(2.15,1,2.15),wall,.24)
        q.box(W,(0,.1,0),(2.65,.22,2.65),INK,.4)
        q.box(W,(0,.92,0),(2.64,.12,2.64),BRONZE,.6)
        for i,a in row(4):
            b=q.part(W,Y(a))
            xs=np.linspace(-1,1,7)
            roof=np.array([np.stack([xs*w,h+up*xs**4,xs*0+w],1)
                    for w,h,up in ((1.8,.92,.32),(1.81,1.01,.32),(1.17,1.22,.09),
                                   (1.02 if k+1<floors else .09,1.64 if k+1<floors else 2.04,0))])
            b.grid(W,roof,'293840',.45)
            # Curved ridge with a raised horn.
            b.tube(W,[*roof[::-1,-1],(1.99,1.58,1.99)],[.058,.079,.074,.065,.015],BRONZE,.56,4)
            struts(b,[(x,.57,1.084) for x in (-.71,-.26,.26,.71)],(.23,.48,.045),light,1.3)
            struts(b,[(x,.58,1.14) for x in (-1.,0)],(.13,.87,.12),RED)
        if k+1==floors:
            lathe(q,[(1.89,.26),(2.2,.33),(2.33,.15),(2.5,.19),(3.21,.008)],GILT,.77,8)

def geography(m,n,rng):
    """Nested mountain watersheds. Vary cliff profiles, lighting and scale."""
    cold=n in (4,7,8,13,15)
    fire=n in (5,6,9,10,16,18)
    lichen=n in (3,11,12,14,17)
    base='426172' if cold else '614539' if fire else '3a5051' if lichen else '504352'
    stone='362c37' if fire else '272838'
    lamp='96edf4' if cold else 'ff9d54' if fire else 'ffcc8f'
    # Connected ridges, including the reverse angle. The irregular skyline
    # is lower above the axis of the backlit hero than over the side valleys.
    for z,(r,h) in enumerate(((111,55),(73,29),(48,15))):
        a=np.arange(240)*tau/240
        wave=lambda k:np.sin(k*a+rng.random()*tau)
        amp=np.clip(.60+.34*wave(6)+.17*wave(15)+.09*wave(25)+.16*wave(2),.17,1.2)
        if n in (1,4,10,13,15,17): amp*=.72
        if n in (7,8,11,16,18): amp*=1.4
        top=h*amp
        rad=r*(1+.043*wave(3)+.084*wave(13))
        pts=[]; colors=[]
        for f,k in ((0,-.11),(.48,-.06),(.58,-.03),(.81,-.01),(.98,.015),(1,.045),(.76,.09),(0,.13)):
            rr=rad+r*k+wave(30)*1.2
            y=-18+(top+18)*f+wave(41)*1.1
            pts.append(np.stack([rr*np.sin(a),y,-rr*np.cos(a)],1))
            gain=(.68+f*.41+.12*wave(62))[:,None]
            colors.append(gain*pigment(base if f>.8 else stone))
        m.grid(W,pts,np.vstack(colors),.14,True)
    # Jagged isolated massifs in front of the continuous ranges.
    for i,a in row(52,3*n):
        r=rng.uniform(30,59)
        h=rng.uniform(2,18)*(1.34 if n in (3,7,8,11,16) else .63)
        w=rng.uniform(2,6)
        q=m.part(W,place(a+rng.uniform(-3,3),r)@Y(rng.uniform(0,180)))
        dx=rng.uniform(-6,6)
        blade=n in (7,8,15,16)
        profile=[(-17,1.4),(-1,1.08),(.52*h,.8),(.90*h,.39 if blade else .83),
                 (h,.06 if blade else .65),(h+.08,.001)]
        q.loft(W,[(y,w*s,w*s*.67,dx*(y+17)/(h+17),0) for y,s in profile],
               '8aacbf' if n==8 else base,.29 if blade else .09,rng.randrange(5,10))
    # Terraces face inwards. Some realms have hives of multi-tier buildings,
    # others leave room for the machines with low, widely separated watchtowers.
    count={3:15,4:15,7:10,8:10,11:9,13:17,14:28,16:9,17:18,18:12}.get(n,12)
    for i,a in row(count,-4*n):
        r=rng.uniform(23,37)
        h=rng.uniform(-2,5) if n!=14 else (i%5)*1.8-3
        w=rng.uniform(1.1,2.1)
        q=m.part(W,place(a+rng.uniform(-3,3),r,h)@scale(w))
        q.box(W,(0,-9,0),(3.3,18,3.3),stone,.09)
        q.box(W,(0,-.18,0),(3.8,.34,3.8),base)
        shrine(q,1+(i%3==0)+(i%5==0),RED if i%3 else OX,lamp)
    # Distant lights recessed along galleries and tunnel mouths.
    for i,a in row(32,(n*8)%17):
        q=m.part(W,place(a,36+rng.uniform(-3,3),rng.uniform(-6,3)))
        q.box(W,(0,-8,0),(6.99,16,3.3),stone,.22)
        q.box(W,(0,.04,0),(7.12,.36,3.92),base,.17)
        struts(q,[(j*.67,-.77-k*1.84,1.675) for k in range(3) for j in range(-4,5)
                  if rng.random()>.37],(.28,.55,.09),lamp,1.48)

def bell(m):
    lathe(m,[(.13,1.06),(0,1.1),(.08,1.19),(.36,.99),(.67,.87),
             (1.72,.75),(1.94,.65),(2.06,.27),(2.06,.001)],OX,.74,20)
    for y,r in ((.12,1.17),(.57,.94),(1.62,.8),(1.9,.71)):
        lathe(m,[(y-.037,r-.01),(y,r+.025),(y+.037,r-.01)],GILT,.75,20)
    m.ring(W,(0,2.25,0),.23,.074,BRONZE,.76,seg=10)
    m.rod(W,(0,-.11,0),(0,.71,0),.095,BRONZE,.76,7)
    m.ball(W,(0,-.19,0),(.17,.23,.17),LAMP,1.62,seg=8,rings=4)
    for i,a in row(8):
        q=m.part(W,Y(a))
        q.box(W,(0,1.08,.84),(.17,.48,.074),BRONZE,.66,(-7,0,0))
        q.box(W,(0,1.08,.89),(.053,.27,.041),GILT,1.25,(-7,0,0))

def thread(m,p,q,dip,color=RED,rad=.033,mat=1.43):
    v=np.linspace(0,1,15)[:,None]
    line=np.array(p)+(np.array(q)-p)*v+4*v*(1-v)*np.array([0,-dip,0])
    m.tube(W,line,rad,color,mat,5)

def chimes(m,rng):
    for i,a in row(12,1):
        y=7+3.8*sin(i*2.12)
        s=1.53+.45*cos(i*2.4)
        q=m.part(W,place(a,14,y))
        q.rod(W,(0,0,0),(0,34,0),.073,BRONZE,.78,8)
        bell(m.part(key(i),scale(s)@T(0,-2.45,0)))
        for k in (-1,1):
            q.box(W,(k*3.28,-7,-1),(.69,44,.83),OX,.65)
            q.box(W,(k*3.28,4,-1),(1.19,.48,1.29),GILT,.69)
        q.box(W,(0,3.3,-1),(8.26,.97,.92),BRONZE,.4)
        for j in range(3):
            thread(q,(-4,4+j*.21,1),(4,3+j*.51,1),.31+j*.27,'ed402a',.027)
        thread(q,(-3.3,-7,.08),(3.3,-5,.08),1.6,'da4122')
    for i,a in row(20,-10):
        q=m.part(W,place(a,22,-2+4*cos(i*1.9))@scale(.96))
        bell(q)
        q.rod(W,(0,2.43,0),(0,30,0),.055,BRONZE,.74,5)

def shears(m,rng):
    for i,a in row(10,3):
        q=m.part(W,place(a,14))
        q.box(W,(0,-10,-.9),(2.1,19,2.4),INK,.18)
        q.box(W,(0,-.6,-.9),(3.6,.52,3.2),BRONZE,.6)
        q.rod(W,(0,.89,-2.47),(0,.89,1),.68,GILT,.77)
        for j in range(2):
            b=m.part(key(i*2+j),T(0,0,j*.39))
            b.loft(W,[(-5,.11,.11),(-3,.31,.16),(0,.41,.18),
                       (.99,.64,.21),(7,.5,.16,.46,0),(10,.018,.02,.05,0)],'9dacae',.87,6)
            b.ring(W,(0,-5.46,0),1.31,.25,BRONZE,.81,seg=24)
            b.ring(W,(0,-5.46,0),1.04,.061,GILT,.79,seg=20)
            b.tube(W,[(.32,.36,.15),(.83,6,.13),(.078,9.92,.011)],.048,'ffd27d',1.43,5)
        for k in range(13):
            thread(q,(-6,8-k*.92,.9),(6,-4+k*.74,1.9),rng.uniform(.3,3),
                   'f72316' if k%3 else 'ff944c',rng.uniform(.013,.048),1.89)

def grove(m,rng):
    def branch(b,base,v,r,g):
        u=np.array(v)
        end=base+u
        drift=lambda:np.array([rng.uniform(-1,1),rng.uniform(-.5,.5),rng.uniform(-.52,.52)])
        b.tube(W,[base,base+u*.27+drift()*r,base+u*.71+drift()*r,end],
                [r,r*.74,r*.52,r*.24 if g else .022],OX if g else BRONZE,.69,6)
        if g:
            for s in (-1,1):
                branch(b,end,u*.38+drift()*1.24+[s*(.55+g*.52),rng.uniform(-1.57,1.3),0],r*.56,g-1)
        else:
            if rng.random()>.57:
                h=rng.uniform(.95,4.15)
                b.rod(W,end,end-[0,h,0],.036,'dd3420',1.68,5)
                b.ball(W,end-[0,h,0],(.12,.19,.12),LAMP,1.55,seg=5,rings=3)
    for i,a in row(12,-8):
        q=m.part(W,place(a,rng.uniform(12.7,17.3),-7))
        branch(q,np.zeros(3),[rng.uniform(-2,2),rng.uniform(7,14),0],1.4,4)
        q.rod(W,(0,-10,0),(0,0,0),(2,1.4),INK,.49,8)
        bell(m.part(key(i),scale(.57)@T(0,-2.45,0)))
        q.rod(W,(2,11,1),(2,6+2*sin(i),1),.031,RED,1.47,5)

def mirrors(m,rng):
    for i,a in row(9,7):
        q=m.part(W,place(a,16))
        h=3.3+2.1*sin(2*i)
        for side in (-1,1):
            b=q.part(W,T(side*5.29,h,0))
            b.rod(W,(0,-22,0),(0,2,0),(.77,.36),OX,.74)
            lathe(b,[(1,.72),(1.51,.78),(1.98,.57),(2.37,.12)],GILT,.68)
            b.box(W,(-side*.52,0,0),(1.84,.48,.62),BRONZE,.65)
        b=m.part(key(i),T())
        b.rod(W,(0,0,-.4),(0,0,.01),4.16,'619796',.94,48)
        b.ring(W,(0,0,0),4.32,.34,BRONZE,.72,seg=48)
        for r in (3.93,4.62):
            b.ring(W,(0,0,.15),r,.047,'99edef',1.43,seg=48)
        for j,u in row(32):
            p=b.part(W,Z(u))
            p.box(W,(0,4.26,.34),(.14,.6,.19),GILT,.67)
            if j%4==0:
                p.box(W,(0,4.73,.35),(.63,.63,.18),OX,.56,(0,0,45))
                p.ball(W,(0,4.73,.49),(.17,.17,.08),LAMP,1.48,seg=7,rings=4)
        # Layered boss of the polished mirror.
        b.ball(W,(0,0,.037),(3.82,3.82,.22),'80b1b2',.95,seg=36,rings=8)
        b.ring(W,(0,0,.18),3.04,.033,GILT,.66,seg=36)

def steamers(m,rng):
    for i,a in row(11,-3):
        q=m.part(W,place(a,16))
        h=3+3.1*cos(1.73*i)
        for k in range(5):
            b=q.part(W,T(0,h-k*3.24,0))
            lathe(b,[(-3.3,3.31),(-3.1,3.96),(-.2,3.96),(0,3.77),(0,3.39),(-.71,3.39)],'996544',.23,24)
            for y in (-.38,-2.89):
                lathe(b,[(y-.16,3.99),(y,4.09),(y+.16,3.99)],BRONZE,.73,24)
            for j,z in row(12):
                p=b.part(W,Y(z))
                p.box(W,(0,-1.61,3.97),(.121,2.22,.1),'562923',.12)
                p.box(W,(.19,-1.59,3.97),(.082,1.21,.08),LAMP,1.52)
        b=m.part(key(i),T())
        lathe(b,[(0,3.99),(.31,4.14),(.54,3.82),(1.08,2.24),(1.18,.001)],'ad8257',.32,32)
        lathe(b,[(.13,4.15),(.3,4.18),(.39,4.11)],GILT,.58,32)
        b.ring(W,(0,1.37,0),.61,.12,OX,.52,seg=16)
        q.rod(W,(0,h-.23,0),(0,h-.12,0),3.43,LAMP,1.57,24)
        for k in range(-7,8):
            q.box(W,(k*.44,h-.09,0),(.27,.19,2*(3.44**2-(k*.44)**2)**.5),OX,.64)
    for k in (0,1):
        lathe(m,[(15+k*4,15),(15.42+k*4,15),(15.43+k*4,24)],'b77c48',.31,64)

def pillars(m,rng):
    for i,a in row(16,9):
        q=m.part(W,place(a,13+4*(i%2)))
        lathe(q,[(-16,2.33),(-5,2),(-4,2.23),(-3,1.72),(12,1.72),
                 (13,2.39),(13.71,2.34),(14.15,1.89),(14.4,.01)],'bf653a',.79,24)
        for y in (-3.6,-2.8,8,8.6,12.2,13.2):
            lathe(q,[(y-.2,1.77),(y,2.18),(y+.18,1.81)],OX,.78,24)
        for j,b in row(12):
            p=q.part(W,Y(b))
            p.box(W,(0,2.55,1.75),(.21,9.79,.107),'4d2122',.56)
            p.box(W,(0,2.55,1.81),(.061,9.03,.038),EMBER,2.03)
            p.box(W,(0,10.24,1.7),(.59,1.54,.27),GILT,.73)
        q.rod(W,(0,14.29,0),(0,25,0),(1.02,.019),GILT,.71,8)
        p=m.part(key(i),T())
        x=np.linspace(0,5.75*pi,59)
        p.tube(W,np.stack([1.93*np.cos(x),-2.64+.54*x,1.93*np.sin(x)],1),.126,LAMP,1.71,6)
        p.tube(W,np.stack([1.93*np.cos(x),-2.89+.54*x,1.93*np.sin(x)],1),.17,OX,.73,6)

def blades(m,rng):
    for rownum,(count,r) in enumerate(((15,13),(27,19),(42,26),(51,32))):
        for i,a in row(count,5.7*rownum):
            h=rng.uniform(5,12)+3.1*rownum
            q=m.part(W,place(a,r+rng.uniform(-1,1),-5)@Z(rng.uniform(-31,31))@Y(rng.uniform(-21,21)))
            # Faceted backs and a separate, very thin cutting edge.
            q.loft(W,[(-14,1.22,.32),(.36*h,1.34,.49),(.78*h,1.52,.41,.38,0),
                       (.88*h,.94,.29,1.1,0),(h,.01,.02,1.41,0)],'7e919f',.88,6)
            q.tube(W,[(-1.19,-9,0),(-1.31,.36*h,0),(-1.16,.78*h,0),(.18,.88*h,0),(1.41,h,0)],
                   [.14,.1,.082,.065,.014],'bce6ee',1.38,5)
            q.box(W,(0,-.6,0),(4.91,.53,.92),BRONZE,.79)
            q.box(W,(0,-.24,0),(3.16,.71,1.14),GILT,.61)
            if not rownum:
                q.tube(W,[(-.71,0,.33),(-.72,.51*h,.32),(-.09,.76*h,.31)],.06,GILT,.7,6)
    for i,a in row(12,4):
        q=m.part(key(i),T())
        q.rod(W,(0,-5.6,0),(0,0,0),(.87,.93),INK,.84,6)
        q.loft(W,[(0,1.21,.29),(6,1,.25),(7.4,.02,.01,.64,0)],'bdced4',.88,6)
        q.box(W,(0,0,0),(3.15,.37,.63),GILT,.65)

def glaciers(m,rng):
    for k in range(3):
        for i,a in row(32+17*k,3+5*k):
            h=rng.uniform(1.3,10)+k*4
            r=13+k*6+rng.uniform(-1,2)
            q=m.part(W,place(a,r)@Z(rng.uniform(-19,19)))
            if k==2 and i%2:
                q=q.part(W,T(0,22,0)@Z(180))
            cols=6
            p=[]; colors=[]
            theta=np.arange(cols)*tau/cols
            radii=np.array([rng.uniform(.91,1.15) for _ in theta])
            for y,w,x,c in ((-13,1.62,0,'213551'),(-1,1.43,0,'285578'),
                    (.71*h,1,0,'4c8caa'),(.94*h,.41,.46,'bcecff'),(h,.012,.71,'e0ffff')):
                p.append(np.stack([x+w*radii*np.cos(theta),0*theta+y,w*radii*np.sin(theta)],1))
                colors.extend([pigment(c)]*cols)
            q.grid(W,p,colors,.54,True)
            q.tube(W,[(0,-6,1.52),(0,-1,1.46),(.19,.69*h,.92),(.72,h,.02)],
                   [.11,.087,.06,.018],'7ffbff',1.66,5)
    for i,a in row(9,7):
        b=m.part(key(i),T())
        for j in range(22):
            t=j/21
            q=b.part(W,T(t*12-6,3.8*(2*t-1)**2,0)@Z(50*(2*t-1))@X(78*(j%2))@scale(1.44,.78,1))
            q.ring(W,(0,0,0),.316,.071,'405165',.67,seg=10)

def cauldrons(m,rng):
    for i,a in row(10,2):
        q=m.part(W,place(a,16,2.2*sin(i*2)))
        lathe(q,[(-16,1.2),(-4,1.21),(-3,2.7),(-2,3.62),(-.42,4.14),
                 (-.21,4.37),(0,4.21),(-.11,3.95),(-.34,3.94)],'482d25',.72,32)
        for y,r in ((-.3,4.36),(-1,4.03),(-3,2.79)):
            lathe(q,[(y-.09,r-.06),(y,r+.14),(y+.09,r)],GILT,.79,32)
        q.rod(W,(0,-.28,0),(0,-.21,0),4.02,'ff7c15',1.92,32)
        for k,b in row(12):
            p=q.part(W,Y(b))
            p.box(W,(0,-1.62,3.83),(.7,.7,.21),BRONZE,.58,(-17,0,45))
            p.box(W,(0,-1.62,3.97),(.38,.38,.13),EMBER,1.68,(-17,0,45))
            if k%3==1:
                p.ring(W,(0,.14,4.02),.92,.16,OX,.77,seg=14)
        for k in range(2):
            p=m.part(key(i*2+k),T())
            for j in range(24):
                u=rng.uniform(0,tau)
                r=rng.uniform(.51,3.36)
                s=rng.uniform(.05,.33)
                p.ball(W,(r*cos(u),rng.uniform(-2.1,4),r*sin(u)),(s,s*1.24,s),
                       LAMP if j%3 else GILT,1.65 if j%3 else .77,seg=6,rings=4)

def bullring(m,rng):
    for k in range(12):
        r=13.61+k*.82
        y=-3+k*.64
        lathe(m,[(y-.69,r),(y,r),(y,r+.86)],'62403a' if k%2 else '453334',.14,72)
        lathe(m,[(y-.19,r-.019),(y-.13,r-.019)],'e37e42',1.43,72)
    for i,a in row(10,5):
        q=m.part(W,place(a,18))
        q.box(W,(0,5.3,0),(11,.82,2.68),BRONZE,.67)
        q.box(W,(0,6,0),(12.6,.67,2.96),RED,.48)
        for side in (-1,1):
            b=q.part(W,T(side*3.66,0,0))
            b.box(W,(0,0,0),(1.61,13,1.85),OX,.62)
            struts(b,[(0,y,0) for y in (-.7,3.9,6.4)],(2.1,.49,2.22),GILT,.67)
            h=m.part(key(i*2+(side==1)),T())
            h.tube(W,[(0,0,0),(.8,1.1,.91),(1.6,2.3,1.8),(2,3.4,2),(1.93,4.33,2.3),(1.29,5.7,2.9)],
                   [1.3,1.14,.79,.47,.32,.016],'dbbf91',.4,14)
            for k in range(3):
                h.rod(W,(k*.21,k*.32,k*.24),(k*.21+.11,k*.32+.17,k*.24+.14),
                      1.39-k*.05,BRONZE,.79,16)
        q.box(W,(0,5.32,1.47),(1.93,1.93,.48),INK,.52,(0,0,45))
        q.ring(W,(0,5.36,1.8),.65,.11,EMBER,1.81,seg=16)

def steles(m,rng):
    for k in range(3):
        for i,a in row(16+k*9,4+k*6):
            w=1.35+rng.random()*.92
            h=4.7+5.1*k+rng.random()*6.43
            q=m.part(W,place(a,12.3+6*k+rng.random()*2,-4)@Z(rng.uniform(-7,7)))
            q.box(W,(0,h*.5-6,0),(w*2,h+12,w*1.15),'524e51',.22)
            q.box(W,(0,h+.27,0),(w*2.16,.54,w*1.31),'827567',.37)
            q.box(W,(0,h-.91,w*.58),(w*1.67,1.34,.09),OX,.52)
            q.box(W,(0,h*.5-1.23,w*.58),(w*1.53,h-1,.11),INK,.19)
            struts(q,[(s*w*.8,h*.5-1.27,w*.62) for s in (-1,1)],(.094,h-.81,.074),BRONZE,.6)
            # Traces of the sealed petitions, carved in relief down the face.
            pos=[];sz=[]
            for j in range(3):
                for s in range(10):
                    pos.append(((j-1)*w*.49+rng.uniform(-.11,.11),h-2.19-s*.54,w*.62+.03))
                    sz.append((rng.uniform(.17,.52),rng.uniform(.046,.21),.07))
            struts(q,pos,sz,GILT,1.36 if i%4==0 else .69)
    for i,a in row(15,2):
        b=m.part(key(i),T())
        b.box(W,(0,2,0),(5.51,4,5.74),'4e4a4a',.22)
        b.box(W,(0,.23,0),(5.71,.49,5.92),OX,.65)
        b.box(W,(0,-.04,0),(4.67,.26,4.81),LAMP,1.44)
        b.rod(W,(0,3,0),(0,26,0),.29,BRONZE,.81,8)

def mortar(m,rng):
    for i,a in row(12,-7):
        q=m.part(W,place(a,15))
        lathe(q,[(-16,2.31),(-4.1,2.3),(-3.1,3.43),(-.4,3.53),(0,3.46),(.11,2.94),
                 (-.22,2.84),(-2,1.43),(-2.1,.01)],'7e6355',.35,24)
        lathe(q,[(-.74,3.57),(-.24,3.57)],OX,.7,24)
        lathe(q,[(-1.28,3.57),(-1.17,3.57)],GILT,.74,24)
        q.rod(W,(0,-1.37,0),(0,-1.26,0),2.43,LAMP,1.72,24)
        b=m.part(key(i),T())
        lathe(b,[(0,.11),(.21,1.31),(.91,1.76),(3.44,1.64),(4.24,.81),(23,.8)],'9a5632',.29,28)
        for y in (.89,2.99,3.53):
            lathe(b,[(y-.13,1.74),(y,1.91),(y+.16,1.74)],GILT,.74,24)
        for j,d in row(12):
            b.part(W,Y(d)).box(W,(0,1.98,1.72),(.33,1.72,.13),OX,.64)
        q.box(W,(0,11.8,0),(8.38,.44,2.78),BRONZE,.6)
        p=m.part(key(12+i),T())
        for j in range(38):
            x=rng.uniform(0,tau);r=rng.uniform(1.78,3.5)
            p.ball(W,(r*cos(x),rng.uniform(-2,.44),r*sin(x)),(.107,.26,.071),
                   'ffdb93',1.56,(x*80,x*53,x*21),5,3)

def flotilla(m,rng):
    for i,a in row(28,1):
        r=17+6*(i%2)
        q=m.part(W,place(a,r))
        q.rod(W,(0,-15,0),(0,5.7,0),(.63,.26),OX,.68,9)
        lathe(q,[(3.6,.46),(4.1,1.29),(4.4,1.28),(4.49,.71),(5.6,.71),(5.81,1.23),(6.47,.07)],BRONZE,.69,10)
        struts(q,[(x,5.01,.67) for x in (-.31,.0,.31)],(.19,.88,.19),'ff321e',1.91)
        thread(q,(0,4.1,0),(4,1.6,.17),.62,'c62d23',.049)
    for i,a in row(96,3):
        k=i%5
        b=m.part(key(k),place(a,11+k*3.44,-1.32+.44*sin(i*2))@Z(8*cos(i*1.2))@scale(rng.uniform(.61,1.53)))
        # Folded gold procession vessels, closed faceted hulls with jade keels.
        for d in (-1,1):
            b.grid(W,[[(-.82,0,0),(0,0,0),(.82,0,0)],
                      [(-1.54,.91,0),(0,.31,d*.72),(1.54,.91,0)],
                      [(-1.45,.84,0),(0,.24,d*.61),(1.45,.84,0)],
                      [(-.66,.14,0),(0,.14,0),(.66,.14,0)]],GILT,.71)
            b.tri(W,(-.71,.14,d*.24),(0,1.16,0),(.71,.14,d*.24),LAMP,1.5)
        b.box(W,(0,-.026,0),(1.44,.132,.18),OX,.66)
    for i,a in row(6):
        q=m.part(key(5+i),T())
        for j in (0,1,2):
            q.ring(W,(0,-1.4+j*.32,0),11+j*1.08,.047,'fb3423',1.93,(8+j*2,0,0),seg=72)

def district(m,rng):
    # Smaller roofs shelter the markets between larger gate towers.
    for i,a in row(17,5):
        y=1.08+1.25*sin(i*2.4)
        q=m.part(W,place(a,15.4,y)@scale(1.43))
        q.box(W,(0,-7,0),(3.17,14,3.72),'594041',.18)
        q.box(W,(0,-.09,0),(3.77,.17,4.05),BRONZE,.37)
        shrine(q,1+i%3,RED,'ff8a49',1.18)
        b=m.part(key(i),T())
        b.rod(W,(0,0,0),(0,-1.89,0),.034,BRONZE,.41,5)
        lathe(b,[(-2.71,.17),(-2.49,.39),(-2.31,.45),(-1.81,.43),(-1.61,.31),(-1.53,.16)],'ff431d',1.93,12)
        for h in (-2.74,-1.54):
            b.rod(W,(0,h,0),(0,h+.12,0),.29,GILT,.65,10)
        b.tube(W,[(0,-2.71,0),(.12,-3.14,0),(.07,-3.44,.06)],[.021,.082,.047],RED,.16,6)
        thread(q,(-2,1.07,1.79),(2,.87,1.79),.47,'ed552c')
    for i,a in row(8,-3):
        q=m.part(W,place(a,11,2.3*sin(i*2)))
        for s in (-1,1):
            q.rod(W,(s*3,-17,0),(s*3,2.7,0),.24,RED,.23,8)
            q.box(W,(s*3,2.13,0),(1.47,.35,1.45),GILT,.59)
        q.box(W,(0,2.5,0),(8.9,.38,.67),BRONZE,.56)
        for j in range(-5,6):
            ix=j*.79
            h=.26+.04*j*j
            q.rod(W,(ix,h,0),(ix,2.32,0),.022,BRONZE,.27,4)
            q.ball(W,(ix,h,0),(.219,.36,.219),'fa4b21',1.76,seg=8,rings=5)

def jade(m,rng):
    for i,a in row(10,-2):
        h=2.76+1.85*cos(1.72*i)
        q=m.part(W,place(a,16,h))
        q.box(W,(0,-10,0),(1.93,13,2.1),OX,.61)
        for s in (-1,1):
            q.rod(W,(s*4,2,0),(s*4,26,0),.066,GILT,.71,5)
            q.ring(W,(s*4,1,0),.57,.078,GILT,.72,seg=16)
        b=m.part(key(i),T())
        b.ring(W,(0,0,0),3.51,.84,JADE,.51,seg=60)
        for r in (2.68,4.34):
            b.ring(W,(0,0,0),r,.091,'f4cd7a',1.41,seg=48)
        for j,v in row(16):
            p=b.part(W,Z(v))
            p.box(W,(0,3.48,.817),(.38,.38,.1),'b6dfbd',.57,(0,0,45))
            if j%2==0:
                p.tube(W,[(0,2.65,.17),(-.26,3,.69),(.16,3.23,.84),(.21,3.76,.82),
                          (-.07,4.16,.57),(-.41,4.32,.28)],.066,LAMP,1.84,5)
                p.rod(W,(0,2.74,0),(0,.87,0),(.29,.02),GILT,.73,8)
        b.ball(W,(0,0,0),(.73,.73,.73),'90ebbd',1.38,seg=12,rings=8)

def furnace(m,rng):
    for k in range(2):
        for i,a in row(8+k*5,14*k+7):
            h=rng.uniform(7,22)+k*4
            q=m.part(W,place(a,23+k*14,-2))
            lathe(q,[(-17,9),(.04,8.9),(.35*h,5.3),(.84*h,3.32),(h,2.19),(.9*h,1.8)],'482f2d',.29,18)
            lathe(q,[(h*.95,2.43),(h,2.24),(h,.001)],'ff3c0c',2.21,18)
            for j,d in row(9):
                b=q.part(W,Y(d))
                b.tube(W,[(0,h,2.17),(0,h*.82,3.53),(.61,h*.57,4.31),
                          (-.32,h*.35,5.44),(-.63,.21,8.94),(-.62,-8,9)],
                       [.33,.16,.21,.26,.43,.54],EMBER,1.89,5)
    for i,a in row(61,2):
        q=m.part(W,place(a,rng.uniform(11.1,16)))
        h=rng.uniform(-4,5.19)
        lathe(q,[(-17,1.36),(h-.38,1.31),(h,.99),(h,.01)],'322b32',.39,6)
        lathe(q,[(h-.55,1.34),(h-.38,1.33)],'fe430e',1.96,6)
    for i,a in row(12,7):
        b=m.part(key(i),T())
        for j in range(33):
            r=rng.uniform(.049,.36)
            b.ball(W,(rng.uniform(-4,4),rng.uniform(-8,11),rng.uniform(-2,2)),(r,r*1.6,r),
                   EMBER if j%4 else LAMP,2.04,seg=5,rings=3)

def mills(m,rng):
    for i,a in row(9,6):
        h=1.33+2.1*sin(1.91*i)
        q=m.part(W,place(a,16,h))
        lathe(q,[(-18,2.18),(-4.33,2.19),(-3,4.92),(-.26,4.97),(-.18,.01)],'71645b',.28,32)
        q.rod(W,(0,-.26,0),(0,0,0),4.81,LAMP,1.57,32)
        b=m.part(key(i),T())
        lathe(b,[(0,.1),(0,4.98),(2.64,4.98),(2.96,4.52),(2.96,.1)],'8c8173',.28,40)
        for y in (.21,2.39):
            lathe(b,[(y-.12,5),(y+.12,5)],OX,.7,40)
        for j,d in row(32):
            p=b.part(W,Y(d))
            p.box(W,(0,1.32,5.01),(.28,1.93,.12),BRONZE,.38,(0,0,18))
            p.box(W,(0,2.94,2.64),(.21,.16,3.71),INK,.41,(0,7,0))
        b.box(W,(0,3.75,0),(12,1.27,1.17),BRONZE,.53)
        b.rod(W,(0,2,0),(0,12,0),.62,OX,.68,12)
        q.box(W,(0,11.54,0),(12.1,1.19,1.31),BRONZE,.4)
    for k in range(3):
        for i,a in row(156,k*120):
            q=m.part(W,place(a,9.64,-6+.095*i))
            q.box(W,(0,0,0),(1.91,.18,.417),'8b7d64',.23)
            q.box(W,(0,.01,.18),(1.92,.22,.061),GILT,.63)
            if i%3==0:
                q.rod(W,(0,0,.84),(0,1.29,.84),.08,OX,.74,6)
                q.ball(W,(0,1.31,.84),(.11,.13,.11),LAMP,1.42,seg=5,rings=3)

def archives(m,rng):
    # Gates of split bamboo slips. Rising saw teeth follow the opening halves.
    for i,a in row(12,0):
        for s in (-1,1):
            b=m.part(key(i*2+(s==1)),T())
            b.box(W,(0,0,-1),(3.81,28,2.38),'533333',.41)
            for j in range(8):
                x=(j-3.5)*.47
                h=12+1.46*cos(i*1.77+j*.53)
                b.box(W,(x,h-14,.22),(.43,28,.41),'8d5433' if j%2 else 'ae7542',.42)
                b.box(W,(x,h-1,.46),(.26,1.47,.097),GILT,.7)
                struts(b,[(x,h-2.23-z*.62,.46) for z in range(21) if rng.random()>.21],
                       (.19,.31,.11),LAMP if j%3 else RED,1.4 if j%3 else .32)
            struts(b,[(0,y,.56) for y in (-8,-2,4,9)],(4.13,.34,.28),OX,.62)
            b.box(W,(-s*1.96,0,.53),(.23,27,.58),'b7c4be',.88)
            for k in range(27):
                b.loft(W,[(k-14,.116,.21,-s*1.98,.53),(k-13.5,.33,.172,-s*2.17,.53),
                          (k-13.49,.01,.03,-s*2.45,.53)],'d2d7c6',.84,5)
        q=m.part(W,place(a,21))
        q.box(W,(0,7,0),(1.8,44,.51),'f3c985',1.62)
        q.rod(W,(0,-14,0),(0,21,0),.48,LAMP,1.79,8)

LANDSCAPES=(chimes,shears,grove,mirrors,steamers,pillars,blades,glaciers,
            cauldrons,bullring,steles,mortar,flotilla,district,jade,furnace,mills,archives)

def build(m,n):
    if not 1<=n<=18:
        raise ValueError(n)
    rng=Random(n+50171)
    geography(m,n,rng)
    LANDSCAPES[n-1](m,rng)

def animate(n,t,b):
    """Pendulums, shafts, counterweights and floodgates. t is shot-local."""
    hit=lambda at:exp(-((t-at)/.51)**2)
    wave=hit(3)
    if n==1:
        for i,a in row(12,1):
            b[key(i)]=place(a,14,7+3.8*sin(i*2.12))@Z((13+19*wave)*sin(3.3*t+.7*i))
    elif n==2:
        for i,a in row(10,3):
            for j in (0,1):
                b[key(i*2+j)]=place(a,14,.89)@Z((1-2*j)*(20-17*hit(3+.048*i)+3*sin(2*t+i)))
    elif n==3:
        for i,a in row(12,-8):
            pulse=hit(1.5)+wave
            b[key(i)]=place(a,15,-1+2*sin(i))@T(2,0,1)@Z((14+23*pulse)*sin(4*t+i))
    elif n==4:
        for i,a in row(9,7):
            b[key(i)]=place(a,16,3.3+2.1*sin(2*i))@X(21*sin(1.23*t+i*.89)+12*wave)
    elif n==5:
        for i,a in row(11,-3):
            h=3+3.1*cos(1.73*i)
            b[key(i)]=place(a,16,h+.12+2.21*hit(2.87+.062*i)+.24*sin(t*2+i)**2)@Y(t*9)
    elif n==6:
        for i,a in row(16,9):
            b[key(i)]=place(a,13+4*(i%2))@Y((1-2*(i%2))*(t*33+36*wave))
    elif n==7:
        for i,a in row(12,4):
            b[key(i)]=place(a,10.7,-3+2.63*hit(2.7+i*.09)+1.4*sin(i+t))@Z(14*sin(1.3*t+i))
    elif n==8:
        for i,a in row(9,7):
            b[key(i)]=place(a,12,1.63+1.45*sin(i*2)+.34*sin(1.5*t+i))@X(14*sin(t+i))
    elif n==9:
        for i,a in row(10,2):
            for k in range(2):
                v=sin(t*2.03+i+k*pi*.5)**2
                b[key(i*2+k)]=place(a,16,2.2*sin(i*2)-1.2+(2.1+2*wave)*v)@Y(t*(1-2*k)*19)
    elif n==10:
        for i,a in row(10,5):
            for side in (-1,1):
                b[key(i*2+(side==1))]=place(a,18,6.48)@T(side*3.66,0,0)@scale(-side,1,1)@Z(-17+21*wave+4*sin(t+i))
    elif n==11:
        for i,a in row(15,2):
            b[key(i)]=place(a,14,8+1.77*sin(t+i)-6*hit(3+.05*i))
    elif n==12:
        for i,a in row(12,-7):
            strike=hit(1.5+.02*i)+hit(4.5+.02*i)
            b[key(i)]=place(a,15,4.89-6.03*strike+.69*sin(t+i)*(1-strike))
            b[key(12+i)]=place(a,15,-1+4*(hit(1.93+.02*i)+hit(4.93+.02*i)))@Y(t*21)
    elif n==13:
        for k in range(5):
            b[key(k)]=Y(t*(9-1.4*k))@T(0,.21*sin(t*2.4+k),0)
        for k in range(6):
            b[key(k+5)]=Y(k*60+14*t)@X(3.4*sin(t+k))@scale(1+k*.096,1,1+k*.096)
    elif n==14:
        for i,a in row(17,5):
            b[key(i)]=place(a,15.4,1.08+1.25*sin(i*2.4))@T(0,1.48,2.67)@Z(13*sin(t*2.1+i))@X(5*sin(t+i))
    elif n==15:
        for i,a in row(10,-2):
            b[key(i)]=place(a,16,2.76+1.85*cos(1.72*i))@Z((1-2*(i%2))*(13*t+17*wave))
    elif n==16:
        for i,a in row(12,7):
            b[key(i)]=place(a,17,-4+14*sin(t*.91+i)**2+5*wave)@Z(13*sin(1.32*t+i))
    elif n==17:
        for i,a in row(9,6):
            b[key(i)]=place(a,16,1.33+2.1*sin(1.91*i))@Y((1-2*(i%2))*t*38)
    elif n==18:
        u=min(1.,max(0.,(t-2.45)/2.91))
        for i,a in row(12):
            for s in (-1,1):
                b[key(i*2+(s==1))]=place(a,16)@T(s*(2.27+3.47*u*u*(3-2*u)),.48*s*sin(7*t+i),0)@Y(s*48*u*u)
