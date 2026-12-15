"""渡声 / The Crossing · wordless female chant, 84 s, 80 BPM.

Run locally with python src/score.py. VocalSet credits in audio/CREDITS.md.
Edit the cue functions at the bottom.  Times in seconds, pitches in MIDI note
numbers (D3 = 50).  One score beat lasts 18 picture frames at 24 fps.
"""
from pathlib import Path
import sys, wave
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '.lib'))
import numpy as np
from scipy import signal, ndimage

SR, DURATION, BEAT = 48000, 84, .75
N = SR * DURATION
PI2 = 2 * np.pi
R = np.random.default_rng(70918)
rand = R.uniform
db = lambda v: 10 ** (v / 20.)
hz = lambda k: 440 * 2 ** ((k-69)/12.)
sin, exp = np.sin, np.exp
def clock(length):
    return np.arange(round(SR*length), dtype='f') / SR
def noise(t):
    return R.standard_normal(len(t), dtype='f')
def freq(x, lo=0, hi=0, order=2):
    kind = 'band' if lo and hi else ('high' if lo else 'low')
    sos = signal.butter(order, [lo,hi] if lo and hi else lo or hi,
                        btype=kind, fs=SR, output='sos')
    return signal.sosfilt(sos, x).astype('f')
def wind(t, lo, hi, order=2):
    x = freq(noise(t), lo, hi, order)
    return x / (1.e-8 + x.std())
def wobble(t, rate=7):
    pts = np.arange(0, t[-1]+2/rate, 1/rate)
    return np.interp(t, pts, R.normal(size=len(pts))).astype('f')
def acc(rates):
    return np.cumsum(rates, dtype='d') / SR
def rise(t, s):
    k = np.clip(t/s, 0., 1.)
    return k*k*(3-2*k)
def gate(t, a, r):
    return rise(t, a)*rise(t[-1]-t, r)

# Two buses. Each instrument has its own distance and azimuth. dB values apply
# to the loudest 20 ms of the instrument before the stereo pan law.
direct = np.zeros((2,N), 'f')
send = np.zeros_like(direct)
def play(start, x, level, pan=0., room=.36):
    a = int(round(start*SR))
    power = np.add.reduceat(x*x, np.arange(0,len(x),960)).max()/960
    x = x * (db(level)/np.sqrt(power+1.e-14))
    if a<0:
        x, a = x[-a:], 0
    x = x[:N-a]
    z = slice(a,a+len(x))
    for j in (0,1):
        y = x * np.sqrt(.5 + (.5 if j else -.5)*pan)
        direct[j,z] += y
        send[j,z] += y*room

# BRONZE · inharmonic doublets with independent beating and decay
def bronze(s, key, amp, length, pan=0, heavy=False):
    t = clock(length)
    f = hz(key)
    x = np.zeros_like(t)
    series = ([.501,1,1.51,2.095,2.73,3.636,4.098,5.77,7.72,9.83] if heavy
              else [.5,1,1.202,1.995,2.507,3.04,3.969,5.481,7.18,8.28])
    for j,r in enumerate(series):
        a = [.46,1,.33,.40,.22,.29,.17,.16,.093,.07][j]
        shift = rand(.22,1.1)*(r**.36)
        q = PI2*(f*r*t + rand() - .021*r*exp(-t*13))
        decay = 1/(.40+.083*r) if heavy else 1/(.48+.097*r)
        x += a*exp(-t/decay)*(sin(q)+.68*sin(q+PI2*(shift*t+rand(-.2,.2))))
    x += .6*wind(t, f*1.7, min(15000,f*14))*exp(-40*t)
    play(s, x*gate(t,.011 if heavy else .004, min(.72,length*.29)), amp, pan, .70)

# SILK · the pluck position nulls individual partials. Separate attack and
# residual sustain, with a left-hand pitch turn after the initial decay.
def silk(s, key, amp, length=2.4, pan=-.3, turn=0.):
    t, f = clock(length), hz(key)
    pos = rand(.112,.24)
    ph = f*(t - .00023*exp(-t*51) +
            .000104*sin(PI2*4.7*t)*rise(t,.46) +
            turn*.053*acc(rise(t-.19,.18)*rise(.81-t,.23)))
    x = np.zeros_like(t)
    for j in range(1,min(29,int(11500/f))):
        a = sin(j*np.pi*pos) / j**1.19
        body = 1+1.5*exp(-((f*j-480)/110)**2)+.9*exp(-((f*j-1050)/180)**2)
        sustain = .41*exp(-(1.12+.245*j)*t)+.59*exp(-(5+.81*j)*t)
        x += a*body*sin(PI2*j*ph*(1+.000033*j*j))*sustain
    x += exp(-62*t)*(.13*wind(t,1600,6800)+.26*wind(t,210,820))
    play(s,x*gate(t,.002,min(.32,length*.33)),amp,pan,.49)

def reed(s, key, length, amp, pan=.15, slide=-.68):
    t, f = clock(length), hz(key)
    breath = gate(t,.176,min(.36,length*.3)) * (.96+.073*wobble(t,9))
    vibr = .0054*sin(PI2*(4.58*t+.17*t*t))*rise(t,.55)
    ph = PI2*f*acc(1+slide*.057*exp(-t*19)+vibr+.00138*wobble(t,31))
    air = wind(t, f*.95, f*1.08, 3)
    x = (sin(ph)+.36*sin(2*ph+.17)+.105*sin(3*ph+1.33)+.058*sin(4*ph))
    x += .041*wind(t,1300,3900) + .085*air + .065*sin(ph)*wind(t,30,130)
    x *= breath
    x += .067*wind(t,700,3800)*exp(-t*11)*rise(t,.05)
    play(s,x,amp,pan,.78)

# ENSEMBLE · unison players with individual pitch drift and bow pressure,
# moving between soft and forte spectra.  Three resonant bodies.
def consort(s, key, length, amp, pan, kind='bow', a=.48, r=.54, swell=0.):
    t, f = clock(length), hz(key)
    # Standing waves are tabulated for a single period. Limit all harmonics
    # below Nyquist, including on the highest violin and the widest vibrato.
    tab = 2048
    grid = np.arange(tab) * PI2/tab
    color = {
        'bow':[(420,180,1.2),(1010,280,1.1),(2430,520,1.5)],
        'horn':[(330,160,1.4),(720,310,1.3),(1360,280,.65)],
        'vowel':[(540,106,4.),(870,140,2.45),(2460,290,.69)]
    }[kind]
    wave_a, wave_b = np.zeros(tab),np.zeros(tab)
    for j in range(1,min(83,int(14900/f))):
        w = j*f
        power = (1 if kind!='vowel' else .28) + sum(g*exp(-((w-c)/b)**2) for c,b,g in color)
        spec = power/j**(.86 if kind=='bow' else .99)
        partial = sin(grid*j+rand(-1.1,1.1))*spec
        wave_a += partial * exp(-w/(1650 if kind=='bow' else 870))
        wave_b += partial * exp(-w/(5200 if kind=='bow' else 2850))
    wave_a = np.append(wave_a,wave_a[0]).astype('f')
    wave_b = np.append(wave_b,wave_b[0]).astype('f')
    x = np.zeros_like(t)
    p = rise(t,a) * rise(t[-1]-t,r)
    bright = p*(.29+.54*swell*t/length + .04*wobble(t,7))
    for j in range(5):
        vibr = rand(.0019,.0069)*sin(PI2*(rand(4.1,5.7)*t+rand()))*rise(t,.43)
        bend = rand(-.016,-.003)*exp(-16*t) + (j-2)*.00152
        idx = tab*(rand()+f*acc(1+bend+vibr+.0011*wobble(t,8)))
        k = idx.astype('i')
        alpha = (idx-k).astype('f')
        k &= tab-1
        soft = wave_a[k]*(1-alpha)+wave_a[k+1]*alpha
        loud = wave_b[k]*(1-alpha)+wave_b[k+1]*alpha
        x += (soft+(loud-soft)*bright) * (.96+.067*wobble(t,12))
    if kind=='bow':
        x += (.083*wind(t,1700,5400) + .029*wind(t,5200,9800))*x.std()
    if kind=='horn':
        x = np.tanh(x*(.38+.43*bright))
    play(s,x*p*(1+swell*(t/length-.5)),amp,pan,.64 if kind=='vowel' else .44)

def chord(s, keys, length, amp, kind='bow', attack=.56, release=.58, swell=.24):
    for i,k in enumerate(keys):
        p = (0,-.38,.42,-.56,.61,-.21)[i]
        consort(s+rand(0,.025),k,length,amp-i*1.13,p,kind,attack,release,swell)

# SKIN AND WOOD · a large membrane, a tight shell and one small hardwood block
def drum(s, amp, f=48, pan=0., big=True):
    t = clock(2.25 if big else .82)
    ph = PI2*f*(t - .094*exp(-t*8) - .017*exp(-t*78))
    x = np.zeros_like(t)
    for j,r in enumerate([1,1.494,1.961,2.413,3.23,4.69,5.71,8.44]):
        x += (sin(r*ph + rand()) * exp(-t*(1.55 if big else 4.3)*r**1.23)
              * [1,.42,.39,.33,.29,.2,.16,.099][j])
    x += .75*exp(-t*36)*wind(t,130,560)+.47*exp(-t*105)*wind(t,900,5900)
    x = np.tanh(.98*x)
    play(s,x*gate(t,.002,.15),amp,pan,.41)

def wood(s, amp, pan=.48, f=419):
    t = clock(.35)
    x = .51*wind(t,1100,5400)*exp(-t*170)
    for j in (1.,1.662,2.226,4.13):
        x += sin(PI2*f*j*t)*exp(-t*22*j)/np.sqrt(j)
    play(s,x*gate(t,.001,.047),amp,pan,.6)

# LOCATION SOUND · water, dry paper, stone, breath and metal
def drop(s, f, amp, pan=0., space=.36):
    t = clock(.56)
    x = np.zeros_like(t)
    for mult, delay, intensity in [(1.,0.,1.),(2.12,.011,.34),(.67,.026,.29)]:
        d = np.maximum(0.,t-delay)
        ph = PI2*f*mult*(d+.47*d*d-.0045*exp(-86*d))
        x += intensity*sin(ph)*rise(d,.0027)*exp(-d*27)
    x += .44*wind(t,1900,8100)*exp(-t*61)*rise(t,.001)
    play(s,x*gate(t,.0008,.038),amp,pan,space)

def air(s, length, amp, pan, lo, hi, attack=.26, release=.4, rough=.15, room=.33):
    t = clock(length)
    x = wind(t,lo,hi,3)*gate(t,attack,release)*(1+rough*wobble(t,14))
    play(s,x,amp,pan,room)

def tide(s, length, amp, pan):
    air(s,length,amp,pan,225,1860,.58,.48,.39)
    air(s+.05,length,amp-4.,pan*.8,2600,8000,.72,.64,.48)
    for _ in range(round(length*28)):
        u = rand(0.,length)
        drop(s+u,rand(475,3520),amp+rand(-15,-5)+20*np.log10(.02+sin(np.pi*u/length)),
             np.clip(pan+rand(-.41,.41),-.9,.9),.19)

def rush(end, length, amp, pan):
    air(end-length,length+.21,amp,pan,65,420,length,.22,.15,.5)
    air(end-.68*length,.68*length+.084,amp-4.,-.58*pan,500,6200,.67*length,.094,.18,.36)

def surge(s, length, amp, root):
    t = clock(length)
    q = PI2*hz(root)*(t-.18*exp(-t*3.6))
    x = sin(q)+.43*sin(2*q+.22)+.16*sin(3*q)
    x += .3*wind(t,34,118)
    play(s, x*gate(t,.15,length*.77), amp, 0.,.2)

def gate_sound():
    for p in (-.63,.63):
        air(4.58,4.41,-31,p,47,227,1.62,1.58,.39)
        t=clock(3.74)
        # Two opposed stone doors scrape along their sills.
        grit = np.abs(wobble(t,36))**1.36
        q = PI2*acc(1.4*rise(t,2.)+2.3+.57*wobble(t,3))
        scrape = wind(t,120,380,3)+.38*wind(t,690,3410)
        play(4.73,scrape*grit*(1+sin(q))*gate(t,.42,.64),-31,p,.48)

def leaves():
    for i in range(21):
        s = 16.47+i*.227-.0027*i*i
        p = -.8+i*.076
        d = rand(.11,.29)
        air(s,d,rand(-40,-32),p,930,7560,d*.65,d*.31,.46)
        air(s+.64*d,.069,-41,p,174,641,.007,.06,.3)
    # The bristles split, drag, then lift.
    for s,d,p in [(21.01,.33,-.38),(21.41,.5,.11),(22.04,.84,.5)]:
        air(s,d,-33,p,1260,5710,.041,.14,.58)
        air(s,d,-35,p,190,560,.031,.1,.6)
    drop(23.21,726,-29,.35)

def threshold():
    for p in (-.73,.73):
        air(-1.,10.4,-42,p,123,1240,2.,2.2,.2)
        air(-.9,5.1,-45,p,3100,9260,1.27,1.36)
    for s,f,p in [(.14,2253,-.47),(.71,1534,.68),(1.88,2091,.33),(2.37,3430,-.65)]:
        drop(s,f,-39,p)
    silk(.24,50,-30,3.4,-.27)
    rush(3.,.46,-39,-.31)
    drop(3.,659,-22,.0,.72)
    tide(2.91,.84,-36,-.18)
    bronze(3.11,65,-33,3.12,.29)
    rush(4.5,1.26,-31,.44)
    drum(4.5,-19,43)
    bronze(4.53,50,-25,7.4,-.13,True)
    surge(4.56,4.1,-25,26)
    gate_sound()
    chord(4.43,[38,45],5.28,-30,'bow',2.03,1.4)
    tide(8.57,3.21,-33,-.38)
    tide(10.33,2.34,-34,.57)
    silk(9.01,50,-26,3.4,-.31,.83)
    silk(10.52,57,-29,2.5,.25)
    rush(12,1.49,-31,.31)

def registry():
    drum(12,-19,50)
    surge(12,3.9,-25,26)
    bronze(12.09,57,-29,5.9,.26,True)
    chord(11.91,[38,45,53],4.96,-28,'bow',.6,1.03)
    tide(15.9,.85,-38,.47)
    leaves()
    chord(16.38,[34,41,50],3.27,-30,'bow',.58,.76)
    chord(19.45,[36,43,50],2.16,-30,'bow',.32,.71)
    for i,key in enumerate([62,69,74,77,69,64,62,57,60,67,74,79]):
        silk(16.5+BEAT*i*.5+rand(-.009,.01),key,-33-i%3,1.43,.24-.48*(i%2))
    wood(21.0,-29,.36)
    silk(21.03,50,-25,2.27,-.4,-1.32)
    rush(24.,1.37,-28,-.38)
    for s,f in [(24.,43),(25.5,55),(27.,39)]:
        drum(s,-20,f)
        wood(s+.011,-29,rand(-.46,.46),rand(330,520))
    bronze(24.,45,-25,5.8,-.19,True)
    chord(24.,[33,40,50],3.74,-30,'horn',.25,1.36)
    for i,key in enumerate([81,76,74]):
        bronze(27.+i*.75,key,-35,3.23,.48-i*.43)
    air(27.32,2.63,-40,.18,490,4100,1.27,.71)
    rush(30.,1.12,-30,.19)
    surge(29.99,3.91,-24,26)
    bronze(30.02,50,-27,4.6,-.14,True)
    chord(29.96,[38,45],3.65,-28,'bow',1.21,.88)
    chord(32.91,[33,40,48,52,58],3.41,-29,'bow',2.4,.31,1.2)
    drum(33.,-20,49)
    for i in range(8):
        drum(33.+i*.375,-32+i*.74,rand(82,101),.35*(-1)**i,False)
    rush(36.,2.87,-26,-.45)

def descent():
    # Six bars. Each impact is aligned with one descent through the shaft.
    bass = [38,34,36,31,34,33]
    chords = [[50,57,65],[46,53,62],[48,55,62],
              [43,50,58],[46,53,62],[45,52,58]]
    for bar,root in enumerate(bass):
        s = 36.+3*bar
        chord(s-.061,chords[bar],3.32,-30.6+bar*.51,'bow',.17,.39,.38)
        chord(s-.036,[root,root+7],3.27,-27+bar*.41,'horn',.27,.52,.53)
        surge(s,3.19,-24,root-12 if root>=33 else root)
        for j,i in enumerate([0,1,3,4,5,6,7]):
            key = root+[12,19,24,12,19,24,19][j]
            consort(s+i*.375+rand(-.006,.006),key,.393,-31-bar*.08,
                    -.32 if i%2==0 else .41,'bow',.046,.26)
        for j in ([0,2] if bar<3 else range(4)):
            t = s+j*BEAT
            drum(t,-19 if j==0 else -21, [45,58,51,69][j],-.09+.06*j)
            wood(t+.008,-28,.46*(-1)**(j+bar),rand(360,630))
            if j==0 or bar>=4:
                bronze(t+.018,root+31+(j%2)*5,-30,1.43,.39*(-1)**bar)
        for j in ([1.5,3.25,3.5] if bar%2==0 else [.75,1.5,2.5,3.5,3.75]):
            drum(s+BEAT*j,-27+rand(-1,1),rand(75,112),rand(-.56,.56),False)
        rush(s+2.98,.84+bar*.13,-32+bar*1.09,.56*(-1)**bar)
    for p in (-.6,.6):
        air(51.,3.1,-30,p,507,5702,3.,.1,.23)
    cut = round(54.*SR)
    env = rise(clock(.125)[::-1],.125)
    for bus in (direct,send):
        bus[:,cut-len(env):cut] *= env
        bus[:,cut:] = 0

def return_home():
    drop(54.12,588,-27,.05,.79)
    bronze(54.44,50,-31,8.24,-.26,True)
    air(54.71,8.5,-41,.37,230,2500,2.91,2.37,.24)
    chord(55.12,[38,45],5.51,-34,'bow',2.6,1.28)
    chord(59.74,[34,41,50],5.21,-31,'bow',.74,.89)
    for j,k in enumerate([50,57,65,69,74,77]):
        silk(60.+j*.75,k,-32,2.4,-.32+j*.07)
    bronze(64.52,74,-34,2.78,-.31)
    tide(64.46,1.74,-34,.24)
    tide(65.13,2.23,-33,-.24)
    silk(65.26,62,-30,2.6,-.24,.6)
    drop(66.79,987,-30,.24)
    chord(66.27,[33,40,52],3.1,-30,'bow',2.63,.24,.9)
    rush(69.,1.93,-28,.35)
    drum(69.,-18,49)
    bronze(69.,50,-24,5.93,.06,True)
    surge(69.,4.81,-23,26)
    chord(68.87,[38,45,53],3.47,-26,'bow',.36,.53,.58)
    chord(71.91,[34,41,50],1.93,-26,'bow',.24,.38)
    chord(73.43,[38,45,52],2.54,-26,'bow',.27,1.13)
    chord(68.99,[38,50],5.84,-28,'horn',.47,.92)
    for i,k in enumerate([62,69,76,77,74,72,69,62]):
        s = 69.+i*.75
        silk(s,k,-31,1.21,-.43+.12*i)
        if i in (2,4,6):
            drum(s,-22,53)
    for p in (-.7,.7):
        air(74.14,8.68,-42,p,520,2950,1.4,3.48,.26)
    tide(74.88,1.13,-36,.21)
    drop(75.+28/24,659,-23,-.12,.54)
    drop(78.72,984,-34,.4,.57)
    rush(79.5,.61,-38,.28)
    bronze(79.5,50,-26,4.44,-.11,True)
    surge(79.53,4.05,-27,26)
    silk(79.61,74,-32,3.11,.26)

def voices():
    from chant import sing
    orchestra=sys.modules[__name__]
    # One cry across the water. Notes are times within one breath and
    # MIDI keys. The third number, if present, is a dynamic in dB.
    solo=[
        (.48,3.99,'1uo',-21,[(0,62,-3),(1.26,65),(1.99,64,-2),(2.54,62,-3)]),
        (4.40,8.91,'1oa',-17,[(0,69,-2),(1.55,72),(2.47,69,-1),(3.18,67,-2),(3.65,65,-3)]),
        (9.36,11.75,'1ou',-20,[(0,65),(1.01,64),(1.38,62,-2)]),
        (11.92,16.34,'1oa',-15.6,[(0,69,-3),(.69,72,-1),(1.52,74),(2.95,72,-1),(3.38,69,-2)]),
        (16.68,20.94,'1ao',-17.8,[(0,65),(1.3,62,-2),(2.25,65,-1),(2.82,67),(3.6,64,-2)]),
        (21.42,23.65,'1uo',-21,[(0,62),(1.51,57,-4)]),
        (23.97,26.86,'1o',-16.9,[(0,64,-1),(.78,65),(1.49,64),(2.14,60,-1)]),
        (27.21,29.89,'1au',-18.5,[(0,62,-3),(.62,65),(1.17,64,-2),(1.66,62,-1)]),
        (30.31,35.88,'1oa',-16.8,[(0,62,-2),(1.22,65),(1.98,69),(2.70,70),(3.21,69),(4.34,64,-1)]),
        (35.96,41.78,'1a',-15.7,[(0,69),(1.56,72,-1),(2.95,74),(4.43,72,-1),(4.88,69,-1)]),
        (41.99,47.68,'1oa',-15.8,[(0,67),(1.45,69),(2.21,72),(3.0,70),(3.75,69,-2),(4.14,67),(4.56,65,-1)]),
        (47.91,54.,'1a',-14.7,[(0,70,-2),(.78,72,-1),(1.58,74),(2.66,77),(3.13,76,-1),(4.55,77),(4.88,76),(5.47,81,1)]),
        (54.91,59.91,'1uo',-19.2,[(0,62,-4),(1.75,65),(2.71,64,-1),(3.58,62,-2)]),
        (60.14,64.38,'1ao',-17.4,[(0,69),(1.19,70), (1.53,69),(2.33,65,-1),(3.1,62,-2)]),
        (64.89,68.67,'1ou',-19,[(0,65,-2),(.89,64),(1.91,62,-1),(2.69,64)]),
        (68.9,75.46,'1oa',-14.8,[(0,69,-2),(.49,72),(1.04,74),(1.68,77),(2.95,74),(3.95,72),(4.63,69),(5.52,74,-3)]),
        (76.63,82.71,'1ou',-20.3,[(0,65,-1),(.67,64),(1.38,62),(2.88,57,-3),(4.24,62,-4)])]
    for a,b,key,level,m in solo:
        tender=a<4 or 54<a<60 or a>=75
        sing(orchestra,a,b,key,m,level-(3.6 if tender else 2.1),pan=-.035,room=.38 if tender else .56,
             vib=.21 if tender else .274,attack=.24 if tender else .121,
             end=.119 if b==54 else (.7 if tender else .32))
    # The answering voices have different registers, entrance delays, breath
    # lengths and independent vibrato. The stone chamber carries the last note.
    echoes=[
        (2.72,7.81,'3u',-27,[(0,57),(1.85,62)]),
        (4.63,9.35,'5o',-26,[(0,62),(2.12,57)]),
        (8.05,11.36,'3o',-27,[(0,69),(1.67,65)]),
        (12.07,16.89,'3oa',-23,[(0,65),(1.36,69),(2.91,65)]),
        (12.31,17.04,'5uo',-25,[(0,57),(1.28,62)]),
        (16.54,20.94,'5u',-26,[(0,58),(2.91,60)]),
        (19.49,22.46,'3o',-27,[(0,67),(1.6,65)]),
        (23.86,27.18,'3o',-24,[(0,57),(1.61,57)]),
        (24.17,27.01,'5a',-25,[(0,69),(1.3,64)]),
        (28.31,32.21,'5u',-28,[(0,57),(1.69,62)]),
        (30.05,35.95,'3o',-24.2,[(0,69),(2.92,67),(3.6,64)]),
        (32.77,36.47,'5oa',-23,[(0,57),(2.49,60),(3.2,62)]),
        (36.05,41.92,'5o',-22.3,[(0,62),(2.94,58),(4.53,62)]),
        (36.13,41.94,'3a',-23.3,[(0,65),(2.93,69),(4.35,65)]),
        (42.1,47.83,'3oa',-22.6,[(0,64),(1.49,67),(2.88,62),(4.48,58)]),
        (41.98,47.88,'5uo',-23,[(0,60),(3.06,55)]),
        (45.08,50.88,'5a',-25,[(0,74),(1.49,70),(3.01,65),(4.48,70)]),
        (47.94,53.98,'3oa',-21.5,[(0,65),(1.54,70),(3.14,69),(4.33,70),(5.24,69)]),
        (48.19,53.99,'5o',-22.8,[(0,58),(2.88,57),(4.62,64)]),
        (51.06,53.97,'3a',-25,[(0,76),(1.64,77),(2.24,76)]),
        (59.41,64.63,'5u',-26,[(0,57),(.61,58),(2.7,62)]),
        (60.58,65.4,'3o',-27,[(0,65),(1.97,62),(3.14,57)]),
        (66.12,69.25,'3u',-25.8,[(0,57),(1.79,64)]),
        (68.77,74.94,'5a',-22.8,[(0,62),(1.64,65),(3.33,62),(4.84,57)]),
        (69.06,75.41,'3oa',-21,[(0,65),(1.42,69),(2.95,70),(4.36,69),(5.24,65)]),
        (69.28,75.27,'5o',-25,[(0,57),(2.73,58),(4.33,62)]),
        (79.46,83.5,'3u',-29.2,[(0,50),(2.85,57)])]
    for a,b,key,level,m in echoes:
        sing(orchestra,a,b,key,m,level-3.1,-.55 if key[0]=='3' else .56,.76,
             .18,.42,.116 if 53.8<b<=54 else .56,False)

def hall():
    # Independent room responses, stone first reflections and a damped tail.
    t = clock(6.8)
    for j in (0,1):
        h = np.zeros_like(t)
        for low,high,rt60,g in [(92,480,3.7,.49),(460,3300,5.45,.79),
                                 (3100,9800,2.61,.35)]:
            band = wind(t,low,high)*exp(-6.91*t/rt60)*rise(t-.036,.065)
            h += band*(g/np.linalg.norm(band))
        for k,d in enumerate([.029,.047,.073,.093,.129,.163,.191]):
            h[int((d+rand(-.007,.007))*SR)] += (-1)**k*.36*.84**k
        incident = send[j]+send[1-j]*.29
        wet = signal.oaconvolve(incident,h)[:N]
        wet[round(53.89*SR):round(54.14*SR)] *= rise(clock(.25)[::-1],.25)
        wet[int(54.14*SR):int(55.89*SR)] *= rise(clock(1.75),1.75)
        direct[j] += freq(wet,135,7900) * .382

def eq(x, f, q, amount):
    """Peaking section. Preserve transients with causal filters."""
    w = PI2*f/SR
    a = db(.5*amount)
    b = sin(w)/(2*q)
    mid = -2*np.cos(w)
    return signal.lfilter([1+b*a,mid,1-b*a],[1+b/a,mid,1-b/a],x).astype('f')

def master():
    for j in (0,1):
        x = freq(direct[j],25,17700)
        # Retain fundamentals below the accumulated low strings. Lift silk,
        # page and water detail above the stone-room residue.
        x = eq(x,91,.68,1.8)
        x = eq(x,345,.72,-2.1)
        x = eq(x,2160,.60,1.35)
        direct[j] = eq(x,8150,.55,2.5)
    direct[:] *= gate(clock(DURATION),.19,.79)
    # Linked stereo dynamics. Sustain long orchestral crescendos while
    # shaving only the fast peaks of the drums. Gain envelopes at 1 kHz.
    power = (direct**2).reshape(2,-1,48).mean(axis=(0,2))
    rms = np.sqrt(ndimage.uniform_filter1d(power,280)+1.e-12)
    gain = np.minimum(1.,(db(-20)/rms)**.49)
    gain = ndimage.gaussian_filter1d(gain,63)
    direct[:] *= np.interp(np.arange(N)/48,np.arange(len(gain)),gain)
    direct[:] *= db(2.5)
    peak = np.abs(direct).reshape(2,-1,48).max(axis=(0,2))
    gain = np.minimum(1.,db(-1.8)/np.maximum(peak,1.e-8))
    gain = ndimage.minimum_filter1d(gain,19,origin=3)
    gain = ndimage.gaussian_filter1d(gain,2.8)
    direct[:] *= np.interp(np.arange(N)/48,np.arange(len(gain)),gain)
    direct[:] *= min(1., db(-1.6)/np.abs(direct).max())
    dest = ROOT/'audio'/'score.wav'
    dest.parent.mkdir(exist_ok=True)
    with wave.open(str(dest),'wb') as out:
        out.setparams((2,3,SR,N,'NONE','not compressed'))
        for s in range(0,N,SR):
            pcm = direct[:,s:s+SR].T.copy()
            pcm = np.rint(pcm*8388607+R.triangular(-1.,0.,1.,size=pcm.shape))
            out.writeframes(pcm.astype('<i4').view('u1').reshape(-1,4)[:,:3].tobytes())
    print('3s RMS (dBFS)',np.round(10*np.log10((direct**2).reshape(2,-1,SR*3).mean(axis=(0,2))),1))
    print('Peak dBFS',round(float(20*np.log10(np.max(abs(direct)))),2),dest)

if __name__ == '__main__':
    for part in (threshold,registry,descent,return_home,voices,hall,master):
        print(part.__name__, flush=True)
        part()
