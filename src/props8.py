"""Embodied. Only objects carried by the cast enter the depth buffer.

All coordinates are metres. The hand, mouth and tool-tip transforms travel
with the performer. No distant counterparts, architecture or plinths.
"""
from math import sin, cos, pi
from bronze4 import T, X, Y, Z, axes, norm, np, p3, scale
import implements4 as relic

H, A, K = relic.HAND, relic.OTHER, relic.key
SILK, THREAD = 69, 33


def _strand(m, name, count, width, thickness, color, gloss):
    """One continuous skin. Compute normals on the straight neutral strip."""
    u = np.linspace(0., 1., count)[:, None]
    a = np.arange(20) * pi / 10
    xyz = np.stack(np.broadcast_arrays(width(u)*np.cos(a), u,
                                       thickness(u)*np.sin(a)), -1)
    m.grid(name+'0', xyz, color, gloss, True)
    rows = m.v[-1].reshape(count, len(a), 11)
    for i, row in enumerate(rows):
        row[:, 10] = m.bones.setdefault(name+str(i), len(m.bones))
    if name == 'ribbon':
        rows[:, [0, 10], 6:9] = (.93, .31, .088)


def _bend(b, name, count, path, twist):
    for i in range(count):
        u = i / (count-1)
        y = norm(path(u+.0001) - path(u-.0001))
        x = norm(np.cross(y, [0., 1., 0.]))
        basis = axes(x, y, np.cross(x, y))
        b[name+str(i)] = T(*path(u)) @ basis @ Y(twist(u)) @ T(0, -u)


def build(m, n):
    if n == 1:
        _strand(m, 'ribbon', SILK, lambda u:.006+.014*(1-u)+.027*np.sin(pi*u)**.78,
                lambda u:.005*(1-.8*u), 'c9100b', .32)
    elif n == 2:
        for side in (-1, 1):
            relic.shears(m, K(side+2), 1., side)
    elif n == 3:
        relic.bell(m, H, .338)
        m.rod(H, (0,-.09,0), (0,.073,0), .014, relic.RUST, .33)
        m.tube(A, [(0,-1.04,0),(-.018,-.65,0),(.026,-.36,.012),(0,0,0),(0,.31,0),
                   (.039,.442,.011),(.133,.519,.031),(.184,.503,.01),(.213,.41,-.023),
                   (.156,.369,-.04),(.105,.399,-.014)],
               [.029,.022,.035,.024,.026,.051,.043,.031,.023,.018,.003], relic.RUST,.42,seg=16)
        relic.bell(m.part(A, T(.136,.402,0)), A, .156, True)
        for y in (-1.027,-1.005,-.13,-.11,.10,.12,.30):
            relic.belt(m, A, y, .029, .006)
    elif n == 4:
        m.rod(H, (0,-.169,0), (0,.208,0), .0171, relic.BRASS, .7)
        for y in (-.157,-.122,.09,.119,.147):
            relic.belt(m, H, y, .023, .005)
        relic.pin(m, H, (0,-.184,0), .029, relic.JADE)
        relic.mirror(m.part(H,T(0,.29,0)), H, .152)
    elif n == 5:
        relic.steamer(m, H, True)
        relic.steamer(m, A)
    elif n == 7:
        relic.sword(m.part(H,scale(1.,.86,1.)), H)
    elif n == 8:
        for i in range(21):
            relic.ellipse(m,K(i),0,0,0,.035,.052,.011,
                          relic.SILVER if i%3 else relic.IRON,.74,samples=28)
    elif n == 9:
        relic.lathe(m,H,[(0,.004),(.008,.078),(.018,.086),(.031,.049),(.059,.057),
                        (.086,.154),(.134,.179),(.134,.158),(.085,.041)],relic.BRASS,.91,52)
        m.rod(H,(0,.086,0),(0,.115,0),.149,'ff812b',1.54,seg=44)
        for r,y in ((.08,.01),(.144,.082),(.178,.128)):
            relic.belt(m,H,y,r,.007,relic.LIGHT)
        relic.flame(m,K(0),.149)
    elif n == 11:
        # The inscribed stone rides on the shoulders, including its little bell.
        block = m.part('chest', T(0,.493,-.357) @ X(-13))
        block.box(H,(0,0,0),(.566,1.049,.238),relic.STONE,.22)
        block.box(H,(0,.522,0),(.634,.122,.29),relic.OXIDE,.41)
        block.box(H,(0,-.5,0),(.64,.125,.32),relic.OXIDE,.41)
        for side in (-1,1):
            block.box(H,(.229*side,0,-.129),(.027,.942,.037),relic.BRASS,.67)
        for j in range(9):
            block.box(H,(0,.345-j*.085,-.129),(.24-.101*(j%2),.022,.02),relic.GOLD,.73)
        relic.bell(block.part(H,T(.31,.431,0)),H,.216,True)
    elif n == 12:
        relic.lathe(m,H,[(-.575,.001),(-.571,.079),(-.531,.089),(-.426,.072),(-.309,.04),
                         (-.19,.028),(.245,.028),(.321,.037),(.41,.072),(.516,.088),
                         (.565,.061),(.585,.002)],'875033',.33,48)
        for y,r in ((-.439,.077),(-.301,.041),(.309,.033),(.44,.083),(.47,.087)):
            relic.belt(m,H,y,r,.006)
    elif n == 13:
        relic.folded(m,H,.207,1.58)
    elif n == 14:
        relic.lantern(m.part(H,T(0,-.341,0)),H,.149,1.89)
    elif n == 15:
        m.rod(H,(0,-.122,0),(0,.257,0),(.009,.003),relic.LIGHT,.89)
        relic.ellipse(m,H,0,-.143,0,.012,.039,.004,relic.GOLD)
        _strand(m,'thread',THREAD,lambda u:.003,lambda u:.003,relic.LIGHT,1.57)
    elif n == 16:
        for j in range(18):
            petals = []
            for f in np.linspace(0.,1.,17):
                half = .058*sin(pi*f)**.81+.0002
                petals.append([(q*half,f*.221,.051*sin(f*pi*.79)+.011*q*q*sin(pi*f))
                               for q in np.linspace(-1,1,9)])
            m.grid(K(j),petals,relic.VERMILION if j%2 else relic.WICK,1.58)
            m.tube(K(j),[p[0] for p in petals]+[p[-1] for p in reversed(petals)],
                   .0024,relic.LIGHT,1.83,seg=6,closed=True)
        relic.flame(m.part(H,T(0,.059,0)),H,.185)
    elif n == 17:
        relic.coin(m.part(H,T(-.038,.068,.013)),H,.096)
    elif n == 18:
        relic.lathe(m,H,[(-.287,.001),(-.224,.028),(-.18,.029),(-.163,.023),
                         (.322,.018),(.327,.001)],relic.INK,.37)
        relic.lathe(m,H,[(-.317,.001),(-.24,.029),(-.193,.029)],relic.RED,.34)
        for y,r in ((-.19,.028),(-.159,.024),(.111,.022),(.284,.018),(.314,.02)):
            relic.belt(m,H,y,r,.0045)
        relic.pin(m,H,(0,-.311,0),.008,relic.RED)
        relic.ledger(m.part(A,T(0,.103,0) @ X(-52)),A,.249,.324,.057,False)
    # Hanba (6) and the ox guardian (10) act with bare hands.


def animate(n, t, b):
    g, a = b[H], b[A]
    if n == 1:
        src = p3(b['mouth'])
        def path(u):
            return src + np.array([-.72*u-.115*sin(8*u-3*t)*u,
                       .12*u+.14*sin(10*u-4*t)*u+.16*u*relic.ease(t,1.,3.),
                       .36*sin(3.06*u)+.24*u])
        _bend(b,'ribbon',SILK,path,lambda u:14+75*u*sin(8*u+3*t))
        b['spark'] = b['mouth']
    elif n == 15:
        # Stitch from the eye of the needle to the other hand. The thread
        # straightens with the reach instead of ending on a distant 3D disk.
        p, q = p3(g,0,-.161), p3(b['handL'],0,-.126)
        sag = max(.016, .249-.215*np.linalg.norm(p-q))
        def path(u):
            return (1-u)*p+u*q + 4*u*(1-u)*np.array([0.,-sag,.079+.019*sin(6*u-4*t)])
        _bend(b,'thread',THREAD,path,lambda u:0.)
        b['spark'] = g @ T(0,.257,0)
    elif n in (2,8,9,16):
        # Use only the hand mechanisms from the original action solver.
        part = {H:g, A:a}
        relic.animate(n,t,part)
        for i in {2:(1,3), 8:range(21), 9:(0,), 16:range(18)}[n]:
            b[K(i)] = part[K(i)]
        b['spark'] = part['spark']
    elif n == 5:
        b['spark'] = a @ T(0,.143)
    elif n == 10:
        b['spark'] = b['head'] @ T(0,-.109,.23)
    else:
        offset = {3:(0,-.306,0),4:(0,.29,.012),7:(.179,.86*1.028,0),
                  12:(0,-.547,0),13:(.177,.083,0),14:(0,-.341,0),
                  17:(-.038,.068,.013),18:(0,-.317,0)}
        b['spark'] = g @ T(*offset.get(n,(0,0,0)))
