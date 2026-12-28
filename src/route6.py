"""Nocturne. One sweep per court. Five shared vertical travelling shots,
six portrait matches and six cuts on wide silhouettes.
Coordinates in metres, +Y up, -Z toward the back of the proscenium.
"""
from math import sin,cos,radians,atan2,exp
from bronze4 import T,Z,Y,np,p3,axes,norm,scale
from dais4 import view_matrix
from descent5 import angle,R,spline
from blocking4 import ease,bell

# Each row sets the approach, beat and departure azimuth, the height
# of the early and late crane, framing width, and attention to the hand.
TRACKS=[
 ( 58, 22,  5, .44,1.64,1.64,.24),
 (-31, 15, 62,1.52, .41,1.84,.21),
 ( 73,-16,-41, .48,1.80,1.96,.21),
 (-51,-20,  4,1.90,1.31,1.95,.26),
 ( 52,  8,-68,2.12, .58,2.03,.43),
 (-29,-10, 58, .47,1.35,1.62,.19),
 ( 46, 12,-31, .32,1.15,2.48,.23),
 (-35, 23, 66,1.68, .61,2.13,.33),
 ( 66, 21,-50,2.21,1.29,1.92,.35),
 (-71, -8, 45, .42, .82,2.06,.11),
 ( 40, 19,-60, .78,1.65,1.84,.24),
 (-67,-42, 40,1.60, .98,2.69,.19),
 ( 74,  8,-46, .52,1.85,2.03,.42),
 (-41, 15, 62,1.34, .37,1.94,.31),
 ( 35,-20,-65,2.22,1.68,1.73,.18),
 (-53,-15, 49, .34, .71,2.16,.34),
 ( 64,  3,-47,2.36,1.41,1.83,.24),
 (-51, -5, 21, .52, .78,1.91,.26)]
# Shots 1/2, 4/5, etc. share a close scale. Shots 2/3, 5/6 etc.
# share a wide start or end point without forcing the same horizon.
MATCH=[(24,1.19,31,1.62),(-25,1.48,34,1.61),(-18,1.60,35,1.40),
       (19,1.51,37,1.19),(-16,1.43,34,1.60),(26,1.63,33,1.32)]
PAN=[(26,6.6,8.8,62),(-22,6.2,1.42,60),(-49,6.4,6.2,65),
     (-47,5.8,2.63,62),(31,6.25,7.2,62),(14,6.4,1.94,65)]

def insert(n,t):
    return (n in (2,8,14) and t>=4.875) or (n in (3,9,15) and t<.875)

def carrier(n):
    from procession6 import road,pilgrims
    kind,L,count,d,frame,pitch=road(n)
    return min((x for x in pilgrims(n) if x[-1]=='lamp'),
               key=lambda x:abs(x[1]+d*.255*(.45 if n%3==0 else 5.45)-L*.52))

def tracking(n,t):
    # Follow a lantern across the join. Change the surrounding court,
    # leaving the relative movement of the camera and the feet intact.
    from procession6 import road,pilgrims
    kind,L,count,d,frame,pitch=road(n)
    _,u,_,h,_=carrier(n)
    u+=d*.255*t
    z=t if n%3==0 else t-6.
    target=p3(frame(u),0,.36*h,0)
    q={2:1,3:1,8:-1,9:-1,14:1,15:1}[n]
    dist=2.24-z*.52
    outside=n in (3,8,14)
    origin=p3(frame(u,dist if outside else -dist),0,(2.24 if n==9 else 1.48)-.43*z,q*d*(2.4+z*.22))
    view=Z(q*z*3)@view_matrix(origin,target)
    k=np.tan(radians(31-z*3)*.5)
    near=.075;far=210.
    proj=np.array([[.5625/k,0,0,0],[0,1/k,0,0],[0,0,-(far+near)/(far-near),-2*far*near/(far-near)],[0,0,-1.,0.]])
    lens=view[:3,:3].T@np.diag([k/.5625,k,-1])
    return origin,proj@view,lens,np.linalg.norm(origin-target)

def camera(n,t,b):
    if insert(n,t):return tracking(n,t)
    a,c,e,h1,h2,z,w=TRACKS[n-1]; s=1 if n%2 else -1
    full=1.14 if n in (3,4,7,8,10,12,16,18) else 1.03
    close,dist,fov,y=MATCH[(n-1)//3]
    az,rad,alt,f=PAN[(n-1)//3]
    lift=.14 if n in (12,13) else 0.
    # Time, azimuth, horizontal radius, eye height, FOV, roll,
    # head tracking, emphasis on the prop, height of the open frame.
    def portrait(time):return (time,close,dist,y,fov,0,1,.10,full)
    def wide(time):return (time,az,rad,alt,f,0,0,0,1.65 if alt>5 else 1.37)
    B=angle(n+1) if n<18 else 0
    if n%3==1:
        A=angle(n)
        path=[(0,A,R,13,63,0,0,0,1.),(.175,A,R,8.80,63,10*s,0,0,1.),
              (.55,A*.78+a*.22,6.17,5.49,65,9*s,0,0,1.90)]
    elif n%3==2:
        path=[portrait(0),(.47,.73*close+.27*a,dist+.31,y+.047,fov+3,s,1,.16,full)]
    else:
        path=[wide(0),(.74,.52*az+.48*a,5.4,.61*alt+.39*h1,54,-3*s,0,0,1.21)]
    if n in (3,5,6,11,15,16,17):
        # Reveal the face early, then step back with the hand.
        path.extend([(1.48,a,3.20,h1,43,1.1*s,.23,.34,full),
                     (2.25,.61*c+.39*a,z-.17,1.69+lift,32,-2*s,.96,.19,full),
                     (3.11,c,z+.36,1.35+lift,36,s,.79,w,full),
                     (4.28,e,3.56,h2,43,1.7*s,0,0,full)])
    else:
        path.extend([(1.52,a,3.69,h1,43,-1.5*s,0,0,full),
                     (2.18,.55*a+.45*c,3.10,1.04+.16*h1,42,-3*s,.18,w,full),
                     (3.03,c,z,1.47+lift,33 if n!=12 else 37,1.6*s,.98,w,full),
                     (3.91,c*.55+e*.45,z+.33,1.56+lift,36,.6*s,.72,w,full),
                     (4.65,e,3.56,h2,43,-1.4*s,0,0,full)])
    if n==18:
        path.extend([(5.11,9,3.1,1.11,45,0,.17,.21,1.28),
                     (6.,-5,1.6,1.43,43,-3,.75,.25,1.3)])
    elif n%3==1:
        path.extend([(5.28,.51*e+.49*close,2.24,1.58,39,1.5*s,.68,.29,full),portrait(6)])
    elif n%3==2:
        path.extend([(5.42,.36*e+.64*az,5.36,.55*alt+.45*h2,55,4*s,0,0,1.36),wide(6)])
    else:
        path.extend([(5.28,.29*e+.71*B,5.22,4.36,58,7*s,0,0,1.23),
                     (5.72,B,R,1.23,63,16*s,0,0,1.),
                     (5.825,B,R,-.8,63,10*s,0,0,1.),(6.,B,R,-5.,63,0,0,0,1.)])
    az,r,h,fov,roll,face,hand,center=spline(t,path)
    head=p3(b['head']);prop=p3(b['prop'])
    aim=head*(1-hand)+hand*prop
    aim[1]+=.036 if n not in (7,12) else -.065
    aim[2]+=.061
    target=np.array([.035*s,center,.03])*(1-face)+face*aim
    dt=t-3 if n!=12 else t%3-1.5
    if dt>0:target[1]+=(.021 if n in (7,8,10,11,12,16) else .004)*sin(dt*31)*exp(-6.4*dt)
    az=radians(az)
    axis=np.array([sin(az),0.,cos(az)])
    gate=1.-ease(.18,.57,t) if n%3==1 and n>1 else ease(5.27,5.72,t) if n%3==0 and n<18 else 0.
    pos=r*axis+(1-gate)*np.array([target[0],0.,target[2]])
    pos[1]=h
    focal=np.linalg.norm(pos-target)
    if gate>0:
        elevation=(1-gate)*atan2(h-target[1],r)+gate*radians(89.99)
        target=pos-(cos(elevation)*axis+np.array([0.,sin(elevation),0.]))*max(focal,1.4)
        focal=(1-gate)*focal+gate*3.6
    view=Z(roll)@view_matrix(pos,target)
    k=np.tan(radians(fov)*.5)
    near=.075;far=210.
    proj=np.array([[.5625/k,0,0,0],[0,1/k,0,0],[0,0,-(far+near)/(far-near),-2*far*near/(far-near)],[0,0,-1.,0.]])
    lens=view[:3,:3].T@np.diag([k/.5625,k,-1])
    return pos,proj@view,lens,focal
