"""Foot plants, two-link IK, eye lines and individual prop choreography."""
from bronze4 import T,X,Y,Z,R,norm,p3,scale,axes,np
from math import pi,sin,cos,exp,sqrt

def ease(a,b,t):
    x=max(0,min(1,(t-a)/(b-a)));return x*x*(3.-2.*x)
def bell(t,a,w):return exp(-((t-a)/w)**2)
def easepath(t,*keys):
    lo=keys[0];p=np.array(lo[1:],float)
    for key in keys[1:]:
        p+=(np.array(key[1:])-lo[1:])*ease(lo[0],key[0],t)
        lo=key
    return p
def segment(start,end,length,zdir):
    yi=norm(start-end)
    xi=norm(np.cross(yi,zdir))
    return T(*start)@axes(xi,yi,np.cross(xi,yi))@scale(1,np.linalg.norm(end-start)/length,1)
def solve(start,end,pole,l1,l2):
    d=end-start
    dist=np.linalg.norm(d)
    u=norm(d)
    perp=norm(pole-u*np.dot(pole,u))
    a=(dist*dist+l1*l1-l2*l2)/(2*max(dist,.0001))
    a=min(dist*.54,max(a,dist*.45))
    return start+u*a+perp*sqrt(max(.0015,l1*l1-a*a))
def stance(n,t):
    # All hand coordinates are grip centres in metres above the floor.
    f=lambda a,b:ease(a,b,t)
    a=f(.15,1.63);h=f(1.8,3.);k=f(3.68,5.78)
    load=a-h;strike=h-.73*k
    phase=t*2.65+.3*n;v=sin(phase)
    wave=sin(4.1*t)
    step=f(.1,1.4);drv=f(2.,3.)
    sink=.055*load+.016*strike+.009*v
    yaw=-13+21*step-22*strike
    bend=4+7*load-4*strike
    pitch=5+6*load-8*strike;look=10*sin(.84*t)
    tilt=3*v
    # hands, tools (Euler) and the extra casting hand
    L=[-.39,1.04+.042*v,.26];Rr=[.38,1.03-.04*v,.26]
    left=(0,0,0);right=(0,0,0)
    if n==1:
        p=.6*a-.45*f(1.55,2.2)+.89*f(2.18,2.98)-.6*k
        L=[-.34-.19*a,1.08+.47*p,.31+.13*p]
        Rr=[.20,1.26+.27*a-.1*k,.24]
        pitch=-16*strike-4;look=-28*h+12*k;bend=7-16*strike
    elif n==2:
        yaw=-16+38*a-24*h
        L=[-.47+.26*a-.32*strike,1.03+.32*a,.38+.13*load]
        Rr=[.31-.16*load+.15*strike,1.05+.31*a-.11*k,.28+.28*h]
        right=(-12+18*load,10+23*v,-20+28*a-14*h);look=26;pitch=13-6*strike
    elif n==3:
        p=bell(t,1.45,.32)+bell(t,2.97,.34)
        L=[-.5+.10*wave,1.20+.34*a+.19*p-.35*k,.38+.1*strike]
        Rr=[.4,1.1+.15*strike,.32]
        left=(19*wave,15,34*sin(8*t)*(.27+p))
        pitch=-16*p+7;look=-26+16*wave;tilt=6*wave
    elif n==4:
        p=f(.2,2.86)-.61*k
        Rr=[.42-.16*p,1.05+.49*p,.27+.17*p]
        right=(-13+19*p,-46+69*p-31*k,-15+21*a)
        L=[-.46+.21*p,1.04+.27*p,.38];pitch=11-19*p;look=28-23*k
    elif n==5:
        r=.19*a+.82*f(2.12,3.07)-.64*k
        Rr=[.045,1.02+.03*h,.40]
        L=[.045-.49*r,1.275+.345*r+.03*h,.40-.074*r]
        left=(8*r,8,-63*r);pitch=25-23*r;look=-25*r
        bend=8+7*load-9*strike;yaw=6*wave
    elif n==6:
        p=f(.17,2.79)
        Rr=[.21+.32*p-.17*k,1.07+.58*p-.27*k,.32+.10*a]
        L=[-.26-.35*strike,1.01+.09*a+.26*h,.27-.19*strike]
        pitch=10-26*p+9*k;look=19+15*h;yaw=-19+53*h-32*k
    elif n==7:
        p=f(2.45,3.02)-.52*k
        yaw=17-45*a+47*p
        L=[-.36-.11*a+.43*p,1.03+.66*a-.62*p,.40-.23*a+.45*p]
        Rr=[.31+.28*p,1.02+.28*a-.1*h,.19-.38*p]
        left=(-10+1*p,32,-63+47*a-95*p)
        pitch=6-18*load+16*p;bend=6+22*p;sink+=.138*p
    elif n==8:
        p=f(2.32,3.0)-.48*f(3.,3.64)-.28*k
        Rr=[.32+.14*a-.08*p,1.31+.52*a-.76*p,.34+.11*load]
        L=[-.35-.16*h,1.15-.19*p,.43-.11*p]
        sink+=.14*p;bend=12*p;pitch=-25*load+15*p;look=24*load
    elif n==9:
        p=f(.57,3.08)-.71*k
        L=[-.115,1.01+.247*p,.29+.17*p];Rr=[.115,L[1],L[2]]
        pitch=26-13*p;bend=12;look=2*v;yaw=24-42*a+20*k;sink+=.065
    elif n==10:
        yaw=-21+41*load-10*k
        sink+=.19*load;bend=24*load-12*strike
        L=[-.32-.30*strike, .96+.24*h,.33-.28*strike]
        Rr=[-L[0],L[1]+.08*v,L[2]]
        pitch=23*load-27*strike;look=21*load-12*strike
    elif n==11:
        p=f(2.06,3.13)-.41*k
        Rr=[.36,1.0-.12*load+.78*p,.4-.1*p]
        L=[-.32-.2*load,1.07+.34*a,.28]
        bend=12+20*load-15*p;sink+=.14*load;pitch=23*load-28*p;look=25*p
    elif n==12:
        w=t%3.;p=ease(.82,1.5,w)-ease(1.76,2.96,w)
        L=[-.012,.995+.54*(1-p),.60-.16*(1-p)]
        Rr=[L[0],L[1]+.205,L[2]]
        yaw=-2+5*p;sink=.022+.166*p;bend=7+20*p;pitch=7+13*p
    elif n==13:
        p=f(1.53,3.1)-.57*k
        L=[-.122,1.29-.4*p,.33+.15*p];Rr=[.122,L[1]-.026*p,L[2]]
        left=(13*p,22-39*a,-7*p);pitch=16+9*p;sink+=.18*p;bend=9+13*p
        look=8*sin(1.6*t)
    elif n==14:
        p=f(.33,3.01)-.55*k
        L=[-.41+.094*sin(3*t),1.08+.57*p,.28+.16*p]
        left=(9*sin(3.61*t),15*t,12*sin(3.8*t))
        Rr=[.28,1.03+.24*strike,.31];yaw=11-31*h+28*k;look=-25+43*h
        pitch=8-19*p
    elif n==15:
        p=.79*a-.67*f(1.57,2.13)+.93*f(2.14,3.03)-.65*k
        Rr=[.135+.38*p,1.19+.49*p,.44-.17*p];right=(13,-23,-28+45*p)
        L=[-.17-.37*h,1.17+.18*load,.4-.1*h];pitch=18-36*p;look=27*p
    elif n==16:
        p=f(2.18,3.0)-.36*k
        L=[-.34-.19*p,1.17-.17*load+.47*p,.41-.23*p]
        Rr=[.30+.32*p,1.15+.15*p,.35-.41*p]
        pitch=12*load-28*p;yaw=25-58*p;bend=15*load-11*p
        sink+=.09*load;look=-28*p
    elif n==17:
        p=f(.35,2.84)-.52*k
        Rr=[.43-.23*p,1.14+.43*p,.37-.12*p]
        right=(-7,46*sin(3.67*t),64*t)
        L=[-.27-.29*strike,1.14+.17*sin(t*3),.39-.17*strike]
        look=18;pitch=13-12*p;yaw=-25+42*h
    elif n==18:
        p,q,r=f(2.,3.),f(3.16,4.08),f(4.12,5.8)
        L=[-.32-.14*a+.53*p-.37*r,1.04+.41*a-.17*p-.13*q+.44*r,.28+.13*a+.12*p-.19*r]
        left=(10+7*v,9,26-42*p+26*r)
        Rr=[.29,1.04+.05*a,.39]
        pitch=14+6*q-25*r;look=-21+31*p;bend=4+11*p-16*r
    return (L,Rr,left,right,sink,bend,yaw,pitch,look,tilt)

def skeleton(n,t):
    L,Rr,left,right,sink,bend,yaw,pitch,look,tilt=stance(n,t)
    arm=[L,Rr];angles=[left,right]
    # A planted step and a heel recovery rather than a sliding turntable.
    q=ease(.18,1.42,t);p=ease(2.15,3.0,t);rest=ease(4.27,5.83,t)
    stride=.22 if n in (1,3,7,8,10,11,14,16,18) else .13
    if n==12:stride=.045
    offset=sin(.6*n)*.027
    mid=(.036*sin(2*t+n),.901-sink,.047*(q+p)-.025*rest)
    hip=T(*mid)@Y(.48*yaw)
    chest=T(*mid)@Y(yaw)@X(bend)@Z(-tilt*.57)@T(0,.183,0)
    head=chest@T(0,.638,.015)@R(pitch-bend*.68,look*.88,tilt)
    b={'world':T(),'hips':hip,'chest':chest,'head':head,'skirt':T(*mid)@Y(.59*yaw)@T(0,.175,0)@X(-4+4*sin(3*t))@scale(1,1-sink*.87,1)}
    grips=[]
    drive=T(.5*mid[0],0,.57*mid[2])@Y(yaw*.52)
    for i,label in enumerate(['L','R']):
        side=i*2-1
        d=(q-rest*.72) if i==0 else p*.79
        ft=T(side*(.163+.067*d)+offset,.094+.071*(sin(pi*q)+.72*sin(pi*rest) if i==0 else sin(pi*p))*(1.-.3*i),side*(-.051)+stride*(d-.33))@Y(side*(16+6*d)+.4*yaw)
        b['foot'+label]=ft
        top=p3(hip,side*.123,0,0);ank=p3(ft)
        knee=solve(top,ank,np.array([.26*side,0,1]),.415,.386)
        b['thigh'+label]=segment(top,knee,.415,[0,0,1])
        b['shin'+label]=segment(knee,ank,.386,[0,0,1])
        P=drive@T(*arm[i])@R(*angles[i])
        grips.append(P)
        S=p3(chest,.245*side,.366,0)
        C=p3(P);direction=norm(C-S)
        # Grip index wraps the local staff axis. Palm-up for vessels.
        if (n in (9,13) or (n==16 and i==0) or (n==11 and i==1)):
            xi=np.array([0.,-side,0.])
            yi=-norm(np.array([direction[0],0.,.82]))
            orient=axes(xi,yi,np.cross(xi,yi))
        elif (n,i) in ((1,0),(1,1),(6,1),(10,0),(10,1),(11,0),(14,1),(15,0),(16,1),(17,0),(4,0),(7,1),(2,0)):
            yi=-direction
            if n in (1,6) and ((n==6 and i==1) or (n==1 and i==0)):yi=-norm(direction+[0,.65,0])
            xi=norm(np.cross(yi,[0,0,1]))
            orient=axes(xi,yi,np.cross(xi,yi))
        else:
            zi=P[:3,1];xi=norm(np.cross(-direction,zi))
            orient=axes(xi,np.cross(zi,xi),zi)
        hand=T(*C)@orient@T(0,.084,0)
        W=p3(hand)
        elbow=solve(S,W,np.array([.63*side,-1.,-.62]),.32,.296)
        b['upper'+label]=segment(S,elbow,.32,[0,0,1])
        b['fore'+label]=segment(elbow,W,.296,[0,1,.13])
        b['hand'+label]=hand
    primary=1 if n in (2,4,6,8,11,15,17) else 0
    b['prop']=grips[primary].copy();b['second']=grips[1-primary]
    if n in (9,13):b['prop'][:3,3]=(p3(grips[0])+p3(grips[1]))*.5
    b['spark']=b['prop'];b['mouth']=head@T(0,-.08,.125)
    return b
