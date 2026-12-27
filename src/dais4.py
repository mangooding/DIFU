"""Embroidered dais, lantern galleries, speaking silk and arcs around the actors."""
from bronze4 import T,Y,X,Z,np,p3,axes,scale,norm
from math import sin,cos,pi,radians
from blocking4 import ease,bell

def build(m,n):
    w='world';brass='b2793e';gold='e6bb72';dark='192126'
    accent='b1361b' if n in (1,2,6,10,13,14,16,18) else '387783'
    for rad,y in [(3.78,-.45),(3.56,-.31),(3.32,-.17),(3.10,-.06)]:
        m.rod(w,(0,y-.09,0),(0,y+.04,0),rad,dark,.35,96)
        m.ring(w,(0,y+.018,0),rad,.015,brass,.82,(90,0,0),96)
    m.rod(w,(0,-.07,0),(0,0,0),3.10,'334143',.49,128)
    for i,r in enumerate((.89,.93,.947,1.21,1.25,1.66,1.69,1.76,2.47,2.5,2.95,3.074)):
        m.ring(w,(0,.002,0),r,.005 if i%3 else .011,brass if i%2 else gold,.83,(90,0,0),80)
    for j in range(64):
        p=m.part(w,Y(360*j/64))
        p.box(w,(0,.004,1.079),(.021,.009,.218 if j%4==0 else .114),gold,.79)
        p.box(w,(0,.004,2.13),(.011,.008,.667),dark,.51)
        if j%2==0:
            p.box(w,(0,.003,1.464),(.034,.006,.233),brass,.78)
            p.box(w,(0,.003,1.464),(.12,.006,.123),accent,.69,(0,45,0))
            for s in (-1,1):
                p.tube(w,[(.11*s,.002,1.91),(.14*s,.002,2.14),(0,.002,2.337),(-.06*s,.002,2.216),(.033*s,.002,2.17)],.009,brass,.84,5)
    m.rod(w,(0,-.96,0),(0,-.42,0),15.,'101c22' if n%2 else '231b1b',.41,96)
    for i in range(16):
        if n in (3,4,6,7,8,9,10,11,13,14,16,17,18):continue
        p=m.part(w,Y(i*22.5+11.25)@T(0,0,-5.44))
        for y,h,r,colour in [(-.48,1.12,.34,dark),(.089,.22,.245,brass),(.372,.366,.138,dark),(.667,.26,.176,accent),(.887,.146,.24,dark)]:
            p.rod(w,(0,y-h*.5,0),(0,y+h*.5,0),r,colour,.56,8)
        p.ball(w,(0,.693,0),(.195,.245,.195),'ffa651' if n not in (4,7,8,11,15) else '9dd9e7',1.8,seg=10)
        for j in range(6):
            a=j*pi/3
            p.rod(w,(.19*cos(a),.5,.19*sin(a)),(.19*cos(a),.87,.19*sin(a)),.014,brass,.85,6)
        if i%2:
            p=m.part(w,Y(i*22.5+11.25)@T(0,-.85,-8.3))
            p.rod(w,(0,-1,0),(0,6,0),.34,dark,.47)
            for y in (.2,1.1,1.22,4.7,4.83,5.41,5.49):p.rod(w,(0,y,0),(0,y+.079,0),.403,brass,.75)
            for j in range(4):p.box(w,(0,5.+j*.21,0),(1.15+.45*j,.144,.84),brass if j==2 else dark,.67,rot=(0,45*j,0))
    if n==1:
        for i in range(34):m.rod('ribbon'+str(i),(0,0,0),(0,1,0),1.,'ed2718',.34,8)

def animate(n,t,b):
    if n!=1:return
    src=p3(b['mouth'])
    def point(q):
        return src+np.array([-.81*q-.22*sin(8*q-t*3)*q,.37*q+.16*sin(10*q-5*t)*q+.19*q*ease(1.,3.,t),.47*sin(3.06*q)+.32*q])
    for j in range(34):
        a=j/34
        root=point(a);d=point(a+1/34)-root
        v=norm(d);w=norm(np.cross(v,[0,0,1]));s=.99-.91*a
        b['ribbon'+str(j)]=T(*(root-d*.16))@axes(w,v,np.cross(w,v))@Y(85*sin(8*a+3*t))@scale(.022*s+.02*sin(pi*a),np.linalg.norm(d)*1.38,.007*s)

def view_matrix(loc,target):
    z=norm(target-loc);x=norm(np.cross(z,[0,1,0]));y=np.cross(x,z)
    return axes(x,-y,-z).T@T(*(-loc))

def camera(n,t,b):
    arcs=[(133,28,-29),(-117,-33,25),(55,11,-62),(-147,-32,21),(110,23,-34),(-65,-9,65),
          (148,16,-59),(-133,-14,44),(92,19,-32),(-115,-8,57),(129,24,-53),(-112,-24,40),
          (115,23,-28),(-145,-27,31),(136,24,-31),(-94,-12,69),(87,13,-25),(-159,-12,35)]
    start,mid,end=arcs[n-1];s=1-(1-t/6)**1.58
    control=(mid-.10*start-.44*end)/.46
    az=radians((1-s)**2*start+2*s*(1-s)*control+s*s*end)
    push=ease(2.73,5.98,t);settle=ease(.0,1.55,t)
    hero=n in (4,9,14,15,17,18)
    tall=n in (3,4,7,8,10,12,16,18)
    h0=1.02 if tall else .95
    size=(2.72 if tall else 2.48)+.42*(1-settle)-push*(1.67 if hero else 1.23)
    if n in (7,8,12):size+=.18
    height=h0+(1.55-h0)*push+.13*(1-settle)
    if n==12:height-=.116
    elev=radians((17 if n%3==1 else (-11 if n%3==2 else 31))*(1.-settle)+(-9 if n%2 else 6)*settle+(4 if n%4 else -5)*push)
    height+=.089+.039*push
    # Full figure to close portrait. Cut on the impulse to an independent lens.
    if n in (1,2,4,7,8,10,12,14,17,18) and 2.375<=t<3.875:
        delta=(t-3.)/1.5
        az=radians({1:-35,2:18,4:-20,7:23,8:24,10:-10,12:-29,14:15,17:18,18:-21}[n]+delta*18.)
        size={1:.86,2:.92,4:1.08,7:1.36,8:1.13,10:.94,12:1.21,14:1.18,17:.80,18:1.24}[n]-.11*delta
        target=p3(b['head'])*.67+p3(b['prop'])*.33
        if n==10:target=p3(b['head'])
        if n==12:target=np.array([0,1.39,.27]);size=1.49
        if n==7:target=np.array([0,1.37,.19]);size=1.49
        if n==18:target[1]+=.05
        if n==14:target[1]-=.105
        height=target[1]
        elev=radians(-4.+delta*6 if n in (1,4,10,17) else 7-7*delta)
    else:
        target=np.array([0.,height,.067+.095*push])
        if n in (1,2,4,7,8,10,12,14,17,18):
            size+=.37*push
            height-=.155*push
        else:
            size-=(.09 if n in (9,15) else .26)*push
            height+=.006*push
        if n in (3,6,13,16):
            # In these shots we see the face first, crane back to reveal the whole figure.
            rev=1.-ease(.0,2.53,t)
            az=az*(1.-rev)+radians(-14. if n in (3,16) else 13.)*rev
            size=size*(1.-rev)+.87*rev
            height=height*(1.-rev)+(p3(b['head'])[1]-.05)*rev
            elev*=1.-.91*rev
    h=np.tan(radians((40 if n%2 else 36)-9*push)*.5);dist=size/(2*h)
    age=t-3 if n!=12 else t%3-1.5
    kick=(.028 if n in (7,8,10,11,12,16) else .008)*sin(age*29)*(0. if age<0 else np.exp(-5.5*age))
    target[1]=height+kick
    loc=target+dist*np.array([sin(az)*cos(elev),sin(elev),cos(az)*cos(elev)])
    v=view_matrix(loc,target)
    near=.075;far=50
    proj=np.array([[.5625/h,0,0,0],[0,1/h,0,0],[0,0,-(far+near)/(far-near),-2*far*near/(far-near)],[0,0,-1.,0.]])
    lens=v[:3,:3].T@np.diag([h/.5625,h,-1])
    return loc,proj@v,lens,dist
