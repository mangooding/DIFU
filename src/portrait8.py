"""DIFU VIII. Carved faces under moving washes of pigment.

All offsets are local to the original head, in metres except in Clay calls.
The same expression can be sampled at either end of an ink transition.
"""
from math import sin, exp, pi
from bronze4 import T, Z, np, inds, norm
import masks4 as clay
import portrait6


# The corners of the mouth lead the jaw, the outer brow responds last.
# Millimetres of lift, side of emphasis, brow lift, nostril/cheek tension.
EXPRESSION = (
    (-1.8, .73, 1.8, .77), (-2.1,-.4,-1.6,.27), (-3.4, .3,-2.2,.87),
    ( 1.2, .32, 1.8, .2), ( 2.7, .5, 2.6,.44), (-1.6,-.6,-2.3,.71),
    (-2.8, .5, -3.2,.85), (-2.6,-.3,-2.1,.81), (-3.1, .6, 2.6,.36),
    (-3.3,-.5, -3.9,1.),  (-3.2,-.3, 2.8,.96), (-3.7, .6,-3.2,1.),
    ( 1.4,-.35, 1.2,.2),  (-2.1, .7,-3.4,.78), ( 1.2,-.4, 1.7,.27),
    ( 2.3, .67,-2.6,.83), ( 2.9,-.6, 1.8,.37), (-1.6, .4,-1.6,.43),
)
_U = np.linspace(-1.,1.,25)
_J = np.abs(_U)**2.4
_LIPS = tuple(tuple('lip'+k+str(j) for j in range(25)) for k in 'UD')


def _latitude(m, i, rows, cols):
    """Double the number of meridians without crossing joint latitudes."""
    p=m.v[i].reshape(rows,cols,11)
    wide=np.repeat(p,2,axis=1)
    # Periodic cubic midpoint, with the original samples preserved exactly.
    half=wide[:,1::2]
    half[:,:,:9]=(9*(p+np.roll(p,-1,axis=1))-np.roll(p,1,axis=1)-
                  np.roll(p,-2,axis=1))[:,:,:9]/16
    np.clip(half[:,:,6:9],0.,1.,out=half[:,:,6:9])
    old=m.f[i][0,0]
    m.v[i]=wide.reshape(-1,11)
    m.f[i]=inds(rows,2*cols,True).astype('i4')+old
    added=rows*cols
    for f in m.f[i+1:]:
        f+=added
    m.count+=added
    return wide


def _skin(m,n,i):
    p=_latitude(m,i,96,110)
    x,y,z=(p[:,:,:3]*1000).transpose(2,0,1)
    a=np.abs(x)
    cheek=np.exp(-((a-57)/27)**2-((y+36)/18)**2)
    edge=np.clip((z-7)/56,0,1)
    # Two soft planes rather than a single radius across the nostril wing.
    w=22 if n in clay.HEAVY else 18
    alar=np.exp(-((a-w-.22*(y+58))/3.7)**2-((y+54)/7.6)**2)
    groove=np.exp(-((a-8-.15*y)/2.8)**2-((y-25)/14.)**2)
    fold=np.exp(-((a-77)/12)**2-((y+6+.18*(a-77))/2.8)**2)
    pressure=EXPRESSION[n-1][-1]
    etch=edge*(1.3*alar+pressure*groove+(.94 if n in clay.ELDER else .36)*fold)
    p[:,:,2]+=.001*(.55*cheek*edge-etch)
    p[:,:,6:9]*=(1.-.19*etch)[:,:,None]
    p[:,:,7:9]*=(1.-.064*edge*cheek)[:,:,None]
    for sign,k in clay.pair():
        nas=(x*sign>4)&(a<31)&(y>-66)&(y<-44)&(z>93)
        p[nas,10]=m.bones.setdefault('ala'+k,len(m.bones))


def _canthi(m,n):
    d=clay.Clay(m)
    heavy=n in clay.HEAVY
    w=30 if heavy or n==9 else 26
    grade=4.8 if n in (3,6,8,9,12,14,16) else -2 if n in clay.ELDER else 2.4
    for s,k in clay.pair():
        lid=d.on('lid'+k)
        a=np.linspace(-.94,.89,25)
        dome=(1-a*a)**.85
        x=48+a*w
        y=a*grade-dome*(9 if heavy or n==9 else 6.4)
        z=clay.front(n,x,y)+4.8+7.3*dome
        water=np.stack([s*x,y+.84*dome,z],axis=-1)
        lid.pipe(water,.12+.44*dome,'c28364' if n!=8 else '84acae',.48,s=6)
        lid.ball(water[0],(2.7,1.43,1.38),clay.tone(clay.skin(n),.82),.24,s=9)
        # Small hairs grow out of the lower rim, never through the sclera.
        for j in (13,15,17,18,19,20,22,23):
            end=water[j]
            lid.pipe([end,end+[s*1.1,-1.33,.62],end+[s*2.7,-2.38,.4]],
                     [.41,.29,.045],clay.INK,.12,s=4)


def _lips(m,i):
    """The old mouth has three grids. Bind each meridian to both lip
    edges and carry the lining with them to close the corner in profile."""
    bones=np.array([[m.bones.setdefault(k,len(m.bones)) for k in row] for row in _LIPS])
    interior=m.v[i].reshape(4,25,11)
    assert len(m.v[i+1])==len(m.v[i+2])==225
    interior[:2,:,10]=bones[1]
    interior[2:,:,10]=bones[0]
    for j in range(2):
        lip=m.v[i+1+j].reshape(25,9,11)
        lip[:,:,10]=bones[j,:,None]
        # The lower vermilion comes up to meet the upper at either corner.
        if j:lip[:,:,1]+=.0047*_J[:,None]
        lip[:,:,6:9]*=(1.-.34*_J)[:,None,None]
        lip[:,:,9]+=(.063*(1-_J))[:,None]
    interior[:2,:,1]+=.0045*_J[None]


def _comb(m,p):
    """Fine stray hair bundles follow the cap's scalp, not the view."""
    t=np.linspace(0.,1.,15)[None,:]
    j=np.arange(67)[:,None]
    f=(j*80/67+.29*np.sin(8*t+3.2*j)+.72*t)%80
    col=f.astype(int)
    u=(f-col)[:,:,None]
    a=p[np.arange(15),col,:3]
    b=p[np.arange(15),(col+1)%80,:3]
    centre=a+u*(b-a)
    normal=norm(centre)
    cross=norm(b-a)
    rise=.0011+.0021*np.sin(t*pi)**.72+.00052*np.sin(9*t+2.75*j)
    root=centre+normal*rise[:,:,None]
    width=(.00013+.00072*np.sin(pi*t)**.63)*(1.+.18*np.sin(2.2*j))
    d=np.array([-1.,0.,1.])[None,None,:,None]
    pts=root[:,:,None]+width[:,:,None,None]*(d*cross[:,:,None]+(1.-d*d)*normal[:,:,None])
    f=inds(15,3,False)[None]+np.arange(len(j))[:,None,None]*45
    hue=p[0,0,6:9]
    m.mesh('head',pts,f,hue,.153)
    tint=(1.03+.35*np.cos(5.*j)+.19*np.sin(6*t+j*2.9))[:,:,None,None]
    v=m.v[-1].reshape(len(j),15,3,11)
    v[:,:,:,6:9]=np.minimum(1.,(hue+.03)*tint*np.array([.62,1.38,.77])[None,None,:,None])


def _animal(m,n,first):
    """Model the coat on the poll and the snout. The nostril rim follows
    the breath independently of the jaw and the cheek tassels."""
    for i,r,c in ((0,18,28),(1,16,24),(2,14,22)):
        p=_latitude(m,first+i,r,c)
        u,v=np.meshgrid(np.arange(2*c)*pi/c,np.linspace(0,1,r))
        grain=.055*np.sin(13*u+6*v)+.062*np.sin(17*u-4*v)+.12*np.cos(4*u+8*v)
        p[:,:,6:9]*=1+grain[:,:,None]*np.sin(pi*v)[:,:,None]
    for j,k in enumerate(('L','R')):
        for i in range(first+6,len(m.v)):
            vertices=m.v[i]
            if int(vertices[0,10])!=m.bones['head']:continue
            if abs(float(vertices[0,9])-.21)>.001 and abs(float(vertices[0,9])-.2)>.001:continue
            cx,cy,cz=vertices[:,:3].mean(0)
            if (cx<0)==(j==0) and cz>(.22 if n==10 else .338) and cy<-.065:
                vertices[:,10]=m.bones.setdefault('ala'+k,len(m.bones))
    # Tapered eyelashes in the head's sloping orbital plane.
    for s,k in clay.pair():
        h=.72*(167 if n==10 else 127)
        d=clay.Clay(m,'lid'+k)
        for q in np.linspace(-.69,.87,13):
            base=np.array([s*(h+7+q*22),2+15*(1-q*q)**.62+q*5,122.-13*q])
            d.pipe([base,base+[s*2,2.,4],base+[s*5,6.,8],base+[s*8,8.,8]],
                   [.96,.64,.4,.052],clay.INK,.09,s=5)


def build(m,n):
    first=len(m.v)
    portrait6.build(m,n)
    if n in (7,10):
        _animal(m,n,first)
        return
    _skin(m,n,first)
    _canthi(m,n)
    for i in range(first+1,len(m.v)):
        v=m.v[i]
        if int(v[0,10])==m.bones['cavity']:_lips(m,i)
        if len(v)==21*80 and int(v[0,10])==m.bones['head']:_comb(m,v.reshape(21,80,11))


def pose(n,t):
    b=portrait6.pose(n,t)
    marks=(1.5,4.5) if n==12 else (1.5,3.) if n==3 else (3.,)
    def pulse(dt,width):
        return sum(exp(-((t-q-dt)/width)**2) for q in marks)
    prep=pulse(-.43,.34)
    drive=pulse(.055,.33)
    settle=pulse(.73,.45)
    lift,side,brow,force=EXPRESSION[n-1]
    head=b['head']
    breath=.36*sin(2.71*t+n)+.64*prep+.96*drive-.41*settle
    beast=n in (7,10)
    for s,k in clay.pair():
        strength=.57*prep+.93*drive-.52*settle
        pivot=.12 if n==10 else .091 if n==7 else .047
        b['arch'+k]=b['arch'+k] @ T(s*pivot,.03+.001*brow*strength*(1+s*.27*side),0.) @ Z(
            s*(1.3*prep-1.72*settle)+1.21*side*drive) @ T(-s*pivot,-.03,0.)
        b['iris'+k]=b['iris'+k] @ T(.00083*side*(pulse(-.25,.096)-.79*settle),
                                    .00068*(drive-.72*prep),0.)
        v=force*breath*(3.6 if beast else .92)
        b['ala'+k]=head @ T(.001*s*v,.00048*v,.00036*v)
    if not beast:
        # Every column has its own hinge weight. Corner pressure propagates
        # to the lower lip with a short delay and both lips share the smile.
        h=head[None]
        j=b['jaw'][None]
        for row,names in enumerate(_LIPS):
            ratio=(_J*.49 if not row else 1.-_J*.51)[:,None,None]
            mats=h+ratio*(j-h)
            impulse=.46*prep+.88*pulse(.025+.052*row,.42)-.45*settle
            shift=lift*impulse*(_J+.36*side*_U)
            shift+=(1 if row else -1)*(.86*prep-.36*settle)*(1.-_J)
            vector=np.stack([_U*(1.12*prep+1.63*force*drive),shift,
                            (1.-_J)*(.63*prep+.51*breath)],-1)*.001
            mats[:,:3,3]+=vector@head[:3,:3].T
            b.update(zip(names,mats))
    return b
