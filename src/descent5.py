"""An 18-metre drop between courts. The same well exists in both local frames.
Positions and velocities agree at each boundary, including roll and projection.
"""
from math import sin, cos, radians, exp
from bronze4 import T,X,Y,Z,np,p3,norm
from blocking4 import ease,bell
from dais4 import view_matrix

# Offset, entering azimuth, angle on the downbeat, departure, vertical FOV at
# close focus, elevation on approach, camera bias towards held object.
ROUTE=[
 (58, 48, 18,-49,30,-10,.29), (49,-42, 14, 63,31, 16,.27),
 (63, 71,-10,-42,38, -9,.23), (42,-44,-19, 47,32,  2,.22),
 (47, 85, 21,-72,39, 19,.48), (72,-58,-14, 57,35,-12,.32),
 (57, 36, 12,-30,39, -7,.25), (51,-38, 22, 66,34,  7,.34),
 (67, 70, 19,-54,32, 22,.47), (54,-62,-11, 47,34,-10,.13),
 (49, 54, 15,-70,38, 23,.29), (70,-68,-38, 29,42, -3,.32),
 (48, 52,  9,-64,35,  6,.48), (64,-57, 13, 35,34, -8,.37),
 (47, 39,-19,-58,31, 19,.28), (58,-72,-13, 48,38,-11,.32),
 (56, 56,  8,-39,31, 12,.31), (53,-33, -8, 15,33, -6,.30)]
R=4.85
def angle(n):
    return (1 if n%2 else -1)*ROUTE[n-1][0]
def anchor(n):
    return p3(Y(angle(n))@T(0,0,R))

def spline(t,keys):
    # C1 Hermite. Suppress overshoot at height and radius extrema.
    keys=np.array(keys,float);u=keys[:,0];x=keys[:,1:]
    v=np.diff(x,axis=0)/np.diff(u)[:,None]
    d=np.vstack((v[0],(v[1:]+v[:-1])*.5,v[-1]))
    d[1:-1]=np.where(v[1:]*v[:-1]<=0,0,d[1:-1])
    i=min(len(keys)-2,max(0,np.searchsorted(u,t)-1))
    dt=u[i+1]-u[i];f=(t-u[i])/dt;w=f*f*(3-2*f)
    return (1-w)*x[i]+w*x[i+1]+dt*f*(1-f)*((1-f)*d[i]-f*d[i+1])

def camera(n,t,b):
    _,a,c,e,f,h,bias=ROUTE[n-1];s=1 if n%2 else -1
    A=angle(n);B=angle(n+1) if n<18 else -55
    # The 3D tunnel is traversed at 24 m/s, with no cut in the camera axis.
    # The two end knots constrain the Hermite derivatives at the splice.
    tall=n in (3,4,7,8,10,12,16,18)
    # Alternate wall-skimming and high panoramic entrances. At t=.18
    # the camera is still inside the bore, so keep offsets zero there.
    wide=n in (1,3,5,6,7,10,11,12,14,16,17,18)
    arch=n in (2,4,8,9,13,15)
    pull=n in (3,6,9,11,13,15,17)
    z={1:1.68,2:1.81,3:2.1,4:1.88,5:2.22,6:2.1,7:2.24,8:2.16,9:1.85,10:1.99,
       11:2.14,12:2.34,13:2.07,14:2.07,15:1.93,16:2.07,17:1.81,18:2.13}[n]
    # azimuth, focus distance (or radius in the approach), vertical FOV, tilt, roll, face
    route=[
        (.0,A,R,63,89.99,0,0),(.18,A,R,63,89.99,14*s,0),
        (.49,(A+a)/2,5.88 if wide else 5.01,72 if wide else 60,22 if wide else 32,10*s,0),
        (1.23,a,3.74 if tall else 3.46,44,h,1.4*s,0),
        (1.91,.59*a+.41*c,3.25 if not pull else z+.29,42 if not pull else f+3,h*.48,-3*s,.08 if not pull else .77),
        (2.96,c,z if not pull else z+.42,f if not pull else f+3,(-5 if n%3 else 6),2*s,.98 if not pull else .78),
        (3.82,c*.57+e*.43,2.22 if not pull else 3.3,f+2 if not pull else 42,h*-.3,3*s,.75 if not pull else .13),
        (4.61,e,3.52,45,-6 if h>0 else 11,-3*s,0),
        (5.29,B*.72+e*.28,5.12,56,41,-15*s,0),
        (5.72,B,R,63,89.99,-21.78*(-s),0),
        (5.82,B,R,63,89.99,-14*(-s),0),
        (6.,B,R,63,89.99,0,0)]
    if wide:
        route.insert(3,(.85,a*.8+A*.2,5.32,61,15 if h>0 else 6,6*s,0.))
    if arch:
        route.insert(8,(4.93,B*.47+e*.53,5.35,64,10,-9*s,0))
    if n==18:
        # The eighteenth gate opens into the light over Ksitigarbha.
        route=route[:-4]+[(5.24,11,3.67,49,5,0,0),(6.,-8,1.38,42,1,-4,.96)]
    az,dist,fov,tilt,roll,face=spline(t,route)
    tilt=min(89.99,tilt)
    az,el=radians(az),radians(tilt)
    head=p3(b['head']);hand=p3(b['prop'])
    aim=(1-bias)*head+bias*hand
    aim[1]+=.035 if n not in (7,12,14) else -.12
    target=np.array([.04*s,1.10 if tall else 1.,.04])
    target+=face*(aim-target)
    pulse=t-3 if n!=12 else t%3-1.5
    if pulse>=0:target[1]+=(.023 if n in (7,8,10,11,12,16) else .006)*sin(pulse*29)*exp(-6.*pulse)
    direction=np.array([sin(az),0.,cos(az)])
    loc=target+dist*cos(el)*direction
    loc[1]+=dist*sin(el)
    # Decouple the crane from the optical axis as it leaves or enters a shaft.
    if t<1.23 or (t>4.61 and n<18):
        q=t if t<1.23 else 6-t
        w=1-ease(.24,1.23 if t<1.23 else .75,q)
        y=spline(q,[(0,13),(.18,8.68),(.49,4.88),(.86,2.15),(1.23,1.51)] if t<1.23 else
                       [(0,-5),(.18,-.68),(.28,1.38),(.54,3.69),(.76,4.11),(1.39,2.1)])[0]
        pos=direction*dist;pos[1]=y
        loc+=w*(pos-loc)
        target=loc-(direction*cos(el)+np.array([0,sin(el),0]))*dist
    v=Z(roll)@view_matrix(loc,target)
    near=.075;far=210.
    k=np.tan(radians(fov)*.5)
    proj=np.array([[.5625/k,0,0,0],[0,1/k,0,0],[0,0,-(far+near)/(far-near),-2*far*near/(far-near)],[0,0,-1.,0.]])
    lens=v[:3,:3].T@np.diag([k/.5625,k,-1])
    return loc,proj@v,lens,dist

def well(m,i,height):
    """A lined shaft and openwork copper diaphragms shared by both levels."""
    p=m.part('world',T(0,height,0)@Y(angle(i))@T(0,0,R))
    w='world';g='b07039';ink='222831'
    # Numbers -7 and -8 denote well metal and inlaid luminous lines.
    p.loft(w,[(y,rad,rad) for y,rad in [(-10,1.96),(-9.1,1.58),(-8.65,1.53),(-.56,1.53),(-.24,1.75),(-.15,1.84)]],ink,-7,72)
    for j in range(24):
        a=p.part(w,Y(j*15))
        a.box(w,(0,-4.92,1.52),(.134,8.81,.117),'88563b',-7)
        a.box(w,(0,-4.92,1.45),(.019,8.81,.022),'ffc383',-8)
        for y in (-8.6,-6.88,-5.16,-3.44,-1.72):
            a.box(w,(.19,y+.067,1.416),(.18,.18,.07),g,-7,(0,6,45))
            a.box(w,(.19,y+.067,1.369),(.068,.068,.026),'ff9448',-8,(0,6,45))
    for j in range(6):
        y=-1.72*j-.34
        p.ring(w,(0,y,0),1.41,.109,g,-7,(90,0,0),64)
        p.ring(w,(0,y-.01,0),1.308,.015,'ff974c',-8,(90,0,0),64)
        p.ring(w,(0,y-.29,0),1.48,.043,'dbac72',-7,(90,0,0),64)
    p.ring(w,(0,-.11,0),1.77,.163,'794925',.83,(90,0,0),80)
    p.ring(w,(0,.006,0),1.69,.016,'ffb462',1.38,(90,0,0),80)
