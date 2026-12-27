"""The Crossing · 174 s edition. Run python -B src/extended_score.py.

The nine unaccompanied vowels and their licence are in audio/CREDITS.md.
Reuse the 84 s master on both sides of a 30-bar passage. Its last six bars
of descent accompany the final three apparitions, with a new effects bus.
All cue times are relative to a six-second shot. One beat equals 18 frames.
"""
import os
import wave
from pathlib import Path

os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import score as s
from chant import sing
from passage import pcm
import numpy as np
from scipy import signal, ndimage

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'work' / 'extended' / 'score.wav'
SR = s.SR
LEAD, INSERT, COURT, HANDLE = 36, 90, 108, 2
LENGTH = 84 + INSERT


def cue(n):
    return HANDLE + 6*(n-1)


# Two roots per shot. A measure often turns before the singer resolves it.
# Front-load neither drum nor vocal attacks: the prop's onset must be audible.
# MIDI bass : upper strings
CHORD = {38:[50, 57, 65], 34:[46, 53, 62], 31:[43, 50, 58],
         36:[48, 55, 64], 41:[53, 57, 60], 33:[45, 52, 58]}
# Root pair, relative intensity, strokes in beats, plucks in beats + MIDI pitch.
BOOK = [
    (38,34,-.6, [0,2,6],   [(1.5,57),(2,62),(3,69)]),
    (41,36,-1,  [0,5,6.5], [(0,65),(1,69),(1.5,72),(2.5,74),(3,76)]),
    (31,38,-1,  [0,3,6],   [(5.5,69),(6.5,65),(7,62)]),
    (34,33,-2,  [0,4],     [(1,62),(2,65),(6,64),(7,60)]),
    (38,36,-2,  [1,3,4,7], [(1.5,50),(2,57),(3,62)]),
    (34,38,.1,  [0,2,3.5,4,6], [(5,62),(5.5,69),(6,74),(7,77)]),
    (31,34,1,   [0,1.5,2,4,5,6.5,7], []),
    (36,33,.8,  [0,2,4,5.5], [(7,69),(7.5,64)]),
    (38,41,-3,  [4],       [(0,50),(2,57),(6,65)]),
    (31,36,.3,  [0,2,3,4,6], []),
    (34,31,1,   [0,1,2,3,4,6.5], []),
    (38,33,1.1, [0,1,3.5,4,5,7.5], []),
    (38,41,-4,  [],        [(0,62),(2,69),(5.5,72),(6,69)]),
    (34,31,-2,  [0,4],     [(1,58),(2,65),(3,69),(6.5,67)]),
    (36,33,-.3, [0,2,4,6,7], [(0,60),(1.5,64),(2,67),(3.5,72)]),
]

# One soloist and two off-axis responses. Each line is one breath. Gaps in
# the solo let the clapper, two pestles, and the boat answer the singers.
LEAD_LINES = [
    (1,.03, 3.45,'uo',-19,[(0,62,-2),(.94,65),(1.55,64,-1),(2.05,62,-2)]),
    (1,3.89,8.79,'oa',-18,[(0,62,-2),(1.12,65),(2.1,69),(3.04,72),(4.22,69,-2)]),
    (2,3.37,5.9,'ou',-20,[(0,67),(.93,64),(1.8,60,-3)]),
    (3,.42, 5.78,'oa',-19,[(0,62,-2),(.9,67),(1.81,69),(2.66,74),(4.1,72,-1),(4.85,69,-2)]),
    (4,.09, 4.87,'au',-19,[(0,70),(.69,69),(1.5,65),(2.49,62),(3.08,64,-1),(4.04,60,-2)]),
    (5,.6,  3.,'u',  -21,[(0,57,-2),(.91,62),(1.64,65,-1)]),
    (5,3.29,9.33,'oa',-18.5,[(0,60,-2),(.9,64),(1.8,67,-1),(2.66,65),(3.61,69),(4.28,70),(5.55,74)]),
    (6,3.68,7.97,'a',-18,[(0,74),(.83,72),(1.56,69,-2),(2.33,67),(3.13,62,-1)]),
    (7,2.32,5.92,'oa',-18.2,[(0,67,-2),(.64,70),(1.42,69),(2.19,65,-1),(2.83,62,-2)]),
    (8,.18, 4.93,'ao',-18,[(0,72),(.85,69),(1.63,67),(2.26,65),(2.92,64),(3.9,60,-1)]),
    (9,.43, 5.59,'uo',-21.1,[(0,57,-1),(1.92,62),(2.63,65),(4.17,60,-2)]),
    (10,.14,3.03,'o',-18,[(0,62,-2),(.72,67),(1.41,69),(2.15,70)]),
    (10,3.81,9.66,'oa',-18.1,[(0,67,-3),(.67,69),(1.45,72),(2.18,74),(3.77,77),(4.44,74),(5.08,70)]),
    (11,4.05,7.23,'ou',-19.5,[(0,67),(.86,62),(1.7,58),(2.12,62,-2)]),
    (12,1.77,4.39,'a',-18.1,[(0,69),(.49,72),(1.28,76),(1.99,72,-2)]),
    (13,.26,2.92,'uo',-22,[(0,62,-2),(1.25,65),(1.97,64,-1)]),
    (13,3.71,8.89,'ou',-20,[(0,60,-2),(.9,65),(1.55,69),(2.32,70),(3.13,69),(4.27,65,-1)]),
    (14,3.19,5.93,'o',-19,[(0,67),(.86,62,-2),(1.68,58,-2)]),
    (15,.14,5.83,'oa',-18.5,[(0,60,-3),(1.29,64),(2.11,67),(2.9,69),(3.51,70),(4.17,69),(4.93,64,-1)]),
]


def voices():
    for i,a,b,v,g,notes in LEAD_LINES:
        sing(s,cue(i)+a,cue(i)+b,'1'+v,notes,g,-.04,.53,.24,.153,.32)
    # Antiphony in the first chambers, a full chorus in the middle,
    # and progressively shorter delays as the gates of the finale approach.
    for i,(lo,hi,g,_,_) in enumerate(BOOK,1):
        a = cue(i)
        if i not in (2,5,9,13):
            start = [0.17,1.42,.71][i%3]
            sing(s,a+start,a+6.08,'5uo' if i in (7,11,15) else '5u',
                 [(0,CHORD[lo][0]+12),(3.02-start,CHORD[hi][0]+12)],
                 -27+g,.52,.71,.16,.4,.52,False)
        if i not in (1,4,10):
            start = .36 if i in (6,7,11,12,15) else 1.34
            melodic = [(0,CHORD[lo][1]+12),(3.17-start,CHORD[hi][1]+12)]
            if i in (7,11,12,15):
                melodic.append((4.62-start,CHORD[hi][0]+12,-2))
            sing(s,a+start,a+5.83,'3oa' if i in (3,6,12,15) else '3o',
                 melodic,-26+g,-.53,.76,.19,.48,.42,False)


def orchestra():
    for i,(lo,hi,g,hits,plucks) in enumerate(BOOK,1):
        u = cue(i)
        for j,root in enumerate((lo,hi)):
            a = u+j*3
            s.chord(a-.11,CHORD[root],3.48,-30.2+g,'bow',.45,.68,.47)
            if i not in (4,9,13):
                s.chord(a-.06,[root,root+7],3.34,-28.9+g,'horn',.42,.63,.42)
            s.surge(a,3.22,-25+g,root-12 if root>=34 else root)
            if i in (6,7,8,10,11,12,15):
                for k in (0,1,3,4,5,7):
                    s.consort(a+k*.375,root+[12,19,24][k%3],.4,-34.6+g,
                              .34*(-1)**k,'bow',.058,.25)
        for j in hits:
            heavy = j in (0,4)
            s.drum(u+j*s.BEAT,(-20.2 if heavy else -26.3)+g,
                   [48,57,42,53][i%4] if heavy else s.rand(72,95),
                   .08*(-1)**int(j),heavy)
        for j,k in plucks:
            s.silk(u+j*s.BEAT,k,-30.5+g,1.84,.34*(-1)**int(2*j),s.rand(-.69,.83))
        if i in (1,3,5,8,10,12,15):
            s.rush(u+6,[.84,1.36,1.57][i%3],-32+g,.53*(-1)**i)
    for j in range(8):
        s.drum(cue(15)+3+.375*j,-31+.74*j,s.rand(84,106),.3*(-1)**j,False)


def tremor(at,length,level,pan):
    t = s.clock(length)
    grit = (1+abs(s.wobble(t,27))**1.4)*s.gate(t,.16,.66)
    x = s.wind(t,48,220,3)+.25*s.wind(t,280,1510)
    s.play(at,x*grit,level,pan,.52)


def soundstage():
    # 01 Taut line; a massive clapper and its receding overtones.
    a = cue(1)+3
    s.silk(a-1.5,62,-27,2.24,-.37,1.7)
    s.rush(a,.96,-32,-.4)
    s.bronze(a,50,-21.3,5.02,.16,True)
    s.bronze(a+.37,74,-32,2.1,.5)
    # 02 Metal closes. The two halves of the thread recoil apart.
    a = cue(2)+3
    s.air(a-.38,.45,-31,.3,1350,8200,.31,.091)
    s.wood(a,-23,-.2,721)
    for p,k in [(-.54,76),(.53,69)]:
        s.silk(a+.034,k,-26.9,1.76,p,-1.85)
        s.air(a+.02,.22,-33,p,3310,9860,.007,.2)
    # 03 Two shakes, first near, then sweeping back across the canopy.
    for j,dt in enumerate((1.5,3)):
        a = cue(3)+dt
        for u,key in enumerate(([81,76,74],[74,81,86])[j]):
            s.bronze(a+.089*u,key,-25.8-2.3*u,2.76,(-1)**j*(.56-.22*u))
        s.air(a-.32,1.32,-34,.52*(-1)**j,710,5900,.34,.92,.39)
    # 04 A concave sound field collapses to the centre, then opens.
    a = cue(4)+3
    t = s.clock(2.96)
    for j,k in enumerate((69,76,81)):
        q = s.hz(k)*s.PI2*t
        x = (s.sin(q)+.58*s.sin(q*1.004))*s.exp(-t*1.23)*s.gate(t,.016,.24)
        s.play(a-len(t)/SR,x[::-1],-30-j,(j-1)*.68,.71)
        s.play(a+j*.113,x,-29-j,(1-j)*.68,.81)
    # 05 Lid breaks the seal, releasing steam in two directions.
    a = cue(5)+3
    s.wood(a-.18,-28,-.22,322)
    s.wood(a,-25,.18,405)
    for p in (-.6,.6):
        s.air(a,2.85,-30,p,420,5700,.15,1.93,.22)
    # 06 Heat creeps vertically up the column.
    a = cue(6)+3
    s.bronze(a,50,-24,4.56,.29,True)
    for j in range(6):
        s.air(a+j*.24,.76,-29-j*.68,-.4+.16*j,115+116*j,890+930*j,.11,.59,.45)
    # 07 Blade slices through the stereo field.
    a = cue(7)+3
    s.rush(a,.62,-24,-.68)
    s.bronze(a,77,-26,2.3,.59)
    s.air(a,.78,-29,.7,1450,7700,.02,.69,.21)
    # 08 Links tighten faster and faster; the ice breaks away in pieces.
    a = cue(8)+3
    for j in range(11):
        s.bronze(a-.021*(11-j)**2,76+5*(j%2),-36+.77*j,.31,.52-.087*j)
    s.wood(a,-22,0,1025)
    for j in range(16):
        s.wood(a+s.rand(.04,1.54),s.rand(-39,-29),s.rand(-.8,.8),s.rand(710,1675))
    # 09 A wick catches. A low flash races across the oil.
    a = cue(9)+3
    s.drop(a-.51,883,-30,-.43)
    s.air(a,2.51,-26,.08,67,390,.066,2.36,.35)
    for j in range(25):
        s.air(a+s.rand(.08,2.73),.11,s.rand(-41,-34),s.rand(-.71,.71),813,6340,.006,.1,.62)
    # 10 A throat resonance falls an octave, occluding the high register.
    a = cue(10)+3
    t = s.clock(2.41)
    phase = s.PI2*s.acc(60+62*s.exp(-t*1.59)+4*s.wobble(t,8))
    x = sum(s.sin(k*phase)/k**.83 for k in range(1,11))
    x *= 1+.17*s.wind(t,12,53)
    s.play(a,np.tanh(x*1.43)*s.gate(t,.096,.94),-23.8,.09,.67)
    s.air(a,1.97,-29,.07,90,798,.097,1.75,.56)
    # 11 Faulting stone; 12 opposed pestles with very different weights.
    a = cue(11)+3
    tremor(a-1.22,2.31,-30,-.45)
    tremor(a-.13,3.14,-25,.32)
    s.surge(a,2.77,-23,31)
    for dt,p,k in ((1.5,-.36,52),(4.5,.32,42)):
        a = cue(12)+dt
        s.rush(a,.74,-29,p)
        s.drum(a,-18.3,k,p)
        s.wood(a+.014,-23,p,6.3*k)
        s.wood(a+.168,-30,-p,7.2*k)
    # 13 A water drop and widening rings. 14 Street lamps one by one.
    a = cue(13)+3
    s.tide(a-1.71,4.51,-38,-.19)
    for dt,p,f,g in ((0,.02,659,-23),(.53,-.34,985,-30),(1.16,.57,1320,-34)):
        s.drop(a+dt,f,g,p,.74)
    a = cue(14)+3
    for j in range(9):
        p = -.74+.185*j
        s.air(a+.24*j,.69,-32-j*.51,p,230,2390,.064,.53,.4)
        s.wood(a+.24*j,-29-j,p,441+31*j)
        if j%2==0:
            s.bronze(a+.24*j,[67,74,79,82,86][j//2],-31.2-.76*j,2.06,p)
    # 15 Jade splinters reunite. 16 Lotus and plume over the caldera.
    a = cue(15)+3
    s.silk(a-.41,69,-27,1.72,-.5,1.94)
    for j,k in enumerate((81,88,93)):
        s.bronze(a+.164*j,k,-27.8-2*j,1.8,.42-.35*j)
    a = cue(16)+3
    s.rush(a,1.57,-29,.52)
    s.air(a,2.9,-27,.14,71,543,.071,2.34,.52)
    s.air(a+.11,2.5,-33,-.23,1710,6000,.19,1.93,.53)
    # 17 Coin rolls to a stop, millstone follows.
    a = cue(17)+3
    for j in range(13):
        s.bronze(a-.015*(13-j)**2,79,-34+j*.38,.21,.48*s.sin(2*j))
    tremor(a-.18,3.06,-27,.12)
    # 18 A brush touching paper precedes the mountains parting.
    a = cue(18)+3
    for d,p in [(.0,-.39),(.23,.06),(.54,.57)]:
        s.air(a+d,.48,-28,p,1080,6470,.016,.21,.51)
    s.drop(a,749,-27,-.41)
    for p in (-.57,.57):
        tremor(a+.18,2.48,-30,p)


def mix():
    # Same stone room as the original, with no silence at its old 54 s cut.
    t = s.clock(6.8)
    for j in (0,1):
        h = np.zeros_like(t)
        for lo,hi,rt,g in [(92,480,3.7,.49),(460,3300,5.45,.79),(3100,9800,2.61,.35)]:
            band = s.wind(t,lo,hi)*s.exp(-6.91*t/rt)*s.rise(t-.036,.065)
            h += band*(g/np.linalg.norm(band))
        for k,d in enumerate([.029,.047,.073,.093,.129,.163,.191]):
            h[int((d+s.rand(-.007,.007))*SR)] += (-1)**k*.36*.84**k
        wet = signal.oaconvolve(s.send[j]+s.send[1-j]*.29,h)[:s.N]
        x = s.freq(s.direct[j]+s.freq(wet,135,7900)*.382,25,17700)
        for f,q,g in [(91,.68,1.8),(345,.72,-2.1),(2160,.6,1.35),(8150,.55,2.5)]:
            x = s.eq(x,f,q,g)
        s.direct[j] = x
    power = np.mean((s.direct**2).reshape(2,-1,48),axis=(0,2))
    rms = np.sqrt(ndimage.uniform_filter1d(power,280)+1.e-12)
    gain = ndimage.gaussian_filter1d(np.minimum(1.,(s.db(-20)/rms)**.49),63)
    apply_gain(s.direct.T,gain*s.db(2.5))


def apply_gain(samples,gain):
    indices = np.arange(len(gain))
    for i in range(0,len(samples),SR):
        x = samples[i:i+SR]
        x *= np.interp((i+np.arange(len(x)))/48,indices,gain)[:,None]


def render():
    with wave.open(str(ROOT/'audio'/'score.wav'),'rb') as f:
        assert f.getparams()[:4] == (2,3,SR,84*SR)
        source = f.readframes(f.getnframes())
    s.N = SR*(HANDLE+COURT+3)
    s.direct = np.zeros((2,s.N),dtype='f')
    s.send = np.zeros_like(s.direct)
    for part in (voices,orchestra,soundstage,mix):
        print(part.__name__,flush=True)
        part()
    pre = round(.127*SR)
    s.send = None
    z = s.direct[:,HANDLE*SR-pre:(HANDLE+COURT)*SR].T.copy()
    s.direct = None
    at = LEAD*SR
    # Introduce the new conductor just before the first downbeat.
    a = np.linspace(0,np.pi/2,pre)[:,None]
    z[:pre] = pcm(source,at-pre,at)*np.cos(a)+z[:pre]*np.sin(a)
    # Reprise the original climax. Keep new foley underneath all six bars.
    final = (COURT-INSERT)*SR
    hand = round(.29*SR)
    master = pcm(source,at-hand,at+final)
    master[:hand] *= np.sin(np.linspace(0,np.pi/2,hand)[:,None])
    z[-final-hand:] += master
    tail = round(.34*SR)
    z[-tail:] = master[-tail:]+(z[-tail:]-master[-tail:])*np.cos(np.linspace(0,np.pi/2,tail)[:,None])
    # Smooth the linked peak limiter at millisecond resolution.
    pk = np.abs(z).reshape(-1,96).max(axis=1)
    gain = np.minimum(1.,s.db(-2.2)/np.maximum(pk,1.e-8))
    gain = ndimage.gaussian_filter1d(ndimage.minimum_filter1d(gain,23),2.4)
    apply_gain(z,gain)
    assert np.isfinite(z).all() and abs(z).max()<s.db(-1.4)
    print('scene RMS dBFS',np.round(10*np.log10((z[pre:]**2).reshape(18,-1).mean(axis=1)),1))
    audio = bytearray(source[:(at-pre)*6])
    for i in range(0,len(z),SR):
        x = z[i:i+SR]
        words = np.rint(x*8388607+s.R.triangular(-1,0,1,size=x.shape))
        audio.extend(words.astype('<i4').view('u1').reshape(-1,4)[:,:3].tobytes())
    audio.extend(source[(at+final)*6:])
    assert len(audio)==LENGTH*SR*6
    for k in (at-pre,at+COURT*SR):
        x = pcm(audio,k-480,k+480)
        assert abs(x[479]-x[480]).max() <= np.quantile(abs(np.diff(x,axis=0)),.999)+.005
    DEST.parent.mkdir(exist_ok=True,parents=True)
    tmp = DEST.with_suffix('.mixing.wav')
    with wave.open(str(tmp),'wb') as out:
        out.setparams((2,3,SR,LENGTH*SR,'NONE','not compressed'))
        out.writeframes(audio)
    tmp.replace(DEST)
    print(DEST.name,LENGTH*SR,'samples/channel')


if __name__ == '__main__':
    render()
