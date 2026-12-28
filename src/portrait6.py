"""DIFU VI · polychrome close-ups.

Detail is attached to the original modelling grids. All folds, brushwork and
strands move in the actor's frame and can be inspected from any angle.
"""
from math import pi, sin, exp
from bronze4 import T, X, Y, Z, R, np, norm, inds, pigment
import actors5 as actor
import masks4 as clay
import vestments4 as cloth


def _lid_folds(m, n):
    """Bridge the moving eyelid to the bony socket with graduated joint rows."""
    if n in (7, 10):
        return
    heavy = n in clay.HEAVY
    slope = 4.8 if n in (3,6,8,9,12,14,16) else -2 if n in clay.ELDER else 2.4
    a = np.linspace(-1, 1, 33)[None]
    x = 48 + a*(30 if heavy or n == 9 else 26)
    dome = np.maximum(.0001, 1 - a*a)**.85
    u = np.linspace(0, 1, 6)[:, None]
    for s, k in clay.pair():
        for sign in (1,-1):
            if sign == 1:
                height, rim, width = 11 if heavy else 8, 10.8, 12.2
            else:
                height, rim, width = 9 if heavy or n == 9 else 6.4, 9.3, 9.7
            y = a*slope + sign*((height+.37)*dome+u*width*(.47+.53*dome))
            z = clay.front(n,x,y) + (1-u)**1.5*(3.6+(rim-3.6)*dome)
            z += 1.65*np.sin(u*pi*1.93)*dome - .54*u
            p = np.stack(np.broadcast_arrays(s*x,y,z), -1)*.001
            m.grid('head',p,clay.skin(n),.061)
            grid = m.v[-1].reshape(6,33,11)
            keys = ['lid'+k] + ['lidFold'+str(j)+k for j in range(1,5)] + ['head']
            grid[:,:,10] = np.array([m.bones.setdefault(b,len(m.bones)) for b in keys])[:,None]
            value = (.79,.87,.69,.78,.92,1.) if sign==1 else (.74,.97,.88,.82,.95,1.)
            grid[:,:,6:9] *= np.asarray(value)[:,None,None]
            grid[:3,:,7:9] *= .93


def _glaze(n, b, p, mat):
    """Pigment follows the eye, lower lip and facial relief before rigging."""
    r,c = p.shape[:2]
    x,y,z = (p[:,:,:3]*1000.).transpose(2,0,1)
    a = np.abs(x)
    v = p[:,:,6:9]
    if (r,c)==(96,110) and mat < .07:
        elder = n in clay.ELDER
        strong = n in clay.HEAVY
        def spot(u,h,w,d):
            return np.exp(-((a-u)/w)**2 - ((y-h)/d)**2)*np.clip((z-18)/45.,0,1)
        # Palpebral furrow, glabella, upper lip filtrum and shaded cheek hollow.
        orbit = spot(50,-14-.035*(a-43)**2,29,5)
        bridge = spot(10,19+.21*a,3.5,13)
        plane = spot(72,-48,20,15)
        groove = spot(1,-74,3.4,8)
        depth = .77*orbit+.81*bridge+.68*groove+.78*plane
        if elder or strong:
            for j in range(3 if elder else 1):
                depth += spot(0,51+j*8.+.0009*a*a+1.4*np.sin(a*.16+n+j),65,2.22)*(.92-.12*j)
            depth += spot(77+.45*(-y-23),-24,2.31,9)
        p[:,:,2] -= .00104*depth
        shade = 1.-.139*depth+.076*spot(6,-45,12,8)-.12*spot(21,-57,5,7)
        v *= shade[:,:,None]
        v[:,:,1:] *= 1.-.064*spot(67,-36,27,15)[:,:,None]
    elif b.startswith('iris') and n not in (7,10) and (r,c)==(11,16):
        # Radial fibres within the iris, with a darker upper limbus.
        if .18 < mat < .26 or 1.55 < mat < 1.61:
            core = pigment('ffd591' if n!=8 else 'aeedff')
            rad = np.hypot((a-48.3)*.94,y)
            fibre = np.cos(11.*np.arctan2(y,a-48.3))
            light = np.exp(-((rad-5.3)/2.3)**2)*(.12+.08*fibre)
            v[:] = (v+(core-v)*light[:,:,None])*(.94-.23*np.tanh(y*.24)-.14*(rad/10)**2)[:,:,None]
    elif b in ('head','jaw') and (r,c)==(25,9) and .12<mat<.19:
        # Blended lip pigments. The jaw advances independently under the glaze.
        sheen = np.exp(-((a-7)/15)**2)
        v *= (.86+.21*sheen)[:,:,None]
        v[:,:,0] *= 1.10
        if b=='jaw':
            p[:,:,9] += .055*sheen
    elif b.startswith('digit') and c==20:
        u = np.linspace(0,1,r)[:,None]
        tend = np.exp(-((u-.42)/.11)**2) + np.exp(-((u-.79)/.086)**2)
        v[:,:,1:] *= (1.-.095*tend)[:,:,None]
        v[:,:,0] *= 1.+.046*tend
    np.clip(v,0.,1.,out=v)

def _threads(m,b,p,phase,budget):
    """Raised longitudinal strands use the exact hanging joints beneath them."""
    r,c = p.shape[:2]
    num = min(6 if b.startswith('beard') else 5,budget//(4*(r-1)))
    if num < 1:
        return 0
    center = p[:,:,:3].mean(axis=1)
    locks = p[:,:,:3]-center[:,None]
    t = np.linspace(0.,1.,r)[None,:]
    j = np.arange(num)[:,None]
    wave = np.sin(j*2.43+t*5.15+phase)
    f = (c*(j+.137*wave+.22*t)/num +phase)%c
    row = np.arange(r)[None,:]
    left = f.astype(int)
    u = (f-left)[:,:,None]
    a = locks[row,left]
    d = locks[row,(left+1)%c]-a
    N = norm(a+u*d)
    along = norm(d)
    # Fine, separate, slightly raised wedge ribbons. Taper at both ends.
    lift = .00088 + .0017*t*t+.00042*wave
    if b.startswith('arch'):
        lift *= .47
    strand = center[None]+(a+u*d)*1.038 + lift[:,:,None]*N
    width = (.00018+.00094*np.sin(pi*t)**.65)*(1.+.19*wave)
    if b.startswith('arch'):
        width *= .63
    edges = np.array([-1.,0.,1.])[None,None,:,None]
    coords = strand[:,:,None,:]+width[:,:,None,None]*(
        edges*along[:,:,None,:]+.79*(1.-edges**2)*N[:,:,None,:])
    indices = inds(r,3,False)[None]+np.arange(num)[:,None,None]*r*3
    base = np.mean(p[:,:,6:9],axis=(0,1))
    m.mesh(b,coords,indices,base,.103)
    v = m.v[-1].reshape(num,r,3,11)
    v[:,:,:,10] = p[row,left,10][:,:,None]
    hue = np.clip(base*1.6+.047,0,1)
    tint = .73+.18*np.sin(phase+3.3*j)+.1*wave
    v[:,:,:,6:9] = hue[None,None,None,:]*tint[:,:,None,None]*np.asarray([.63,1.12,.74])[None,None,:,None]
    return len(indices)*indices.shape[1]


def _brocade(n, b, p):
    """Interlocked lozenges, scalloped borders and warp shading in silk."""
    r,c = p.shape[:2]
    u,v = np.meshgrid(np.arange(c)/c,np.linspace(0.,1.,r))
    silk, lining, trim, gold, jade, _, emblem = cloth.CUTS[n]
    sleeve = b.startswith(('fore','upper'))
    edge = np.sin(pi*v)**.75
    if b.startswith('hem'):
        edge *= np.sin(pi*u)**.5
    angle = 2*pi*(u*(10 if sleeve else 14))
    rhythm = 2*pi*v*(4.1 if sleeve else 6.8)+.5*np.sin(angle+pi*v)
    grid = (np.cos(angle)+np.cos(rhythm))*.5
    inlay = np.exp(-((np.abs(grid)-.49)/.17)**2)*edge
    rosette = np.maximum(grid,0.)**2*edge
    wash = .115*inlay+.19*rosette
    if n==4:
        wash *= .63
    vtx = p[:,:,6:9]
    gilt = np.asarray(pigment(gold))*.78+np.asarray(pigment(trim))*.22
    vtx += (gilt-vtx)*wash[:,:,None]
    vtx *= (.93+.058*np.cos(3.*angle+rhythm))[:,:,None]
    p[:,:,9] += .086*inlay+.13*rosette


def _muzzle(m,n):
    """Nasal leather, follicle dimples and short guard hairs on both muzzles."""
    bull = n==10
    dip,muzzle,w = (-143,237,111) if bull else (-189,348,81)
    d=clay.Clay(m)
    col=clay.skin(n)
    for s,k in clay.pair():
        # The nose is an ellipsoid. Work below and outside the nostrils,
        # leaving the bridle and the nose ring clear.
        for j in range(3):
            for i in range(6):
                x = .65+.043*i+.013*sin(i*3+n+j)
                y = -.06-.101*j+.022*sin(i+j)
                z = np.sqrt(max(0,1.-x*x-y*y))
                base = np.array([s*w*x,dip+17+68*y,muzzle-42+73*z])
                normal = np.array([s*x,y,z])
                d.ball(base,(1.45,1.22,1.29),clay.tone(col,.50),.08,s=6)
                if (i+j)%2:
                    path = [base,base+normal*6,base+normal*17+[s*5,-3,1],base+normal*27+[s*13,-10,-7]]
                    d.pipe(path,[.85,.73,.41,.041],clay.tone(col,1.42),.11,s=4)
        h=(167 if bull else 127)*.72
        iris=d.on('iris'+k)
        iris.ball((s*(h+15),-4,137),(2.3,1.02,.8),'fbeac7',1.3,s=8)

def build(m,n):
    first = len(m.v)
    actor.build(m,n)
    keys = list(m.bones)
    budget = 15000
    for i in range(first,len(m.v)):
        v, faces = m.v[i],m.f[i]
        b = keys[int(v[0,10])]
        c = int(faces[0,1]-faces[0,0])
        if c < 4 or len(v)%c:
            continue
        r = len(v)//c
        p = v.reshape(r,c,11)
        mat = float(p[0,0,9])
        if b in ('head','jaw') or b.startswith(('iris','digit')):
            _glaze(n,b,p,mat)
        if (b.startswith(('beard','tress')) and r==14 and c>=7 and mat<.16
                or b.startswith('arch') and r==18 and c==9):
            budget -= _threads(m,b,p,1.258*i+.2*n,budget)
        if (b.startswith(('fore','upper','hem')) or b=='chest') and c>=60 and r>=22 and mat<.14:
            _brocade(n,b,p)
        if n==10 and b=='head' and (r,c)==(11,16) and .045<mat<.065:
            k = 'R' if p[0,0,0]>0 else 'L'
            p[:,:,10] = m.bones.setdefault('ear'+k,len(m.bones))
    if n in (7,10):
        _muzzle(m,n)
    _lid_folds(m,n)


# Eye-line target in millimetres. Hands with held props preserve their grip.
_LOOK = ((-2.,-1.), (2.7,-.8), (-1.8,1.8), (2.6,-.6), (-1.4,-2.3),
         (2.2,1.9), (-2.8,.9), (1.3,-1.5), (0.,-2.4), (-2.9,1.1),
         (.9,2.2), (.2,-2.2), (.6,-2.3), (-2.4,-1.2), (2.1,.3),
         (-1.8,2.1), (2.3,-.2), (1.,-2.2))


def pose(n,t):
    b = actor.pose(n,t)
    cues=(1.5,4.5) if n==12 else (1.5,3.) if n==3 else (3.,)
    def beat(dt,width):
        return sum(exp(-((t-q-dt)/width)**2) for q in cues)
    lead = beat(-.46,.48)
    settle = beat(.75,.54)
    x,y = _LOOK[n-1]
    tracks = actor._knuckles(n)
    for s,k in clay.pair():
        # The eyes turn first. A small convergence follows the near object.
        dx = x*(lead-.5*settle) - s*(1.85*lead+.46)
        dy = y*(.44+lead+.18*settle) + .34*sin(5.2*t+n)
        b['iris'+k] = b['iris'+k] @ T(.001*dx,.001*dy,0.)
        if n not in (7,10):
            h = b['head']
            for j in range(1,5):
                u=j/5
                b['lidFold'+str(j)+k] = h + (1.-u)*(b['lid'+k]-h)
        elif n==10:
            p = np.array([s*.162,-.012,-.028])
            b['ear'+k] = b['head'] @ actor._at(p,R(3.*sin(4.*t+s),s*11.*lead,
                             s*(8.*settle-6.*lead)+2.*sin(3.*t+s)))
        if k in cloth.HOLD[n-1]:
            continue
        # A little finger follows the palm later than an index finger.
        amp = .21 if n in (9,11,13,16) else 1.
        for j in range(5):
            d='digit'+k+str(j)
            ctr=tracks[d][0]
            delay=.036*j
            spread=amp*(beat(-.33+delay,.25)-.52*beat(.22+delay,.37))
            lift=amp*(beat(.32+delay,.41)-.36*beat(.79+delay,.29))
            reach = b[d] @ actor._at(ctr,
                    X((j-1.5)*3.1*spread) @ Z(-s*(2.6+j*.71)*lift))
            # Carry all distal segments through the same rigid rotation.
            inv = T()
            inv[:3,:3] = b[d][:3,:3].T
            inv[:3,3] = -inv[:3,:3]@b[d][:3,3]
            delta = reach@inv
            b[d]=reach
            b['mid'+d]=delta@b['mid'+d]
            if j!=4:
                b['tip'+d]=delta@b['tip'+d]
    return b
