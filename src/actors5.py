"""The fifth descent · articulated polychrome effigies.

The fourth edition supplies identity, proportions and tool marks. The loom
resamples its drafting grids *before* baking normals, so folds, scalloped
edges and chased hair all cast real shadows. Distances below are metres.
"""
from functools import lru_cache
from math import sin, cos, pi, exp, tau
import numpy as np

from bronze4 import Model, T, X, Y, Z, R, scale, norm, p3
from blocking4 import skeleton, ease, bell, segment, solve
import masks4 as masks
import vestments4 as cloth


def _subdivide(p, axis, loop=False):
    """Interleave tensioned Catmull-Rom midpoints, retaining trim anchors."""
    a = p.swapaxes(0, axis)
    edge = np.pad(a, ((1, 2), (0, 0), (0, 0)), mode='wrap' if loop else 'edge')
    b = (9*(edge[1:-2]+edge[2:-1])-edge[:-3]-edge[3:])/16.
    out = np.empty((len(a)*2,) + a.shape[1:], a.dtype)
    out[::2], out[1::2] = a, b
    return (out if loop else out[:-1]).swapaxes(0, axis)


def _carnations(v, n):
    # Polychrome pigment washes in the recesses around eyes, nose and cheeks.
    x, y, z = (1000*v[:, :3]).T
    x = np.abs(x)
    def spot(a, b, w, h):
        return np.exp(-((x-a)/w)**2 - ((y-b)/h)**2)[:, None]
    shadow = .28*spot(45, 1, 31, 17) + .2*spot(17, -61, 21, 6)
    shadow += .13*spot(82, -76, 31, 26) + .13*spot(0, -107, 32, 10)
    rouge = spot(66, -36, 31, 18)*(.42 if n in cloth.LADIES else .26)
    rouge += .18*spot(1, -50, 18, 11)
    light = .13*spot(0, -14, 9, 34) + .08*spot(53, -23, 30, 9)
    wash = light - shadow + rouge*np.array([.33, -.41, -.54])
    v[:, 6:9] *= 1 + np.clip((z-25)*.02, 0., 1.)[:, None]*wash
    np.clip(v[:, 6:9], 0., 1., out=v[:, 6:9])


class _Loom(Model):
    """Extra samples and joint weights for a single build, never global."""
    def __init__(self, target, n):
        self.target = target
        self.n = n
        self.parent = None
        self.v, self.bones = target.v, target.bones
        self.mesh, self.part = target.mesh, target.part
        self.hair_budget = 11000

    def grid(self, bone, points, color, mat=0., wrap=False):
        p = np.asarray(points, dtype=float)
        r, c, _ = p.shape
        hair = bone.startswith(('tress', 'beard')) or (
            self.n in (7, 10) and bone in ('jaw', 'head') and mat <= .16)
        cloth_grid = (
            (bone == 'chest' and c >= 32 and 5 <= r <= 14 and wrap) or
            (bone.startswith(('upper', 'fore', 'thigh', 'shin')) and
             c >= 24 and r >= 5 and wrap) or
            (bone.startswith(('hem', 'tie', 'thigh')) and
             (r,c) in ((16,41), (21,7), (11,19))))
        if cloth_grid:
            p = _subdivide(_subdivide(p, 1, wrap), 0)
            if bone.startswith(('upper','fore','hem')):
                p = _subdivide(p, 0)
            # Raised folds taper to zero at the seams. Rib spacing and
            # axial bias vary with the cut of the sleeve, not the camera.
            u, v = np.meshgrid(np.linspace(0, 1, p.shape[1], endpoint=not wrap),
                               np.linspace(0, 1, len(p)))
            side = -1 if bone.endswith('L') else 1
            s = 2*pi*u
            if bone.startswith('hem'):
                f = (18.5*s+1.7*np.sin(5*s+self.n)+2.*v)
                h = .0045*np.sin(f)+.0021*np.sin(2.*f+4*v)
                h *= np.sin(pi*u)**.33 * np.sin(pi*v)**.5
            else:
                f = (6.*s+6*v+.68*np.sin(3*s)) if wrap else 3*s+2*v
                g = 10*pi*v+side*2.9*np.cos(s+1.7*v)
                h = .0024*np.sin(f)+.003*np.sin(g+.6*np.sin(g))
                h *= np.sin(pi*v)**1.4
                if mat > .3:
                    h *= .24
                elif bone.startswith('chest'):
                    h *= .58
            radial = p[:,:,[0,2]]
            if wrap or bone.startswith('hem'):
                p[:,:,[0,2]] += h[:,:,None]*norm(radial)
            else:
                p[:,:,2] += h
            super().grid(bone,p,color,mat,wrap)
            tint = (1.+h*24.).reshape(-1,1)
            self.v[-1][:,6:9] *= tint
            if bone.startswith(('hem','tie')):
                self._trailing(bone)
            return

        if bone.startswith('digit') and c == 10 and r in (5,6):
            p = _subdivide(_subdivide(p, 0), 1, True)
            super().grid(bone, p, color, mat, True)
            # Shared skin rows avoid gaps between the three phalanges.
            q = self.v[-1][:,10].reshape(len(p), -1)
            q[5:] = self.bones.setdefault('mid'+bone, len(self.bones))
            if r == 6:
                q[8:] = self.bones.setdefault('tip'+bone, len(self.bones))
            return
        if bone.startswith('digit') and mat < .4 and c == 8 and r == 6:
            bone = ('mid' if bone.endswith('4') else 'tip')+bone

        if hair and wrap and 6 <= c <= 14 and 4 <= r <= 25:
            center = p.mean(axis=1, keepdims=True)
            radial = p-center
            if np.linalg.norm(radial,axis=2).max() > .006 and self.hair_budget >= 2*c*(r-1):
                self.hair_budget -= 2*c*(r-1)
                p = _subdivide(p, 1, True)
                u = np.arange(2*c)[None,:]*pi/c
                v = np.linspace(0, 1, r)[:,None]
                strand = np.cos((c-2)*u+1.7*v+np.sin(v*3.7))+.38*np.sin(3*u+v)
                p += (p-center)*(.085*strand[:,:,None])
                super().grid(bone,p,color,mat,wrap)
                self.v[-1][:,6:9] *= (1.+.22*strand).reshape(-1,1)
            else:
                super().grid(bone,p,color,mat,wrap)
            if bone.startswith(('tress','beard')):
                self._trailing(bone)
            return

        super().grid(bone, p, color, mat, wrap)
        if bone == 'head' and r > 90 and c == 110:
            _carnations(self.v[-1], self.n)
        elif bone.startswith(('beard','tress','hem','tie')):
            self._trailing(bone)

    def _trailing(self, bone):
        v = self.v[-1]
        for i, h in enumerate(_HINGE[bone[:-1]]):
            idx = -v[:,1] > h
            if idx.any():
                v[idx,10] = self.bones.setdefault(bone+str(i), len(self.bones))


_HINGE = {'beard': (.17,.26,.35), 'tress': (.07,.145,.22,.295),
          'hem': (.19,.36,.53,.70), 'tie': (.12,.24,.36,.48)}


def _mantle(m, n):
    """Overlapping cloud-shaped lames, each with a turned rim and relief."""
    c, d, k, g, stone, w, symbol = cloth.CUTS[n]
    armor = n in cloth.GUARDS
    rich = n in cloth.COURT or n in cloth.LADIES
    count = 20 if armor else 16
    # Two independent shoulder fans follow the deltoids. For robes, thinner
    # patches of satin and a narrower hem leave the upper sleeve exposed.
    for side, name in masks.pair():
        b = 'upper'+name
        for row in range(3 if armor else 2):
            for j in range(1, count//2+1):
                angle = tau/count*(j-.5 + .48*(row%2))
                def point(u,v,raised=0):
                    a = angle+u*pi/count
                    if armor:
                        y = .066-row*.052-v*.095 + .039*v*u*u
                        radius = .109+.012*row+.018*v + .014*(1-u*u)*v
                        radius += .012*sin(pi*v)
                    else:
                        y = .074-row*.045-v*.11 + .04*v*u*u
                        radius = .069+.028*row+.045*v + .023*sin(pi*v)
                        radius += .004*(1-u*u)
                    radius *= .6+.4*w
                    radius += raised
                    return (side*sin(a)*radius, y, cos(a)*radius)
                shade = (cloth.blend(d,g,.26+row*.036) if armor else
                         cloth.blend(c,k,.41+.12*row))
                grid = [[point(u,v) for u in np.linspace(-1,1,7)]
                        for v in np.linspace(0,1,7)]
                m.grid(b, grid, shade, .65 if armor else .24)
                m.tube(b, [point(u, .979,.0008) for u in np.linspace(-1,1,8)],
                       .0022,g,.69,5)
                m.tube(b,[point(0,v,.0006) for v in np.linspace(.34,.99,6)],
                       [.0004,.0016,.0026,.0022,.0014,.0003],g,.59,5)
                if armor or rich:
                    m.ball(b,point(0,.725,.0013),.0044,
                           g if (row+j)%3 else stone,.52,seg=6,rings=4)

    # Laced collar: paired cords, sinking slightly away from each shoulder.
    # Each side is one suspended mesh instead of separate floating ornaments.
    for s, name in masks.pair():
        a = np.linspace(0,1,35)
        x = s*(.086+.12*a)*w
        y = .428-.024*a-.047*np.sin(pi*a)
        z = .062+.056*np.sin(pi*a)+.032*a
        z = z*w+(.033 if armor else .013)
        for direction in (-1,1):
            m.tube('chest',np.stack((x,y+direction*.0031*np.sin(13*pi*a),
                   z+direction*.0031*np.cos(13*pi*a)),axis=1),.0027,
                   g if direction==1 else k,.55,5)
        for idx in (7,14,21,28):
            p = (x[idx], y[idx]-.006, z[idx]+.0015)
            m.ball('chest',p,(.005,.007,.005),g,.72,seg=7,rings=5)


def _restraints(m,n):
    """Belt pendants cut as pierced jade discs and suspended glazed drops."""
    c,d,k,g,jade,w,_ = cloth.CUTS[n]
    for s,name in masks.pair():
        tag = 'pendent'+name
        r = .032 if n in cloth.GUARDS else .025
        m.ring(tag,(0.,-.021,0),.017,.0036,g,.74,rot=(0.,35*s,0.),seg=18)
        m.ring(tag,(0.,-.057,0.),r,.0065,jade,.32,seg=32)
        for radius in (r-.005,r+.005):
            m.ring(tag,(0.,-.057,.0045),radius,.0015,g,.68,seg=26)
        for i in (-1,0,1):
            x = i*r*.59
            y = -.057-r+.005*abs(i)
            m.tube(tag,[(x,y,0),(x*1.19,y-.018,0),(x*1.34,y-.056,0)],
                   .0021,g,.61,5)
            m.ball(tag,(x*1.26,y-.036,0),(.005,.008,.005),jade,.33,seg=8,rings=5)
            m.ball(tag,(x*1.34,y-.06,0),(.004,.005,.004),g,.66,seg=7,rings=4)
            for t in (-1,0,1):
                m.tube(tag,[(x*1.34,y-.063,0),(x*1.34+t*.0035,y-.078,.003),
                            (x*1.5+t*.005,y-.11+.004*abs(i),.007)],
                       [.0012,.003,.0024],k,.15,6)


def _eyes(m,n):
    if n in (7,10):
        return
    d = masks.Clay(m)
    heavy = n in masks.HEAVY
    gentle = n in masks.GENTLE
    width = 30 if heavy or n==9 else 26
    slope = 4.8 if n in (3,6,8,9,12,14,16) else -2 if n in masks.ELDER else 2.4
    for s, name in masks.pair():
        # Individual tapered strokes follow the same eyelid as the ink line.
        lid = d.on('lid'+name)
        for a in np.linspace(-.47,.97,15):
            x = 48.+a*width
            r = (1.-a*a)**.85
            y = a*slope+r*(11 if heavy else 8)
            z = masks.front(n,x,y)+5.3+r*7.6
            reach = (4.8 if gentle else 3.)*(.95+.52*a)
            lid.pipe([(s*x,y,z),(s*(x+.6),y+.48*reach,z+1.54),
                      (s*(x+2.7),y+reach,z+1.2)], [.61,.43,.025],masks.INK,s=4)
        # Iridescent secondary highlight at the lower rim of the iris.
        depth = masks.front(n,48.,0.)+12.8
        d.on('iris'+name).ball((s*48+2.,-3.6,depth+4.3),
                              (1.35,.73,.51),'f7db8f',1.21,s=7)


def build(m,n):
    loom = _Loom(m,n)
    masks.build(loom,n)
    cloth.build(loom,n)
    _mantle(m,n)
    _restraints(m,n)
    _eyes(m,n)


@lru_cache(None)
def _knuckles(n):
    """Recover joint centres from the same patterns used to cut the hands."""
    class Markers(Model):
        def tube(self,bone,points,*args,**kwargs):
            if bone.startswith('digit'):
                self.lines[bone] = np.array(points)
        def mesh(self,*args,**kwargs):
            pass
    m = Markers()
    m.lines = {}
    for s,side in masks.pair():
        cloth.fingers(m,n,side,s)
    return m.lines


def _at(p, rot):
    return T(*p) @ rot @ T(*(-np.array(p)))


# Weight of effort, axial counterturn, head lead, release, hand inflection.
# A measured petition differs from a downward chop even at equal cue times.
_ACTION = (
    (.74, -4, -5, 1., .81), (.51,  5,  9, .56, .64), (.93, -7, -8, 1., .86),
    (.30, -3,  6, .51, .5), (.34,  3, -7, .64, .65), (.64,  7,  6, .74, 1.),
    (1., -11, -8, 1., .81), (.95,  4,  9, .92, .75), (.26, -2,  0, .30, .19),
    (1.,  -8,-10, 1., 1.),  (.89,  6,  6, .91, .89), (1.,  -2,  0, .98, .68),
    (.33, -3,  2, .48, .25),(.55,  5, -7, .65, .85), (.47, -4,  6, .54, .63),
    (.82,  9, -9, .91, 1.), (.48, -4,  8, .61, .65), (.70, -7, -6, .76, .69)
)


def _feet(n,t,b):
    """The support foot is exactly stationary during each weight transfer."""
    large = n in (1,3,7,8,10,11,14,16,18)
    stride = .22 if large else .13
    offset = sin(.6*n)*.027
    step = ease(.32,1.24,t)
    plant = ease(2.23,2.94,t)
    recover = ease(4.48,5.61,t)
    for s,k in masks.pair():
        travel = (step-.72*recover if s < 0 else .79*plant)
        lift = sin(pi*step)+.68*sin(pi*recover) if s < 0 else .72*sin(pi*plant)
        roll = 9*(sin(tau*step)-.6*sin(tau*recover)) if s < 0 else 7*sin(tau*plant)
        if n == 12:
            travel = lift = roll = 0.
        foot = T(s*(.163+.067*travel)+offset, .094+.075*lift,
                 -.051*s+stride*(travel-.33)) @ Y(s*(15+8*travel)) @ X(roll)
        b['foot'+k] = foot
        top, ank = p3(b['hips'],s*.123), p3(foot)
        knee = solve(top,ank,np.array([.26*s,0,1]),.415,.386)
        b['thigh'+k] = segment(top,knee,.415,[0,0,1])
        b['shin'+k] = segment(knee,ank,.386,[0,0,1])


def _arms(n,t,b,prep,hit,rebound,strength):
    for s,k in masks.pair():
        S = p3(b['chest'],.245*s,.366)
        wrist = b['hand'+k]
        # Additional wrist flexion about the palm rather than the wrist:
        # fingers keep their contact with the tool during recovery.
        loose = k not in cloth.HOLD[n-1] and n not in (9,11,13,16)
        flex = (8. if loose else 1.25)*strength
        wrist = wrist @ T(0,-.084) @ R(flex*(prep-.53*hit+.67*rebound),
                     1.8*sin(t*2.7+n)*strength, s*flex*(.6*prep-rebound)) @ T(0,.084)
        b['hand'+k] = wrist
        W = p3(wrist)
        # Clavicle protraction on a long reach. A moving outward pole
        # keeps the bent sleeve outside the ribs, including at deep bows.
        reach = W-S
        S += norm(reach)*min(.055,max(0.,np.linalg.norm(reach)-.59)*.61)
        pole = np.array([s*(.73+.17*prep),-.93,-.57])
        E = solve(S,W,pole,.32,.296)
        plane = norm(np.cross(E-S,W-E))
        # Rotation follows the elbow plane through overhead gestures.
        b['upper'+k] = segment(S,E,.32,np.cross(plane,E-S))
        b['fore'+k] = segment(E,W,.296,np.cross(plane,W-E))


def _digits(n,t,b,prep,hit,rebound,inflect):
    marks = _knuckles(n)
    for s,k in masks.pair():
        closed = k in cloth.HOLD[n-1]
        for i in range(5):
            digit = 'digit'+k+str(i)
            pts = marks[digit]
            grip = b[digit]
            amount = .13 if closed else .38 if n in (9,13,16) else 1.
            curl = amount*inflect*(6.+3.2*i)*(prep-.42*hit+.58*rebound+
                              .34*sin(3.1*t+.37*i+n+s))
            if i == 4:
                middle = grip @ _at(pts[2], X(-curl*.57))
            else:
                middle = grip @ _at(pts[2], Z(-s*curl))
                b['tip'+digit] = middle @ _at(pts[4], Z(-s*curl*.66))
            b['mid'+digit] = middle


def _lag(n,t,b,cues,power):
    for s,k in masks.pair():
        # Eulerian wind with delayed waves down the cloth and hair. Each
        # link inherits its predecessor's pivot, including on crouched poses.
        for name,heights in _HINGE.items():
            m = b[name+k]
            hair = name in ('tress','beard')
            for i,h in enumerate(heights):
                dt = t-(i+1)*(.071 if hair else .101)
                ring = sum(sin(8.*(dt-q))*exp(-max(0,dt-q)*2.3)
                           for q in cues if dt>q)
                wind = sin(dt*3.47+.42*n+.47*s)
                gust = .51*wind+power*ring
                if name == 'beard':
                    origin = (0,-h,.145)
                    rot = R(-2.3*gust,0,1.28*wind)
                elif name == 'tress':
                    origin = (s*.132,-h,-.082)
                    rot = R(2.6*gust,.61*s*wind,.8*wind)
                elif name == 'tie':
                    origin = (s*.12,-h,.234)
                    rot = R(-2.8*gust,1.8*wind,1.54*wind)
                else:
                    origin = (0,-h,0)
                    rot = R(.83*gust,.46*wind,s*.57*gust)
                m = m @ _at(origin,rot)
                b[name+k+str(i)] = m
        # Pivot near the waist, clear of the skirt during a knee bend.
        w = cloth.CUTS[n][5]
        sw = sum(sin(8.7*(t-q))*exp(-max(0,t-q)*1.79) for q in cues if t>q)
        b['pendent'+k] = (b['skirt'] @ T(s*.144*w,-.014,.166*w+.026)
                       @ R(-17.-power*16.*sw+4.*sin(3*t+n),s*28.,
                           s*(3.2+power*7.*sw)+4.*sin(3.4*t+s)))


def pose(n,t):
    """Sample the six-second action statelessly, also for non-monotonic cuts."""
    power,turn,look,fall,inflect = _ACTION[n-1]
    cues = (1.5,4.5) if n==12 else (1.5,3.) if n==3 else (3.,)
    def pulse(delay,width):
        return sum(bell(t,q+delay,width) for q in cues)
    prep, hit, after = pulse(-.57,.35), pulse(.02,.19), pulse(.26,.27)
    recoil = after-.55*pulse(.62,.32)
    # Slow into the backswing, accelerate to the exact contact frame.
    clock = t+power*sum(.41*(t-q)*bell(t,q,.45) for q in cues)
    b = skeleton(n,clock)
    weight = (bell(t,.79,.37)-bell(t,2.59,.33)+.71*bell(t,5.,.45)) if n!=12 else 0.
    shift = T(.033*weight,-power*(.019*prep+.013*after)+.004*sin(t*3.2+n),
              power*(.009*hit-.014*prep))
    b['hips'] = shift @ b['hips']
    b['skirt'] = shift @ b['skirt']
    _feet(n,t,b)
    breath = sin(2.63*t+.7*n)
    lean = R(power*(-3.4*prep+2.64*recoil)+.53*breath,
             turn*(prep-.35*hit-.51*recoil),-1.8*weight)
    trunk = shift @ _at(p3(b['chest']),lean)
    b['chest'] = trunk @ b['chest']
    b['head'] = trunk @ b['head'] @ R(.75*breath+power*(2.4*prep-3.2*recoil),
                look*(pulse(-.31,.29)-.42*after), .55*sin(3.3*t+n))
    _arms(n,t,b,prep,hit,recoil,power)
    masks.animate(n,t,b)
    cloth.animate(n,t,b)
    _digits(n,t,b,prep,hit,recoil,inflect)
    _lag(n,t,b,cues,fall)
    # The eyes arrive before the chin. A small independent movement of the
    # inner brow and a narrowing of the lids communicate effort afterwards.
    for s,k in masks.pair():
        dx = .00034*look*(pulse(-.43,.17)-.58*after)
        dy = -.0019*prep+.0014*recoil
        narrow = 1.-power*(.16*after+.085*prep*(1.+.41*s))
        b['arch'+k] = b['arch'+k] @ T(0.,.0018*s*(prep-recoil))
        if n not in (7,10):
            b['lid'+k] = b['lid'+k] @ scale(1.,narrow,1.)
            b['iris'+k] = b['iris'+k] @ T(dx,dy) @ scale(1.,narrow,1.)
    return b
