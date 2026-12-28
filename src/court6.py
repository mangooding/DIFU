"""The silk of the first court is one connected, tapered surface.
Each transverse row is carried by its own tangent frame."""
from bronze4 import np,norm,axes,p3,T,Y
from blocking4 import ease
from math import sin,pi
import court5

N=69
def build(m,n):
    court5.build(m,n,ribbon=False)
    if n!=1:return
    # Bake normals on a straight strip before attaching it to the local frames.
    v=np.linspace(0,1,N)[:,None]
    a=np.arange(20)*pi/10
    width=.007+.014*(1.-v)+.026*np.sin(v*pi)**.78
    x=width*np.cos(a)
    y=np.broadcast_to(v,x.shape).copy()
    z=.006*(1.-.8*v)*np.sin(a)
    dye=np.broadcast_to([.79,.046,.044],x.shape+(3,)).copy()
    dye[:,[0,10]]=[.92,.29,.087]
    m.grid('ribbon0',np.stack([x,y,z],-1),dye.reshape(-1,3),.32,True)
    band=m.v[-1].reshape(N,20,11)
    for j in range(N):
        band[j,:,10]=m.bones.setdefault('ribbon'+str(j),len(m.bones))

def animate(n,t,b):
    if n!=1:return
    src=p3(b['mouth'])
    def track(q):
        return src+np.array([-.84*q-.19*sin(8*q-t*3)*q,
           .22*q+.16*sin(10*q-4*t)*q+.19*q*ease(1.,3.,t),
           .47*sin(3.06*q)+.32*q])
    for j in range(N):
        q=j/(N-1)
        y=norm(track(q+.001)-track(q-.001))
        x=norm(np.cross(y,[0.,1.,0.]))
        b['ribbon'+str(j)]=T(*track(q))@axes(x,y,np.cross(x,y))@Y(14+75*q*sin(8*q+3*t))@T(0,-q,0)
