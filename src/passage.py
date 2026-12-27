"""Insert eight bars of The Crossing at 00:36 for the character cut.

Run python -B src/passage.py from the film project. Source material: the
film's own phrases in score.py and the same nine VocalSet samples used by
chant.py (Wilkins et al., 2018, CC BY 4.0; see audio/CREDITS.md). No change to
the released master. The final 48 s are copied from the source bit for bit.
"""
import wave
from pathlib import Path
import score as s
from chant import sing
import numpy as np
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'work' / 'incarnate' / 'passage.wav'
SR, PREROLL, BAR = s.SR, 3, 4*s.BEAT
CUT, BARS = 36, 8
SPAN = int(BAR*BARS)
START = CUT*SR
STOP = (CUT+SPAN)*SR


def choral():
    # The soloist recalls, in turn, the rain, home, capital, mirror, well,
    # and the court. Melody and breaths are rephrased for the new meters.
    lead = [
        (.024,2.84,'1uo',-19., [(0,62,-2),(.91,65),(1.51,64,-1),(2.04,62,-2)]),
        (3.11,7.34,'1ao',-19., [(0,65,-2),(1.08,69),(1.41,70),(1.83,69),(2.61,65,-1),(3.08,62,-2)]),
        (7.61,11.92,'1oa',-18., [(0,69,-3),(.68,72,-1),(1.47,74),(2.91,72,-1),(3.35,69,-2)]),
        (12.26,14.88,'1au',-21., [(0,62,-3),(.62,65),(1.18,64,-2),(1.69,62,-1)]),
        (15.02,20.77,'1oa',-18.2, [(0,62,-2),(1.26,65),(2.04,69),(2.83,70),(3.28,69),(4.54,64,-1)]),
        (20.96,23.78,'1o',-19.4, [(0,64,-1),(.81,65),(1.53,64),(2.21,60,-2)])]
    for a,b,v,level,notes in lead:
        sing(s, PREROLL+a,PREROLL+b,v,notes,level,-.035,.55,.244,.147,.34)
    replies = [
        (.11,2.93,'5u',-28,[(0,57)]),
        (1.35,5.86,'3o',-27,[(0,62),(1.74,58)]),
        (4.53,8.91,'5uo',-27.5,[(0,57),(1.52,62)]),
        (6.07,11.82,'3oa',-26,[(0,65),(1.66,69),(2.94,65)]),
        (8.84,11.97,'5o',-26.5,[(0,60),(1.77,57)]),
        (11.94,15.21,'5u',-28,[(0,55),(1.92,58)]),
        (14.71,17.88,'3o',-26.7,[(0,62),(1.66,65)]),
        (15.22,21.17,'5o',-25.8,[(0,58),(2.83,60)]),
        (17.67,23.75,'3oa',-26,[(0,65),(1.37,67),(3.38,64),(4.65,57)]),
        (20.88,23.84,'5u',-27,[(0,57)])]
    for a,b,v,level,notes in replies:
        sing(s, PREROLL+a,PREROLL+b,v,notes,level,-.54 if v[0]=='3' else .52,
             .76,.18,.39,.48,False)


def procession():
    roots = [38,34,38,41,31,34,36,33]
    harmony = [[50,57,65],[46,53,62],[50,57,65],[53,57,62],
               [43,50,58],[46,53,62],[48,55,64],[45,52,58]]
    # A half-bar anticipates the return of the original recording at 60 s.
    for i,root in enumerate(roots):
        at = PREROLL+BAR*i
        agogic = [0,-1.3,-1.,.2,-3.,-.6,.7,1.1][i]
        s.chord(at-.083,harmony[i],3.39,-30.1+agogic,'bow',.34,.62,.47)
        s.chord(at-.071,[root,root+7],3.27,-28.+agogic,'horn',.23,.55,.52)
        s.surge(at,3.12,-24.8+agogic,root-12 if root>=34 else root)
        s.drum(at,-19.2+agogic,[46,57,49,45,53,48,46,43][i],.04*(-1)**i)
        if i!=4:
            s.drum(at+1.50,-23+agogic,62,.13*(-1)**i)
        if i in (1,2,5,6,7):
            for j in ([3,5,7] if i<6 else [1,3,4,6,7]):
                s.drum(at+j*.375,-29+agogic,s.rand(79,107),s.rand(-.34,.34),False)
        if i in (0,2,4,5,6,7):
            s.rush(at+BAR-.016,[.7,.8,.9,.8,1.3,1.2,1.5,1.7][i],
                   -32+agogic,.49*(-1)**i)
        if i>=5:
            for j,k in enumerate([12,19,24,12,19,24,19]):
                n = [0,1,3,4,5,6,7][j]
                s.consort(at+.375*n,root+k,.399,-34+(i-5)*1.03,
                          .36*(-1)**n,'bow',.048,.26)


def foley():
    t = PREROLL
    # Bell and long thread, scissors and recoil.
    s.bronze(t+.016,50,-23.8,6.2,-.2,True)
    s.silk(t+1.52,62,-29,1.98,.34,-1.31)
    s.air(t+2.54,.63,-33,.29,1200,7400,.46,.11)
    for j in (0.,1.5):
        s.wood(t+3+j,-27,-.25,514)
        s.air(t+3.01+j,.192,-33,.05,3970,11000,.008,.17)
        s.silk(t+3.028+j,74-int(5*j/1.5),-29,1.53,-.29,-.8)
    # A gust travels through the bells; the mirror answers in reverse.
    s.air(t+5.49,3.62,-37,.13,530,6110,1.83,1.62,.37)
    for j,k in enumerate([81,76,74]):
        s.bronze(t+6.17+.375*j,k,-32.5-j*.7,2.81,.59-j*.53)
        s.bronze(t+9.07+.375*j,74 if not j else (76 if j==1 else 81),
                 -35+j*.7,2.64,-.59+j*.53)
    s.tide(t+10.63,1.63,-39,.22)
    # Steam, pillar, two opposing blades and the icy rattle of links.
    for p in (-.58,.58):
        s.air(t+11.72,3.54,-36,p,235,4400,.81,1.8,.28)
    s.wood(t+12.72,-29,-.3,397)
    s.bronze(t+15.014,46,-24.8,4.46,.22,True)
    s.air(t+14.76,3.03,-32,-.31,81,460,.53,1.09,.41)
    for j,p in enumerate((-.61,.57)):
        s.rush(t+18.04+j*1.5,.92,-31,p)
        s.bronze(t+18.05+j*1.5,79-3*j,-31.6,2.07,-p)
    for j in range(8):
        u = t+21+.375*j
        s.wood(u,-31+.48*j,.38*(-1)**j,s.rand(600,980))
        s.bronze(u+.015,81 if j%2==0 else 76,-38+j*.62,.39,.19*(-1)**j)
    s.air(t+21.,3.07,-31.,.4,480,6510,2.87,.17,.31)


def bridge():
    choral()
    procession()
    foley()
    s.hall()
    # Same tone and stereo-linked dynamics as the released score, on the insert only.
    section = s.direct[:,:SR*(PREROLL+SPAN+1)]
    for c in range(2):
        x = s.freq(section[c],25,17700)
        x = s.eq(x,91,.68,1.8)
        x = s.eq(x,345,.72,-2.1)
        x = s.eq(x,2160,.60,1.35)
        section[c] = s.eq(x,8150,.55,2.5)
    power = (section**2).reshape(2,-1,48).mean(axis=(0,2))
    rms = np.sqrt(ndimage.uniform_filter1d(power,280)+1.e-12)
    gain = ndimage.gaussian_filter1d(np.minimum(1.,(s.db(-20)/rms)**.49),63)
    section *= np.interp(np.arange(section.shape[1])/48,np.arange(len(gain)),gain)
    section *= s.db(2.5)
    peak = np.abs(section).reshape(2,-1,48).max(axis=(0,2))
    gain = np.minimum(1.,s.db(-2.4)/np.maximum(peak,1.e-8))
    gain = ndimage.gaussian_filter1d(ndimage.minimum_filter1d(gain,19,origin=3),2.8)
    section *= np.interp(np.arange(section.shape[1])/48,np.arange(len(gain)),gain)
    return section.T


def pcm(source,a,b):
    words = np.frombuffer(source[a*6:b*6],dtype='u1').reshape(-1,2,3).astype('i')
    return ((words[:,:,2]<<24) + (words[:,:,1]<<16) + (words[:,:,0]<<8))/2147483648.


def render():
    with wave.open(str(ROOT/'audio'/'score.wav'),'rb') as f:
        assert f.getparams()[:4] == (2,3,SR,84*SR)
        source = f.readframes(f.getnframes())
    # Both ends hand over before the downbeat, retaining each attack once.
    pre,post = round(.105*SR),round(.236*SR)
    insert = bridge()[PREROLL*SR-pre:(PREROLL+SPAN)*SR].copy()
    for pos,amount,reverse in [(0,pre,True),(len(insert)-post,post,False)]:
        a = np.linspace(0.,np.pi/2,amount)[:,None]
        if reverse:
            a = a[::-1]
        z = insert[pos:pos+amount]
        z[:] = z*np.cos(a) + pcm(source,START-amount,START)*np.sin(a)
    assert np.isfinite(insert).all()
    assert abs(insert).max()<s.db(-1.35)
    print('insert 3 s RMS, dBFS',np.round(10*np.log10(np.mean(
        (insert[pre:]**2).reshape(BARS,-1),axis=1)),2))
    print('insert peak, dBFS',round(float(20*np.log10(abs(insert).max())),2))
    quantized = np.rint(insert*8388607+s.R.triangular(-1,0,1,size=insert.shape))
    data = quantized.astype('<i4').view('u1').reshape(-1,4)[:,:3].tobytes()
    DEST.parent.mkdir(exist_ok=True,parents=True)
    tmp = DEST.with_suffix('.mixing.wav')
    with wave.open(str(tmp),'wb') as out:
        out.setparams((2,3,SR,108*SR,'NONE','not compressed'))
        out.writeframes(source[:(START-pre)*6]+data+source[START*6:])
    with wave.open(str(tmp),'rb') as f:
        assert f.getparams()[:4] == (2,3,SR,5184000)
        mix = f.readframes(f.getnframes())
    assert mix[:(START-pre)*6]==source[:(START-pre)*6]
    assert mix[STOP*6:]==source[START*6:]
    for n in [START-pre,START,STOP-post,STOP]:
        x = pcm(mix,n-480,n+480)
        delta = abs(x[479]-x[480]).max()
        print('edit',n/SR,'sample delta',round(float(delta),5))
        assert delta <= np.quantile(abs(np.diff(x,axis=0)),.999)+.005
    tmp.replace(DEST)
    print(DEST.name,len(mix)//6,'samples/channel')

if __name__ == '__main__':
    render()
