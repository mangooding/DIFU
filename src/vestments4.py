"""Carved vestments and articulated bodies for the eighteen keepers.

All measurements in metres. The pattern is cut around a circular loom. The
same analytical surface is used to place hems, embroidery, and raised metal
inlays, including on the back of a turning figure. Each piece is generated
once in its own bone frame.
"""
from math import sin, cos, pi, exp
from bronze4 import T, X, Y, Z, scale, R
import numpy as np

# Robe, lining, contrasting silk, chased metal, stone, proportions and insignia.
CUTS = {
    1: ('49251e','231619','9b2b1c','e3ad64','d53220',.91,'wind'),
    2: ('271823','6e1620','c03030','f4b95e','ec3930',.87,'peony'),
    3: ('484044','2c2526','87342a','c19456','ca3427',1.10,'root'),
    4: ('e7debd','7d9b9a','c7d6c5','ce9d53','52d9c6',.90,'mirror'),
    5: ('665040','322328','a4825c','c79a5c','73978a',.89,'reed'),
    6: ('482720','1f1a1a','9e4125','de8b40','ff6620',.95,'bronze'),
    7: ('283040','180f15','98272b','d4b181','a0cdeb',1.11,'blade'),
    8: ('18212f','101218','324961','b2c9cc','65e8ff',1.08,'ice'),
    9: ('5e4031','21181b','98562c','c69955','f6bf47',.81,'grain'),
    10:('681f15','31201d','be4523','eba144','ee5132',1.23,'horn'),
    11:('4d5553','252425','83786a','a89875','89a67d',1.16,'stone'),
    12:('752d25','2e1f28','bd7236','ffd272','dfa12d',1.12,'seed'),
    13:('15343b','142629','3b8370','cbb274','58dcb9',.86,'wave'),
    14:('a7291d','4f1716','ce5328','ffcb63','eed487',1.13,'sun'),
    15:('294b46','152e33','739b7f','ecc87c','9af1ca',.87,'jade'),
    16:('831b1b','3e1415','d9411c','ffb337','ff7728',.95,'lotus'),
    17:('736350','302727','aa906a','d2ac61','a78955',.93,'coin'),
    18:('29232b','511d26','a32e1b','efbc6b','f1e1bc',1.03,'wing')
}

# Mantle and sleeve patterns; materials are shared with the separately sculpted heads.
FLESH = ('c88766 edbda2 725450 dfceb1 b9875d bb663a 876e5f 596271 c49059 '
         '583526 818475 5b6264 a8beb4 b56c4b bdc5a7 c24b33 b78059 c7966e').split()
GUARDS={3,6,7,10,11,12,16}
LADIES={2,6,13,15,16}
COURT={4,8,14,18}
HOLD=('','R','LR','R','LR','','L','LR','','LR','','LR','','L','R','','R','LR')
TAU=2*pi

def span(a,b,num):
    return [a+(b-a)*j/(num-1) for j in range(num)]

def blend(c1,c2,x):
    return ''.join(f'{round(a*(1.-x)+b*x):02x}' for a,b in zip(bytes.fromhex(c1),bytes.fromhex(c2)))

def trace(m,b,pts,r,c,mat=.58,closed=False):
    m.tube(b,pts,r,c,mat,seg=5,closed=closed)

def shape(m,b,levels,c,mat=0.,w=1.,fold=.004,flutes=10,seg=48,slant=0.):
    """Revolved cloth. Return a drafting point for trimming the same fold."""
    def at(y,a,d=0.):
        for lo,hi in zip(levels,levels[1:]):
            if lo[0]<=y<=hi[0]:break
        u=max(0.,min(1.,(y-lo[0])/(hi[0]-lo[0])))
        def interp(i,default=0.):
            return (lo[i] if i<len(lo) else default)*(1.-u)+(hi[i] if i<len(hi) else default)*u
        x=interp(1)*w
        z=interp(2)*w
        off=interp(3)
        t=a*flutes+slant*y+.49*sin(3*a-y*4)
        bump=fold*(sin(t)+.38*sin(t*2.+1.3)+.31*cos(a*3-y*5))
        return ((x+d+bump)*sin(a),y,(z+d+bump)*cos(a)+off)
    grid=[[at(row[0],TAU*j/seg) for j in range(seg)] for row in levels]
    m.grid(b,grid,c,mat,wrap=True)
    return at

def border(m,b,at,y,h,col,mat=.15,d=.004,seg=48):
    m.grid(b,[[at(y+v,TAU*j/seg,d) for j in range(seg)] for v in (-h/2,h/2)],col,mat,wrap=True)

def seam(m,b,at,y,r,col,mat=.57,d=.006,seg=48):
    trace(m,b,[at(y,TAU*j/seg,d) for j in range(seg)],r,col,mat,True)

def embroidery(m,b,at,y,h,k,col,mat=.51):
    pts=[]
    for j in range(8*k):
        a=TAU*j/(k*8)
        pts.append(at(y+h*(1.-2.*abs(sin(k*a*.5))),a,.007))
    trace(m,b,pts,.0024,col,mat,True)

def jade(m,b,p,r,c,met=.21,rot=(0,0,0)):
    m.ball(b,p,r,c,met,rot=rot,seg=8,rings=5)

def bevel(m,b,base,top,halfwidth,col,met=.28):
    p=np.asarray(base); q=np.asarray(top)
    v=q-p
    tangent=np.array((-v[1],v[0],0.))
    tangent*=halfwidth/max(np.linalg.norm(tangent),.001)
    cross=(.67*p+.33*q)
    crest=cross+np.array((0.,0.,halfwidth*.63))
    m.mesh(b,[p,cross+tangent,q,cross-tangent,crest],
           [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],col,met)

def seal(m,b,center,size,style,gold,inset,stone,rot=(0,0,0),simple=False):
    """Raised emblems are modelled on both the breast and reverse of the robe."""
    local=m.part(b,T(*center)@R(*rot)@scale(size,size,size))
    jade(local,b,(0.,0.,-.085),(.99,1.,.24),inset,.42)
    for rad,wire in ((1.,.041),(.865,.018)):
        local.ring(b,(0,0,.002),rad,wire,gold,.69,seg=24)
    def cord(points,r=.027,shade=gold):
        trace(local,b,[(x,y,.178-.13*(x*x+y*y)) for x,y in points],r,shade)
    if style in ('horn','root','seed','blade','stone','bronze') and not simple:
        # Abstract taotie with mirrored brows, teeth, and flared cheek pieces.
        for s in (-1,1):
            cord([(.06*s,.19),(.28*s,.56),(.62*s,.52),(.73*s,.74)],.063)
            jade(local,b,(s*.344,.1,.163),(.242,.186,.106),gold,.74)
            jade(local,b,(s*.322,.112,.246),(.116,.112,.053),stone,.33)
            cord([(.12*s,-.23),(.32*s,-.21),(.65*s,-.02),(.72*s,-.23),(.52*s,-.46),(.18*s,-.44)],.04)
            bevel(local,b,(s*.29,-.46,.158),(s*.19,-.76,.11),.092,gold,.51)
        jade(local,b,(0.,-.11,.181),(.13,.33,.11),gold,.65)
    elif style in ('coin','jade','reed','ice') and not simple:
        for i in range(4):
            path=[]
            for x,y in ((.08,.7),(.42,.7),(.42,-.36),(.05,-.36),(.05,-.51),(.56,-.51)):
                a=i*pi/2;path.append((x*cos(a)-y*sin(a),y*cos(a)+x*sin(a)))
            cord(path,.037)
        jade(local,b,(0.,0.,.17),(.188,.188,.12),stone,.4)
    elif style in ('mirror','wind','wave','wing','sun') and not simple:
        for i in range(3):
            a=i*TAU/3
            motif=[]
            for f in span(0.,1.,19):
                x=.368+(.53-.43*f)*cos(6.*f+.31)
                y=(.58-.41*f)*sin(6.*f+.31)
                motif.append((x*cos(a)-y*sin(a),x*sin(a)+y*cos(a)))
            cord(motif,.04)
        jade(local,b,(0.,0.,.185),(.165,.165,.1),stone,.4)
    else:
        petals=5 if style in ('peony','reed','grain') else 8
        for angle in (TAU*i/petals for i in range(petals)):
            bevel(local,b,(.182*sin(angle),.182*cos(angle),.154),(.832*sin(angle),.832*cos(angle),.1),.133,gold,.64)
        jade(local,b,(0.,0.,.186),(.204,.204,.16),stone,.36)

def lapel(m,b,at,s,upper,hue,trim):
    # Layered rightward closure. Distances are measured along the body surface.
    strip=[]
    yr=.455
    for j in range(19):
        f=j/18.
        y=yr-.466*f
        a=s*(.55-1.73*f+.13*sin(pi*f))
        strip.append([at(y,a+da,.010+upper*.009+dx) for da,dx in ((-.137,0.),(0.,.003),(.137,0.))])
    m.grid(b,strip,hue,.083)
    for i in (0,2):
        trace(m,b,[p[i] for p in strip],.0037,trim)

def torso(m,n):
    c,d,k,g,j,w,style=CUTS[n]
    b='chest'
    skin=FLESH[n-1]
    m.loft(b,[(.34,.088,.078),(.43,.08,.079),(.493,.065,.064),(.57,.073,.074),(.64,.065,.067)],skin,.016)
    # Continues under the belt to hide the gap when the wearer twists or bows.
    waist=.155 if n in LADIES else .176
    chest=.194 if n in LADIES else .208
    body=shape(m,b,[(-.119,.131,.105),(-.065,.18,.148),(-.014,waist,.138),(.033,waist,.134),
                   (.10,waist+.012,.145),(.175,chest-.012,.143),
                   (.24,chest,.159,.008),(.31,chest+.008,.155,.004),
                   (.364,.241,.127),(.381,.234,.12),(.408,.194,.106),
                   (.439,.137,.095),(.465,.077,.077),(.473,.061,.057)],
                   c,.083,w=w,fold=.0034,slant=5.)
    m.ball('hips',(0,.105,0),(.201*w,.157,.155*w),d,.05)
    # Stand collar with two gilded edges.
    collar=shape(m,b,[(.389,.149,.114),(.422,.124,.103),(.466,.095,.089),
                  (.48,.084,.082),(.481,.070,.068)],d,.1,fold=.0015,seg=32)
    seam(m,b,collar,.473,.004,g)
    seam(m,b,collar,.459,.003,k,.14)
    lapel(m,b,body,-1,0,k,g)
    lapel(m,b,body,1,1,d if n not in COURT else k,g)
    if n in GUARDS:
        # Tiered breastplate with flared lower edges.
        plate=shape(m,b,[(.056,.198,.163),(.061,.204,.174),(.102,.206,.164),
                      (.154,.215,.175),(.235,.233,.191,.008),(.315,.228,.178),
                      (.354,.231,.162),(.369,.224,.15),(.38,.214,.131)],
                      blend(d,g,.28),.63,w=w,fold=.0022,flutes=16,seg=48)
        for y in (.063,.138,.358):
            seam(m,b,plate,y,.005,g,.68)
        border(m,b,plate,.10,.053,d,.45)
        embroidery(m,b,plate,.105,.017,18,g)
        # Gilt chevrons catch a narrow moving light in profile.
        for side in (-1,1):
            for y in (.185,.23,.275):
                trace(m,b,[plate(y+.038*f,side*(.457+.77*f),.008) for f in span(0.,1.,9)],.0039,g)
        seal(m,b,(0,.241,.190*w+.011),.109,style,g,d,j)
    elif n in (2,4,8,13,14,15,18):
        # A thin braided cord and pectoral, set above crossing fronts.
        trace(m,b,[body(.31+.096*abs(sin(a))**1.8,a,.026) for a in span(-1.3,1.3,32)],.004,g)
        seal(m,b,(0,.237,.163*w+.027),.072 if n in (2,13,15) else .088,style,g,d,j)
    else:
        for i in range(17):
            a=-1.51+3.02*i/16
            p=body(.232+.173*abs(sin(a)),a,.022)
            jade(m,b,p,.012 if n!=9 else .014,g if i%3==0 else k,.32)
    # An embossed back seal pinned between the shoulder blades.
    rear=.19 if n in GUARDS else .154
    seal(m,b,(0,.24,-rear*w-.009),.116 if n not in LADIES else .10,style,g,d,j,rot=(0,180,0))
    # Three facing bandolier fastenings and the projecting jade belt hook.
    m.loft(b,[(-.052,.199*w,.168*w),(-.046,.206*w,.176*w),(.028,.206*w,.176*w),
              (.061,.2*w,.173*w),(.066,.185*w,.15*w)],d,.31,seg=40)
    for y in (-.038,.043):
        trace(m,b,[(.206*w*sin(a),y,.177*w*cos(a)) for a in span(0,TAU,37)[:-1]],.005,g,.62,True)
    for i in range(12):
        a=i*TAU/12
        m.box(b,(.206*w*sin(a),.002,.178*w*cos(a)),(.05*w,.046,.014),k if i%3 else g,.42,rot=(0,30*i,0))
        jade(m,b,(.215*w*sin(a),.002,.187*w*cos(a)),.009,g,.67)
    seal(m,b,(0,.009,.19*w),.058,style,g,d,j,simple=True)

def skirt(m,n):
    c,d,k,g,j,w,style=CUTS[n]
    soldier=n in GUARDS
    # Open front with weighted selvages. A train clears the floor on bent knees.
    deep=.82 if not soldier else .626
    if n in (4,8,13,14,18):deep=.887
    if n in (5,9,17):deep=.739
    for side,s in (('L',-1),('R',1)):
        b='hem'+side
        def fold(t,f):
            a=s*(.012+f*(pi+.003)+(.32+.13*sin(n))*t*(1.-f))
            angle=19*a+.79*t+n*.87
            dimple=(.005+.012*t)*(sin(angle)+.27*cos(2*angle+1.7))
            x=.205*w+.158*t+.054*t*t+dimple
            z=.171*w+.078*t+.027*t*t+dimple
            y=-.016-deep*t + (.097*cos(a)+.014*sin(9*a+.72*n)+.018*sin(5*a))*t*t
            return (x*sin(a),y,z*cos(a)-.082*t**2)
        # Triangle side reversed by direction. Both faces are shaded.
        cols=41
        grid=[[fold(t,f) for f in span(0.,1.,cols)] for t in span(0.,1.,16)]
        m.grid(b,grid,c,.083)
        trim=[.876,.926,.975]
        m.grid(b,[[fold(t,f) for f in span(.006,.994,cols)] for t in trim],k,.16)
        for t in (.862,.969,1.):
            trace(m,b,[fold(t,f) for f in span(0.,1.,cols)],.0036,g)
        for f in (.012,.055,.896):
            trace(m,b,[fold(t,f) for t in span(0.,1.,18)],.004,g)
        m.grid(b,[[fold(t,f) for f in (.012,.035,.055)] for t in span(.02,.878,22)],k,.13)
        # Retainers and the trailing silk vary across classes.
        for f in span(.115,.872,6):
            points=[fold(.914+.039*sin(2*pi*u),f+.07*u) for u in span(0.,1.,8)]
            trace(m,b,points,.0027,g)
        # Lower leg panels cover the thighs while leaving the crotch split visible.
        b='thigh'+side
        end=.335 if soldier else .393
        def panel(y,x):
            return (.116*x*(1.+.16*y),.062-end*y+.035*abs(x)**2,
                    .121+.042*y-.052*x*x+.008*cos(9.*x+y*2.))
        fabric=[[panel(y,x) for x in span(-1,1,19)] for y in span(0.,1.,11)]
        m.grid(b,fabric,blend(c,d,.26) if not soldier else blend(c,g,.35),.53 if soldier else .15)
        for f in (-1.,1.):
            trace(m,b,[panel(t,f) for t in span(0.,1.,9)],.005,g)
        for t in ((.147,.345,.548,.746,.916,1.) if soldier else (.85,.95)):
            trace(m,b,[panel(t,f) for f in span(-1.,1.,19)],.0037,g)
        if not soldier:
            for which in (-1,1):
                path=[panel(.31+.43*u,which*(.08+.47*sin(pi*u))) for u in span(0.,1.,14)]
                trace(m,b,path,.003,g)
        # The narrow silk girdle ends are hinged at the belt, clear of the knees.
        b='tie'+side
        def sash(t,x):
            return (s*(.055+.126*t+.038*sin(t*6.+n)+.034*x),-.024-(.46+.048*sin(n+s))*t+.025*x*x,
                    .203*w+.072*t+.027*sin(8*t)+.005*cos(3*x))
        m.grid(b,[[sash(t,x) for x in span(-1.,1.,7)] for t in span(0.,1.,21)],k,.2)
        for x in (-.805,.805):
            trace(m,b,[sash(t,x) for t in span(0.,1.,21)],.003,g)
        for x in (-.71,0,.71):
            px,py,pz=sash(1.,x)
            jade(m,b,(px,py,pz),.011,j,.4)
            m.tube(b,[(px,py-.008,pz),(px+s*.008,py-.025,pz-.006),(px+s*.012,py-.089,pz-.008)],
                   [.007,.004,.012],k,.18,seg=8)

def legs(m,n,side,s):
    c,d,k,g,j,w,style=CUTS[n]
    h='thigh'+side
    # Thigh and upper calf overlap the knee from all angles.
    m.ball(h,(0.,-.115,0.),(.121*w,.232,.122),d,seg=16)
    shape(m,h,[(-.433,.064,.066),(-.405,.085,.089),(-.345,.092,.092),(-.3,.105,.088),
          (-.22,.127,.109),(-.124,.121,.121),(-.048,.117,.115),(.022,.11,.11)],c,
          .1,w=.5+.5*w,flutes=6,fold=.006,seg=24,slant=8.)
    m.ball(h,(0.,-.415,0.),(.079,.082,.087),d,seg=14,rings=7)
    b='shin'+side
    lower=shape(m,b,[(-.405,.051,.044),(-.365,.055,.053),(-.289,.067,.061),(-.212,.077,.081,-.004),
            (-.13,.081,.085,-.014),(-.052,.073,.083),(-.016,.074,.075),(.019,.071,.067)],
            blend(d,g,.205) if n in GUARDS else d,.46 if n in GUARDS else .12,
            w=.6+.4*w,fold=.001,flutes=8,seg=24)
    for y in (-.342,-.138,-.092):
        border(m,b,lower,y,.024,k,.21,seg=24)
        seam(m,b,lower,y+.012,.0035,g,seg=24)
    if n in GUARDS:
        seal(m,b,(0.,-.012,.087),.061,style,g,d,j,simple=True)
        for q in (-.6,.6):
            trace(m,b,[lower(y,q+.13*sin(11*y),.006) for y in span(-.34,-.098,12)],.004,g)
    else:
        for q in (-1,1):
            trace(m,b,[lower(-.302+.14*t,q*t*TAU,.006) for t in span(0.,1.,22)],.006,k,.1)
    b='foot'+side
    # Leather shoe and stacked cloth sole; the toe curls up slightly.
    length=.97 if n in LADIES else 1.069
    shoe=m.part(b,scale(.83+.17*w,1.,length))
    shoe.ball(b,(0.,-.023,.012),(.067,.092,.085),d,.12,seg=16,rings=8)
    shoe.loft(b,[(-.093,.05,.103,0.,.056),(-.09,.066,.137,0.,.065),(-.076,.071,.139,0.,.065),
               (-.057,.071,.139,0.,.066),(-.044,.07,.137,0.,.065),(-.018,.065,.105,0.,.041),
               (.024,.055,.067,0.,.01)],d,.16,seg=24)
    shoe.loft(b,[(-.093,.0001,.0001,0.,.055),(-.092,.06,.127,0.,.065),(-.083,.069,.138,0.,.065)],
              '161114',.04,seg=24)
    trace(shoe,b,[(.071*sin(a),-.07,.14*cos(a)+.065) for a in span(0.,TAU,25)[:-1]],.004,g,.39,True)
    shoe.ball(b,(0.,-.035,.158),(.062,.033,.062),d,.19,seg=14,rings=6)
    trace(shoe,b,[(0.,-.048,.215),(0.,-.022,.205),(0.,.012,.174),(0.,.02,.081)],.006,g)
    for sign in (-1,1):
        trace(shoe,b,[(0.,-.004,.13),(.038*sign,-.009,.147),(.059*sign,-.031,.16),(.049*sign,-.052,.194)],.004,k)

def arm(m,n,side,s):
    c,d,k,g,j,w,style=CUTS[n]
    skin=FLESH[n-1]
    soldier=n in GUARDS
    h='upper'+side
    m.ball(h,(0.,-.013,0),(.106*w,.105,.109*w),c,.08,seg=16)
    upper=shape(m,h,[(-.353,.054,.055),(-.319,.089,.087),(-.275,.092,.104),
         (-.195,.111,.109),(-.11,.109,.105),(-.059,.102,.103),(-.011,.113,.115),
         (.044,.09,.086),(.082,.047,.04),(.085,.01,.01)],c,.09,w=.6+.4*w,seg=32,
         flutes=8,fold=.006,slant=7.)
    if soldier:
        # Three ridged overlapping shoulder lames with a scroll on the side.
        base=blend(d,g,.365)
        for i in range(3):
            y=-.164+.057*i
            width=.125+.005*i
            shell=shape(m,h,[(y-.007,width-.026,width-.026),(y,width,width),
                        (y+.014,width,width),(y+.081,width-.015,width-.015),
                        (y+.117,width-.055,width-.055)],base,.69,seg=28,
                        w=.6+.4*w,fold=.002,flutes=5)
            seam(m,h,shell,y+.012,.005,g,.68,seg=28)
            for angle in span(-.35,pi+.35,7):
                jade(m,h,shell(y+.037,s*angle,.004),.007,g,.67)
        seal(m,h,(s*.132*(.6+.4*w),-.043,0.),.081,style,g,d,j,(0,s*90,0),simple=True)
    else:
        for y in (-.181,-.105):
            seam(m,h,upper,y,.004,g,seg=32)
        border(m,h,upper,-.144,.051,k,seg=32)
        embroidery(m,h,upper,-.145,.021,9,g)
    m.ball(h,(0.,-.313,0.),(.087,.079,.084),c,.09,seg=14,rings=8)
    h='fore'+side
    m.ball(h,(0.,-.04,0.),(.086,.091,.089),c,.07,seg=16,rings=8)
    if n in (6,12,16):
        m.loft(h,[(-.298,.042,.04),(-.219,.047,.051),(-.11,.068,.072),(-.035,.075,.079)],skin,.04,seg=20)
    if soldier:
        bracer=shape(m,h,[(-.269,.056,.058),(-.264,.061,.061),(-.171,.069,.077),
           (-.083,.092,.096),(-.058,.094,.092),(-.054,.082,.08)],blend(c,g,.26),.57,seg=24,
           fold=.002,flutes=7)
        for y in (-.256,-.189,-.087):
            seam(m,h,bracer,y,.005,g,.69,seg=24)
        for angle in span(-pi,pi,10)[:-1]:
            trace(m,h,[bracer(y,angle,.003) for y in span(-.264,-.067,6)],.003,g)
    else:
        # Unlined sleeve mouth set back from the wrist. Internal return folds
        # make the robe legible when the palm is raised into the lens.
        width=.124 if n in (1,2,4,8,13,14,15,18) else .102
        fore=shape(m,h,[(-.266,width,width),(-.247,width*1.01,width),(-.20,width*.912,width*.921),
            (-.159,width*.877,width*.914),(-.114,.095,.102),(-.068,.102,.097),
            (-.016,.088,.087),(.02,.061,.071)],c,.081,seg=36,slant=5.,flutes=9,fold=.005)
        for y in (-.264,-.242,-.181):
            seam(m,h,fore,y,.004,g,seg=36)
        border(m,h,fore,-.214,.051,k,seg=36)
        embroidery(m,h,fore,-.214,.02,12,g)
        m.grid(h,[[fore(-.266,TAU*i/36) for i in range(36)],
                  [fore(-.221,TAU*i/36,-.038) for i in range(36)],
                  [(.039*sin(TAU*i/36),-.162,.039*cos(TAU*i/36)) for i in range(36)]],d,.04,wrap=True)
    m.loft(h,[(-.316,.038,.038),(-.289,.045,.047),(-.21,.058,.059),(-.156,.061,.065)],skin,.052,seg=18)
    m.ring(h,(0.,-.281,0.),.048,.007,g,.62,rot=(90,0,0),seg=20)

def fingers(m,n,side,s):
    c,d,k,g,j,w,style=CUTS[n]
    hand='hand'+side
    skin=FLESH[n-1]
    nail=blend(skin,'fff0c7',.28)
    fist=side in HOLD[n-1]
    pinching=(n in (15,17) and side=='R')
    palm=.028 if fist else .003
    m.ball(hand,(s*.009,-.011,0.),(.038,.048,.039),skin,.04,seg=14,rings=7)
    m.ball(hand,(s*palm,-.061,.001),(.025,.055,.048),skin,.04,seg=16,rings=8)
    m.ball(hand,(s*(palm-.012),-.047,.026),(.024,.033,.022),skin,.04,seg=12,rings=6)
    spread=n in (1,6,11,16)
    for i in range(4):
        tag='digit'+side+str(i)
        z=.034-i*.0224
        length=(.086,.099,.093,.074)[i]
        tip_len=length*(.86 if n in LADIES else 1.)
        if fist and (not pinching or i==0):
            reach=.042 if pinching else .026
            line=[(s*palm,-.082,z),(s*.035,-.102,z),(s*.023,-.12,z),
                  (s*-.011,-.118,z),(s*(-reach),-.099,z),(s*(-reach),-.077,z)]
        else:
            curl=1 if n not in (11,6) else 1+min(2,i)*1.61
            dx=np.array([.002,.002,.004,-.005,-.013,-.024])*curl
            dz=np.array([0.,0.,.12,.22,.31,.44])*z*(1.2 if spread else .72)
            line=[(s*(palm+x),-.077-tip_len*f*(1.-.115*(curl-1)),z+u) for f,x,u in zip((0.,.16,.44,.71,.896,1.),dx,dz)]
        m.tube(tag,line,[.0111,.0126,.0113,.0101,.009,.0068],skin,.016,seg=10)
        jade(m,tag,line[-1],.0073,skin,.03)
        if not fist:
            tip=line[-1]
            jade(m,tag,(tip[0]+s*.006,tip[1]+.002,tip[2]),(.0024,.008,.0056),nail,.18)
        if n in (2,4,14,15,18) and i==2:
            m.ring(tag,line[2],.0115,.0023,g,.68,rot=(90,0,0),seg=14)
    thumb='digit'+side+'4'
    thumbline=[(s*.005,-.02,.026),(s*(-.004),-.032,.042),(s*(-.019),-.051,.057),
               (s*(-.039),-.068,.064),(s*(-.051),-.086,.061)]
    if fist:
        thumbline=[(s*.023,-.029,.032),(s*.001,-.042,.045),(s*(-.026),-.058,.048),
                   (s*(-.041),-.083,.036),(s*(-.042),-.104,.022)]
    m.tube(thumb,thumbline,[.021,.019,.016,.014,.008],skin,.04,seg=10)
    jade(m,thumb,thumbline[-1],.009,skin)
    if n in (3,7,10,11,12):
        for i in range(4):
            jade(m,hand,(s*(palm+.019),-.081,.033-i*.022),.008,g,.57)

def build(m,n):
    torso(m,n)
    skirt(m,n)
    for side,s in (('L',-1),('R',1)):
        legs(m,n,side,s)
        arm(m,n,side,s)
        fingers(m,n,side,s)

def animate(n,t,b):
    delay=t-3.
    if n==12:delay=t%3.-1.5
    impulse=exp(-(delay/.48)**2)
    gust=exp(-max(0.,delay)*1.16)*sin(5.6*max(0.,delay))
    for side,s in (('L',-1),('R',1)):
        wind=sin(t*3.6+s*.73+n)
        # Split skirt and knot tails lag separately behind the pelvis.
        b['hem'+side]=b['skirt']@X(2.7+1.85*wind+4.2*gust)@Z(s*(1.4+1.8*impulse))
        b['tie'+side]=b['skirt']@X(-6.+4.2*wind-11.*impulse-8.*gust)@Z(s*(3.+3.*wind+5.6*gust))
        for i in range(5):
            mat=b['hand'+side]
            if side not in HOLD[n-1]:
                angle=(.8+i*.5)*sin(3.32*t+s+.25*i+n)+3.6*i*impulse
                if i==4:angle=-2.5*wind+3.1*impulse
                mat=mat@T(0.,-.077,0.)@Z(-s*angle)@T(0.,.077,0.)
            b['digit'+side+str(i)]=mat
