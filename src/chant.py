"""Wordless vocal score for DIFU. Real sung vowels from VocalSet, CC BY 4.0.
See audio/CREDITS.md for the source recordings, attribution and adaptation.
Each phrase has one continuous clock across its notes; grains are centred on
fundamental cycles, so a slide can change pitch independently of mouth shape.
"""
import math
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d
ROOT=Path(__file__).resolve().parents[1]
SR=48000
rng=np.random.default_rng(25475)
# Stable spans of the C4, C5 and F5 tokens in each sustained take (seconds).
takes={
 '1a':[(1.32,3.09),(4.75,6.64),(7.83,10.35)],
 '1o':[(1.33,2.98),(4.32,6.19),(7.34,9.52)],
 '1u':[(.74,2.39),(3.86,5.74),(6.98,9.22)],
 '3a':[(1.25,3.02),(4.27,6.48),(7.73,9.88)],
 '3o':[(.91,2.82),(4.01,6.34),(7.43,9.59)],
 '3u':[(.81,2.88),(4.12,6.09),(7.16,9.11)],
 '5a':[(.89,2.69),(5.54,7.23),(10.38,11.99)],
 '5o':[(1.14,3.74),(7.09,10.08),(13.13,15.30)],
 '5u':[(1.06,3.83),(6.84,9.98),(12.73,14.52)]}
def ease(x):
    p=np.clip(x,0.,1.)
    return p*p*(3-2*p)
def notehz(m):
    return 440.*np.exp2((m-69.)/12.)
@lru_cache(None)
def tone(key,r):
    sr,x=wavfile.read(ROOT/'audio'/('f'+key[0]+'_long_straight_'+key[1]+'.wav'))
    t0,t1=takes[key][r]
    x=x[int(sr*(t0-.08)):int(sr*(t1+.08))].astype(float)
    x=signal.resample_poly(x,160,147)
    x=signal.sosfilt(signal.butter(2,105,fs=SR,btype='highpass',output='sos'),x)
    f=notehz([60,72,77][r])
    # Lock every glottal grain to the phase of H1. The source waveform itself
    # stays broadband, including the singer's higher formants and aspiration.
    h=signal.sosfiltfilt(signal.butter(3,[.81*f,1.22*f],fs=SR,btype='bandpass',output='sos'),x)
    phase=np.unwrap(np.angle(signal.hilbert(h)))/(2*np.pi)
    marks=np.interp(np.arange(math.ceil(phase[3840]),math.floor(phase[-3840])),phase,np.arange(len(x)))
    period=gaussian_filter1d(np.gradient(marks),3)
    if np.any(abs(12*np.log2(period*f/SR))>2.4):
        raise ValueError((key,r,float(period.min()),float(period.max())))
    # Compensate the difference in level between registers, keeping
    # short-term amplitude detail intact.
    samp=np.arange(0,len(x)-960,480)
    rms=np.sqrt(np.mean(x[samp[:,None]+np.arange(960)]**2,axis=1))
    x/=np.interp(np.arange(len(x)),samp+480,gaussian_filter1d(rms,6)*.69+np.median(rms)*.31)
    return x,marks,period
def slow(t,rate):
    knots=np.arange(0.,t[-1]+2/rate,1./rate)
    return np.interp(t,knots,rng.normal(size=len(knots)))
def vowel_wave(key,r,phase,target,position):
    # Overlap adjacent source grains in *output* period coordinates. Transfer
    # part of the requested shift into grain width to limit formant drift.
    x,marks,period=tone(key,r)
    cycles=np.arange(0,int(phase[-1])+2)
    ii=np.clip(np.rint(np.interp(cycles,phase,position)*(len(marks)-1)).astype(int),0,len(marks)-1)
    dt=SR/np.interp(cycles,phase,target)
    width=period[ii]**.48 * dt**.52
    j=phase.astype(np.int32)
    w=phase-j
    fade=.5-.5*np.cos(np.pi*w)
    def at(loc):
        i=loc.astype(np.int32)
        return x[i]+(x[i+1]-x[i])*(loc-i)
    return (1-fade)*at(marks[ii[j]]+w*width[j])+fade*at(marks[ii[j+1]]+(w-1)*width[j+1])
def sing(orch,at,stop,key,notes,amp,pan=0.,room=.76,vib=.24,attack=.14,end=.29,breath=True):
    """Notes are (offset within phrase in seconds, MIDI pitch[, relative dB]).
    One letter selects each vowel. Register and singer are independent of pan.
    """
    duration=stop-at
    t=np.arange(round(SR*duration))/SR
    f=np.full(len(t),float(notes[0][1]))
    env=np.ones_like(f)
    # Bent attacks, a small lift into a higher pitch, a late fall at release.
    port=1.03 if breath else .79
    for i,item in enumerate(notes):
        start,midi=item[:2]
        if not i:continue
        step=midi-notes[i-1][1]
        glide=min((start-notes[i-1][0])*.68,.112+.037*abs(step))*port
        ramp=ease((t-start+glide*.67)/glide)
        f+=step*ramp
        f+=np.sign(step)*.115*np.exp(-((t-start-.31*glide)/.096)**2)
        env*=1.-(.075+.014*abs(step))*np.exp(-((t-start+.37*glide)/.077)**2)
    f-=rng.uniform(.5,1.44)*np.exp(-t/.058)
    f-=.65*ease((t-duration+end)/end)**2
    f+=.051*slow(t,4)+.013*slow(t,35)+rng.uniform(-.054,.054)
    phasev=2*np.pi*np.cumsum(rng.uniform(4.66,5.41)+.185*slow(t,3.3))/SR+rng.uniform(-3.14,3.14)
    alive=ease((t-.105)/.61)*(.82+.17*np.sin(3.14*t/duration)+.19*slow(t,2.4))
    f+=vib*alive*np.sin(phasev)
    target=notehz(f); phase=np.cumsum(target)/SR
    # Moving continuously between two registers avoids pitch jumps. Crossfades
    # also describe the singer opening a closed vowel as the phrase rises.
    mix=np.ones_like(t)
    parts=[]
    for left,right in [(64.1,68.9),(73.9,76.9)]:
        h=ease((f-left)/(right-left))
        parts.append(np.maximum(mix-h,0))
        mix=h
    parts.append(mix)
    position=.04+.91*(t/duration)+.011*slow(t,.69)
    position=np.clip(position,.002,.998)
    morph=ease((t/duration-.07)/.46)
    vowels=[(key[1],1.)] if len(key)==2 else [(key[1],1-morph),(key[2],morph)]
    v=np.zeros_like(t)
    for i,level in enumerate(parts):
        if level.max()<.0001:continue
        for letter,weight in vowels:
            if np.max(level*weight)<.0001:continue
            v+=np.sqrt(weight*level)*vowel_wave(key[0]+letter,i,phase,target,position)
    # The transition between different vowels is phase-coherent at H1.
    # Tame only very slow swells before drawing the musical phrase.
    m=np.arange(0,len(v)-1200,480)
    rms=np.sqrt(np.mean(v[m[:,None]+np.arange(1200)]**2,axis=1))
    v/=np.interp(t*SR,m+600,.34+.66*gaussian_filter1d(rms,9))
    env*=ease(t/attack)*ease((duration-t)/end)
    env*=.91+.117*np.sin(np.pi*t/duration)+.035*slow(t,3.9)+.033*np.sin(phasev-1.1)*alive
    levels=[row[2] if len(row)>2 else 0. for row in notes]
    env*=10**(np.interp(t,[row[0] for row in notes],levels)/20)
    if breath:
        # Air follows the opening and closing of the glottis, including
        # a short unpitched intake just before the next vocal entrance.
        b=orch.wind(t,1100,7900)
        v+=b*(.011+.12*np.exp(-t/.085)+.072*ease((t-duration+.31)/.31))
        if at>.37:
            d=rng.uniform(.21,.36)
            orch.air(at-d-.025,d,amp-24.,pan,785,5500,d*.72,d*.28,.14,.37)
            orch.air(at-d,d*.91,amp-29.,pan,3500,8750,d*.58,d*.33,.13,.35)
    v=orch.eq(v,2980,.75,-2.4)
    v=orch.eq(v,810,.7,-1.55)
    orch.play(at,(v*env).astype('f'),amp,pan,room)
