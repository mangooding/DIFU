"""Eight beat performances. All hand and face sockets share the skin solve."""
from math import sin, exp, pi
from players import Cast
from puppet import Rig, ramp, S, np

def hit(t,d=6):
    return 0 if t<0 else exp(-d*t)*sin(25*t)

class Performer(Rig):
    def sample(self,u,t):
        n=self.n
        def f(a,b):return ramp(a,b,t)
        def g(a,b):return exp(-((t-a)/b)**2)
        # Wind-up, release, hold and recover.
        a,c,r=f(.18,1.62),f(1.76,3.),f(3.62,5.82)
        l,h,s=a-c,c-.6*r,hit(t-3)
        lean=.6*c-.19*a-.44*r
        b=sin(t*2.35+n)
        twist=rot=hinge=slam=dx=dy=0.
        tip,nod,turn=-.052*b,.08*b,self.side*lean
        act=c
        if n==1: # Conduct the bell with the palm.
            p=a-.76*f(1.64,2.2)+.83*f(2.3,2.92)-.6*r
            dx,dy,rot=18*(.5-p),31-63*p,.24*(p-.5)
            nod=.26*(c-.55)-.14*r;tip=.08-.19*p;turn=-.19*p
        elif n==2: # Two blades pivot on a pin and recoil.
            hinge=f(2.66,3.)-.12*s-.83*f(3.78,5.4)-.15*l
            dx=15*a-12*c+7*r;dy=16-34*a+13*c+15*r+3*s
            rot=.13-.21*a+.14*c-.10*r
            nod=.1-.16*h;turn=.21*l-.11*r;tip=-.095*h
        elif n==3: # Two wrist flicks, with free decay.
            ring=hit(t-1.48,2.3)+hit(t-2.98,2.3)
            p=g(1.49,.26)+g(2.98,.31)
            dx=9*ring+7*sin(4*t)*a;dy=19-24*a-16*p+13*r
            rot=.27*p-.13*a+.17*ring+.11*sin(4*t)
            tip=.12*a-.23*c+.16*r;nod=.17*p-.08*r
        elif n==4: # Tilt to catch the sun and send it into the water.
            p=f(.35,2.65)-.73*f(3.3,5.73)
            dx,dy,twist=10-18*p,20-51*p,.78*(p-.44)
            rot=-.13*l+.13*r;turn=.28*p-.14;nod=.22*(.45-p);tip=.088*l
        elif n==5: # The lid gives way after a first tentative tug.
            p=.29*a+.8*f(2.28,3.02)-.7*f(4.12,5.86)
            dx,dy,rot=10-23*p,18-45*p,-.20*(p-.38)
            nod=.15*l-.18*h;tip=.13*h-.06*r
        elif n==6: # Trace an arc along the pillars.
            q=f(2.03,3.04)
            dx=-12+33*q-21*r;dy=23-43*a+9*q+8*r
            rot=-.17+.13*a+.23*q-.35*r;twist=.32*lean
            turn=.36*q-.22*r-.14;nod=-.11+.24*a-.16*r
        elif n==7: # High guard, descending cut, catch and raise the point.
            p=f(2.54,3.01)-.45*f(3.71,5.66)
            dx=5-21*p+6*s;dy=17-39*a+47*p+5*s
            rot=-.19+.41*a-.47*p+.06*s
            turn=-.34*(p-.46);nod=-.23*(p-.48);tip=.08*l-.09*p
        elif n==8: # Gather slack, haul down, check chain.
            p=f(2.46,3.)-.35*f(3.09,3.61)-.40*r
            dx=13*l-18*p;dy=10-34*a+63*p+6*s
            rot=-.11*l+.19*p+.064*sin(8*t)
            nod=.13*l-.2*p;tip=.1*l-.13*p
        elif n==9: # Approach the flame, offer it to the pool.
            dx=13*l-16*h;dy=12-27*a-19*c+25*r
            rot=-.055*l+.09*h;twist=-.18*lean
            nod=.17*l-.15*h;tip=-.08*l+.11*h;turn=-.21*l+.2*h
        elif n==10: # Lower horns, bellow, settle.
            nod=-.22*l+.26*h+.042*s
            turn=.20*l-.12*h+.12*r;tip=.067*sin(3*t)+.075*l-.066*h
            act=1.18*c-.67*r
        elif n==11: # Brace with the other shoulder, heave.
            p=f(.27,1.9)-1.68*f(2.12,3.14)+.7*r
            dx,dy,rot=-4+24*h,29*p,-.11*h
            nod=.13*p;tip=.16*l-.084*h;turn=.16*l-.12*h
        elif n==12: # Double strike, each with spine and wrist recoil.
            p=t%3.
            slam=ramp(.77,1.5,p)-ramp(1.77,2.99,p)
            dy=-52+77*slam+7*hit(p-1.5);dx=-4+9*slam
            rot=.04-.058*slam;nod=.1-.24*slam;tip=.085-.16*slam
            turn=-.12+.18*slam;lean=slam-.6
        elif n==13: # Rock the paper boat then tip the bow.
            p=f(1.3,3.13)-.72*f(4.13,5.81)
            dx=33*p-10;dy=39*p-19-6*sin(2.8*t)
            rot=.18*p-.081;nod=-.16*p+.09*r;tip=.14*p-.071
        elif n==14: # Hoist the lantern and damp its pendulum.
            dx=-12*sin(2.41*t)*a;dy=27-58*f(.34,2.98)+34*r
            rot=.17*sin(t*3.68-.8)*(.42+.55*a)
            nod=.21*h-.11*l;turn=.15*l-.31*h
        elif n==15: # Stitch through the jade, take up the thread.
            p=a-1.28*f(1.52,2.19)+1.2*f(2.24,3)-.56*f(4.,5.81)
            dx,dy,rot=29*p-13,13-41*p,-.32*(p-.54)
            turn=.27*p-.15;tip=.11*l-.086*h
        elif n==16: # Cup and cast the fire lotus.
            dx,dy,rot=12*l-16*h,19*l-33*h,.24*h-.16*l
            nod=.15*l-.21*h;turn=.19*l-.19*h;tip=-.12*l+.045*r
        elif n==17: # Roll a coin to drive the mill.
            p=f(.27,2.9)-.72*r
            dx,dy=7-13*p,18-37*p
            twist=.62*sin(4.2*t-1)*(.4+.57*p)
            rot=.25*sin(3.3*t-1.1)*p;turn=-.17*l+.17*h;tip=.15*h-.1*l
        else: # Lay down brush, horizontal stroke, vertical hook and lift.
            a,p,q,w=f(.47,1.87),f(2.04,3.02),f(3.26,4.16),f(4.22,5.74)
            dx=7-37*a+61*p-17*w;dy=-21*a+21*p+32*q-45*w
            rot=.19*a-.36*p+.21*q+.15*w
            tip=.087*l-.13*h;nod=.125*l-.15*q+.19*w
        return self.project(u,t,dx,dy,rot,twist,nod,turn,tip,act,lean,b,slam,hinge)

    def articulate(self,t,x,y,z):
        n=self.n
        load=ramp(.24,1.76,t)-ramp(2.17,3.,t)
        out=ramp(2.17,3.,t)-ramp(3.65,5.87,t)
        if n in (7,8,10,11,12):
            lift=load-out
            if n==12:
                p=t%3
                lift=1.45*(ramp(.73,1.5,p)-ramp(1.82,2.89,p))-.56
            upper=(1.-S(172.,399.,self.Y))*(1.-.7*self.arm)
            y+=upper*lift*({10:18,11:14,12:12}.get(n,8))
            z+=upper*(18*out-16*load)
            if n==10:
                jaw=np.exp(-((self.X-166)/40.)**2-((self.Y-133)/23.)**2)
                y+=9*jaw*out
        else:
            swing=sin(t*3.64+.8)*2.7+7*(load-out)
            x+=swing*(1-self.arm)*S(170.,260.,self.Y)*(1.-S(260.,404.,self.Y))
        return x,y,z

class Ritual(Cast):
    camera_file='response.frag'
    rig_type=Performer
    def direct(self,n,t,u,anchor,face,x,y,z,r):
        self.cam['grip'].value=anchor
        self.cam['gaze'].value=face
        force={1:.008,7:.013,8:.019,10:.026,11:.014,12:.023,16:.012,18:.012}.get(n,.003)
        at=t-3. if n!=12 else t%3.-1.5
        y+=force*hit(at);x+=force*.33*hit(at,4)
        z*=1.+.024*exp(-((t-3.19)/.6)**2)+.016*sin(u*pi)
        return x,y,z,r
    def enact(self,n,t,u,anchor,face,side):
        v=u
        if n==12:v=.531+(t%3.-1.5)*.292
        if n==2:v=.522+(t-3.)*.207
        if n==18:v=min(1.,max(0.,(t-1.)/4.4))
        if n!=18 or t<5.62:self.relics.draw(n,t,v,anchor,face,side)
