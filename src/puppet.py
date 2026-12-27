"""Skinned relief figures. All coordinates surveyed on a 320 x 480 gate.
z positive towards lens. Points 0 and 1 track the relic and face, respectively.
"""
import math
import numpy as np
from math import sin,cos,pi

# Face at eye line, skull radius, neck base, temple/shoulder joint, wrist,
# prop tracking point, pose axis, aperture at entry and exit (in image pixels).
SURVEY={
1: ((218,101),45,(224,173),(173,205),(72,245),(198,121),-1,(.766,.695,342,244,-9,8)),
2: ((177,129),47,(161,188),(136,216),(247,217),(279,113),1,(.235,.300,262,325,22,-19)),
3: ((175,114),63,(173,193),(110,206),(59,107),(78,161),-1,(.70,.62,356,273,-20,7)),
4: ((184,111),42,(180,174),(227,201),(274,207),(270,141),1,(.21,.30,294,352,13,2)),
5: ((212,148),53,(210,206),(209,197),(64,89),(98,196),-1,(.775,.718,359,362,30,0)),
6: ((130,70),46,(117,141),(184,176),(261,103),(281,76),1,(.389,.252,279,339,-12,-28)),
7: ((162,88),69,(173,158),(141,185),(142,256),(40,143),-1,(.686,.571,380,266,-44,-2)),
8: ((155,89),51,(151,150),(211,165),(272,52),(239,194),1,(.214,.269,382,334,-30,-29)),
9: ((135,121),56,(183,183),(211,233),(99,241),(85,184),-1,(.739,.663,331,259,-9,22)),
10:((163,84),55,(165,157),(101,186),(64,327),(166,100),-1,(.485,.50,409,250,-84,16)),
11:((213,150),55,(158,211),(111,222),(231,262),(274,271),1,(.272,.169,303,369,24,12)),
12:((183,147),57,(185,205),(215,250),(56,258),(54,374),-1,(.652,.58,388,445,-11,-13)),
13:((194,136),52,(146,203),(107,249),(226,273),(276,260),1,(.327,.376,388,312,-11,19)),
14:((169,83),47,(180,149),(130,169),(57,105),(58,205),-1,(.645,.565,394,282,-42,-4)),
15:((182,111),49,(161,182),(210,225),(275,130),(306,54),1,(.332,.268,319,384,19,4)),
16:((201,101),51,(196,161),(144,204),(52,164),(47,130),-1,(.659,.735,385,279,-12,-4)),
17:((165,145),52,(144,216),(213,232),(265,178),(231,139),1,(.31,.36,316,248,3,33)),
18:((196,92),48,(193,155),(121,189),(49,201),(97,310),-1,(.673,.496,410,372,-27,-14)),
}
def sat(x):return max(0.,min(1.,x))
def ramp(a,b,x):
    v=sat((x-a)/(b-a));return v*v*(3.-2.*v)
def S(a,b,x):
    v=np.clip((x-a)/(b-a),0.,1.);return v*v*(3.-2.*v)
def axis(x,y,angle):
    c=cos(angle);s=sin(angle)
    return x*c-y*s,x*s+y*c
def segment(x,y,p,q):
    i,j=p;dx=q[0]-i;dy=q[1]-j
    f=np.clip(((x-i)*dx+(y-j)*dy)/(dx*dx+dy*dy+1e-5),0,1)
    return np.hypot(x-i-dx*f,y-j-dy*f)
def mesh(slices=128):
    stride=slices+1
    nx,ny=np.meshgrid(np.linspace(0,320,stride,dtype='f4'),np.linspace(0,480,3*slices//2+1,dtype='f4'))
    idx=np.arange(nx.size,dtype='u4').reshape(nx.shape)[:-1,:-1].ravel()[:,None]
    ids=idx+np.array([0,1,stride,1,stride+1,stride],dtype='u4')
    return nx.ravel(),ny.ravel(),ids.ravel()
class Rig:
    def __init__(self,n,xx,yy):
        self.n=n
        (fx,fy),r,(nx,ny),sh,wr,gr,side,self.frustum=SURVEY[n]
        self.face=(fx,fy)
        self.neck=(nx,ny)
        self.r=r
        self.sh=sh;self.wr=wr;self.gr=gr;self.side=side
        self.X=x=np.r_[np.array([gr[0],fx],dtype='f4'),xx]
        self.Y=y=np.r_[np.array([gr[1],fy],dtype='f4'),yy]
        self.buffer=np.zeros((xx.size,6),dtype='f4')
        self.buffer[:,0]=xx/320.
        self.buffer[:,1]=yy/480.
        # Tapered volumes for skull, cheek plane, collar, sleeves and forearm.
        body=np.maximum(0.,1.-((x-163)/152)**2-((y-252)/280)**2)**.65
        skull=np.maximum(0.,1.-((x-fx)/(1.27*r))**2-((y-fy)/max(ny-fy,r*1.48))**2)**.62
        nose=np.exp(-((x-fx-side*.27*r)/(.32*r))**2-((y-fy-.28*r)/(.56*r))**2)
        jaw=1.-S(-.4*r,.7*r,y-ny)
        hair=1.-S(1.08*r,1.84*r,abs(x-fx))
        face=jaw*hair
        grip=segment(x,y,wr,gr)
        arm=segment(x,y,sh,wr)
        sleeve=1.-S(14.,77.,arm)
        tool=1.-S(29.,79.,grip)
        if n==1:
            face=np.maximum(face,(1.-S(146,205,y))*(1.-S(195,218,x)))
            tool=1.-S(26,80,np.hypot(x-55,y-216))
        if n==2:tool=np.maximum(tool,S(200,245,x)*(1.-S(220,277,y)))
        if n==3:tool=np.maximum(tool,(1.-S(67,148,x))*(1.-S(176,253,y)))
        if n==4:tool=np.maximum(tool,S(201,230,x)*(1.-S(213,278,y)))
        if n==5:
            tool=(1.-S(128,200,x))*(1.-S(247,261,y))
            sleeve*=1.-S(218,262,y)
        if n==7:tool=np.maximum(tool,1.-S(46,86,segment(x,y,(9,49),(139,260))))
        if n==8:tool=np.maximum(tool,S(wr[0]-66,wr[0]-15,x)*S(fy-18,fy+36,y))
        if n==9:tool=np.maximum(tool,(1.-S(124,196,x))*S(147,201,y)*(1.-S(259,329,y)))
        if n==10:tool=sleeve=0*x;face=jaw
        if n==11:tool=1.-S(39,100,grip)
        if n==12:tool=1.-S(42,98,np.abs(x-wr[0]))
        if n==14:tool=np.maximum(tool,(1.-S(96,150,x))*(1.-S(272,352,y)))
        if n==17:face=jaw
        if n==18:tool=np.maximum(tool,1.-S(22,82,segment(x,y,(36,117),(97,313))))
        head=1.-S(.72,1.22,np.hypot((x-fx)/r,(y-fy)/(r*1.22)))
        tool*=1.-head
        if n==17:
            tool=np.maximum(tool,S(201,214,x)*(1.-S(174,216,y))*S(80,117,y))
        if n==13:tool=np.maximum(tool,S(204,230,x)*S(181,213,y)*(1.-S(263,326,y)))
        self.tool=tool
        self.arm=np.maximum(sleeve*.7*(1.-head),tool)
        self.head=face*(1.-tool)
        self.relief=body*44+skull*.54*r+nose*.23*r+sleeve*11+tool*23
        if n in (2,4,5,7,9,12,13,14,15,17,18):
            self.relief+=tool*(64.-self.relief)
        self.wind=(.3+.7*S(40,135,abs(x-nx)))*S(ny-43,ny+61,y)*(1.-self.arm)*(1.-face)
        self.phase=x*.057+y*.016
        self.buffer[:,5]=self.head[2:]
    def sample(self,u,t):
        n=self.n;sg=self.side
        x,y=self.X,self.Y
        nx,ny=self.neck;fx,fy=self.face
        # One motivated action per shot. Hold the end of each movement.
        act=ramp(.09,.83,u)
        reach=ramp(.08,.69,u)
        draw=ramp(.00,.38,u)-.54*ramp(.4,.85,u)
        pulse=sin(pi*u)
        breath=sin(2.37*t+.96*n)
        rise=reach-.55
        dx,dy,rot,twist=0,0,0,0
        nod,turn,tip=.09*breath,sg*rise*.32,-.054*breath
        if n==1:
            nod=.22*(act-.52);tip=-.15*(act-.5)
            dx,dy,rot=-10*rise,-54*rise,.17*draw
        elif n==2:
            snip=ramp(.44,.55,u)
            nod=.15*(.5-act);turn=.22*rise
            dx,dy,rot=14*rise-6*snip,-21*rise+12*snip,-.086*draw
        elif n==3:
            sway=sin(9*t-.7)*(.94-.6*u)
            dx,dy,rot=5*sway,-29*rise,.16*sway
            tip=.17*(act-.3);nod=-.17*(act-.4)
        elif n==4:
            dx,dy,twist=-14*rise,-36*rise,.57*(act-.47)
            tip=.12*rise;nod=.15*rise;turn=.4*(act-.5)
        elif n==5:
            rise=ramp(.06,.78,u)
            dx,dy,rot=-18*rise,-39*rise,-.19*rise
            nod=-.18*(act-.5);tip=.1*(act-.4)
        elif n==6:
            dx,dy,rot,twist=26*rise,-29*rise,.26*rise,.28*rise
            nod=.19*(act-.5);turn=.35*rise
        elif n==7:
            slash=ramp(.28,.65,u)
            dx,dy,rot=-12*(slash-.5),24*(slash-.5),-.32*(slash-.55)
            nod=-.14*rise;turn=-.37*rise
        elif n==8:
            pull=ramp(.16,.53,u)-.28*ramp(.52,.9,u)
            dx,dy,rot=-18*(pull-.5),-59*(pull-.5),.14*sin(6*t)
            tip=-.12*rise;nod=-.16*rise
        elif n==9:
            dx,dy,rot=-12*rise,-32*rise,-.048*draw
            nod=-.18*rise;tip=-.17*rise
        elif n==10:
            nod=.28*(act-.6);turn=.27*(act-.5);tip=.034*breath
        elif n==11:
            dx,dy,rot=32*rise,-28*rise,-.08*rise
            nod=.18*rise;turn=-.25*rise
        elif n==12:
            slam=ramp(.27,.55,u)
            dx,dy,rot=6*rise,79*(slam-.65)+19*(1.-ramp(0,.24,u)),-.033*rise
            nod=-.23*(slam-.5);tip=-.13*(slam-.5)
        elif n==13:
            dx,dy,rot=24*rise,30*rise,.10*rise
            nod=-.19*rise;tip=.16*rise
        elif n==14:
            dx,dy,rot=5*rise,-38*rise,.104*sin(4.4*t-.8)
            nod=.22*rise;turn=-.34*rise
        elif n==15:
            dx,dy,rot=39*rise,-26*rise,-.28*rise
            turn=.34*rise;tip=.08*rise
        elif n==16:
            dx,dy,rot=-29*rise,-39*rise,.12*rise
            nod=.2*rise;turn=-.32*rise
        elif n==17:
            dx,dy,twist=-10*rise,-30*rise,-.51*rise
            turn=.29*rise;tip=.14*rise
        elif n==18:
            stroke=ramp(.09,.73,u)
            dx,dy,rot=62*(stroke-.5),39*(stroke-.5),-.40*(stroke-.5)
            tip=-.09*rise;nod=-.18*rise
        return self.project(u,t,dx,dy,rot,twist,nod,turn,tip,act,rise,breath,
                            slam if n==12 else 0.,ramp(.39,.55,u)-.27*ramp(.55,.76,u))
    def project(self,u,t,dx,dy,rot,twist,nod,turn,tip,act,rise,breath,slam,hinge):
        n=self.n;sg=self.side
        x,y=self.X,self.Y
        nx,ny=self.neck
        # Rotate local rigid volumes around their bone sockets before skinning.
        z=self.relief
        hx,hz=axis(x-nx,z-37.,turn)
        hy,hz=axis(y-ny,hz,nod)
        hx,hy=axis(hx,hy,tip)
        bx=x+(hx+nx-x)*self.head
        by=y+(hy+ny-y)*self.head
        bz=z+(hz+37-z)*self.head
        wx,wy=self.wr
        ax,az=axis(x-wx,z-64,twist)
        ax,ay=axis(ax,y-wy,rot)
        bx+=dx*self.arm+(ax+wx-x)*self.tool
        by+=dy*self.arm+(ay+wy-y)*self.tool
        bz+=(az+64-z+rise*16)*self.tool
        # Rigid scissor leaves close about their brass pin, with a tiny rebound.
        if n==2:
            angle=-.193*hinge*np.tanh((x-279.)*.32)*(1.-S(147,165,y))*S(217,248,x)
            cx=x-279;cy=y-160
            bx+=cx*(np.cos(angle)-1)-cy*np.sin(angle)
            by+=cx*np.sin(angle)+cy*(np.cos(angle)-1)
        if n==1:
            silk=(1.-S(118,202,x))*(1.-S(155,189,y))
            by+=(15*np.sin(t*5+x*.034)-12*act)*silk
            bx+=6*np.sin(y*.035-t*6)*silk
            bz+=20*np.sin(t*5+x*.023)*silk
        if n==4 or n==7:
            plume=S(80,155,sg*(nx-x))*S(34,118,y)
            by+=plume*(9*np.sin(y*.04+x*.047+5*t)+7*breath)*(1.-self.tool)
        if n==10:
            split=S(212,321,y)*np.tanh((x-165)*.11)
            bx+=split*12*(act-.2)
            by+=S(210,312,y)*(-29*rise)
        # Delayed robe folds travelling in the wind; the root follows respiration.
        bx+=self.wind*(6*np.sin(self.phase-3.*t)+6*np.sin(.017*y-2*t))*sg
        bz+=self.wind*14*np.sin(self.phase-3*t)
        by+=self.wind*4*np.cos(self.phase-3*t)
        by-=(3*breath+1.8*sin(t*5))*S(480,139,y)
        sway=.036*sin(n+u*3)-.056*sg*(u-.5)
        if n==12:sway+=.088*(.5-slam)
        if n==14:by+=4*cos(t*7)
        if hasattr(self,'articulate'):
            bx,by,bz=self.articulate(t,bx,by,bz)
        bx,by=axis(bx-158,by-367,sway)
        bx,bz=axis(bx,bz-21,sg*(.092-.203*u))
        # True perspective in a 3D pinhole camera. Canvas-to-camera distance
        # changes from a mid-shot to a waist or chest close-up.
        a,b,h0,h1,top0,top1=self.frustum
        q=.27*u+.73*(1-(1-u)**2.25) if n%3 else .61*u+.39*u*u*u
        height=h0*(h1/h0)**q
        top=top0+(top1-top0)*q
        centre=a+(b-a)*q
        w=1.-bz/(780.+height*.81)
        px=centre+(bx-2)/(height*w)*.5625
        py=(by+367-top)/(height*w)
        self.buffer[:,2]=px[2:]
        self.buffer[:,3]=py[2:]
        self.buffer[:,4]=bz[2:]/320
        return self.buffer,(float(px[0]),float(py[0])),(float(px[1]),float(py[1]))
