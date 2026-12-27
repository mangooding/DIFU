"""Shared surface builder. Metres, right-handed, Y up; angles in degrees."""
import sys, math
from pathlib import Path
from functools import lru_cache
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'.lib'))
import numpy as np
from math import radians, cos, sin

def T(x=0,y=0,z=0):
    a=np.eye(4);a[:3,3]=(x,y,z);return a
def scale(x,y=None,z=None):return np.diag([x,x if y is None else y,x if z is None else z,1.])
def rotation(axis,angle):
    c,s=cos(radians(angle)),sin(radians(angle))
    x,y=(axis+1)%3,(axis+2)%3
    a=np.eye(4);a[x,x]=a[y,y]=c;a[x,y]=-s;a[y,x]=s
    return a
def X(degrees):return rotation(0,degrees)
def Y(degrees):return rotation(1,degrees)
def Z(degrees):return rotation(2,degrees)
def R(rx,ry,rz):return Y(ry)@X(rx)@Z(rz)
def norm(v):
    return v/np.maximum(1e-11,np.linalg.norm(v,axis=-1,keepdims=True))
def p3(a,x=0,y=0,z=0):return (a@np.array([x,y,z,1]))[:3]
def axes(x,y,z):
    a=np.eye(4);a[:3,:3]=np.array([x,y,z]).T;return a
def perpendicular(d):
    return norm(np.cross(d,np.eye(3)[np.argmin(abs(d))]))
@lru_cache(None)
def circle(n):
    a=np.arange(n)*(math.tau/n)
    return np.cos(a),np.sin(a)
@lru_cache(None)
def inds(r,c,wrap):
    a=np.arange(r*c).reshape(r,c)
    b=np.roll(a,-1,axis=1)
    if not wrap:a=a[:,:-1];b=b[:,:-1]
    return np.stack([a[:-1],a[1:],b[:-1],b[:-1],a[1:],b[1:]],-1).reshape(-1,3)
def pigment(col):
    if isinstance(col,str):return np.frombuffer(bytes.fromhex(col.lstrip('#'))[:3],'u1').astype('f4')/255
    col=np.array(col,dtype='f4')
    return col/255 if col.max()>2 else col

class Model:
    def __init__(self):
        self.bones={}
        self.v=[];self.f=[];self.count=0
        self.parent=None
    def part(self,bone,transform):
        part=Model()
        if self.parent is None:part.parent=self;part.tag=bone;part.mat=transform
        else:part.parent=self.parent;part.tag=self.tag;part.mat=self.mat@transform
        return part
    def mesh(self,bone,points,faces,color,mat=0.):
        xyz=np.asarray(points,dtype='f4').reshape(-1,3)
        if self.parent is not None:
            return self.parent.mesh(self.tag,xyz@self.mat[:3,:3].T+self.mat[:3,3],faces,color,mat)
        idx=np.asarray(faces,dtype='i4').reshape(-1,3)
        v=np.zeros((len(xyz),11),dtype='f4')
        v[:,:3]=xyz;v[:,6:9]=pigment(color);v[:,9]=mat
        v[:,10]=self.bones.setdefault(bone,len(self.bones))
        self.v.append(v);self.f.append(idx+self.count);self.count+=len(v)
    def grid(self,bone,points,color,mat=0.,wrap=False):
        p=np.asarray(points,dtype='f4');r,c=p.shape[:2]
        self.mesh(bone,p,inds(r,c,wrap),color,mat)
    def tri(self,bone,a,b,c,color,mat=0.):self.mesh(bone,[a,b,c],[[0,1,2]],color,mat)
    def ball(self,bone,center,radii,color,mat=0.,rot=(0,0,0),seg=16,rings=10):
        ca,sa=circle(seg);a=np.linspace(-1.57079,1.57079,rings+1)[:,None]
        p=np.stack(np.broadcast_arrays(np.cos(a)*ca,np.sin(a),np.cos(a)*sa),axis=-1)*radii
        self.grid(bone,p@R(*rot)[:3,:3].T+center,color,mat,True)
    def box(self,bone,center,size,color,mat=0.,rot=(0,0,0)):
        a=np.array([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])*size*.5
        p=a@R(*rot)[:3,:3].T+center
        f=np.array([[0,1,2,3],[4,5,6,7],[0,1,5,4],[3,2,6,7],[0,4,7,3],[1,5,6,2]])
        self.mesh(bone,p[f],np.arange(6)[:,None]*4+np.array([0,1,2,0,2,3]),color,mat)
    def tube(self,bone,points,radius,color,mat=0.,seg=8,closed=False):
        p=np.asarray(points,dtype=float)
        if len(p)<2:return
        rad=np.broadcast_to(np.asarray(radius).reshape(-1),(len(p),))
        keep=np.r_[True,np.linalg.norm(np.diff(p,axis=0),axis=1)>1e-7]
        p,rad=p[keep],rad[keep]
        if closed and len(p)>1 and np.linalg.norm(p[0]-p[-1])<1.e-6:p,rad=p[:-1],rad[:-1]
        if len(p)<2:return
        if closed:d=norm(np.roll(p,-1,axis=0)-np.roll(p,1,axis=0))
        else:
            d=norm(np.diff(p,axis=0))
            d=norm(np.vstack((d[0],d[:-1]+d[1:],d[-1])))
        # Parallel transport avoids the twists produced by a fixed Frenet up vector.
        u=np.empty_like(p);u[0]=perpendicular(d[0])
        for i in range(1,len(d)):
            q=u[i-1]-d[i]*np.dot(d[i],u[i-1]);v=np.linalg.norm(q)
            u[i]=q/v if v>.0001 else perpendicular(d[i])
        v=np.cross(d,u)
        ca,sa=circle(seg)
        g=p[:,None,:]+np.maximum(.000001,rad)[:,None,None]*(u[:,None,:]*ca[None,:,None]+v[:,None,:]*sa[None,:,None])
        if closed:g=np.concatenate((g,g[:1]))
        self.grid(bone,g,color,mat,True)
    def rod(self,bone,start,end,radius,color,mat=0.,seg=12):
        a=np.array(start);b=np.array(end)
        if np.linalg.norm(a-b)<1.e-7:return
        d=norm(b-a);i=perpendicular(d);j=np.cross(d,i)
        ca,sa=circle(seg)
        v=ca[:,None]*i+sa[:,None]*j
        r,s=np.broadcast_to(radius,(2,))
        p=a+v*r;q=b+v*s
        self.grid(bone,[p,q],color,mat,True)
        idx=np.stack([np.arange(seg),np.roll(np.arange(seg),-1),np.full(seg,seg)],axis=1)
        self.mesh(bone,np.vstack((p,a)),idx,color,mat);self.mesh(bone,np.vstack((q,b)),idx,color,mat)
    def ring(self,bone,center,radius,wire,color,mat=0.,rot=(0,0,0),seg=40):
        c,s=circle(seg);x,y=circle(8)
        r=radius+wire*x
        p=np.stack(np.broadcast_arrays(c[:,None]*r,s[:,None]*r,wire*y),axis=-1)
        p=p@R(*rot)[:3,:3].T+center
        self.grid(bone,np.concatenate([p,p[:1]]),color,mat,True)
    def loft(self,bone,levels,color,mat=0.,seg=24,rot=(0,0,0)):
        ca,sa=circle(seg);p=[]
        for row in levels:
            y,rx,rz,cx,cz=tuple(row)+(0.,)*(5-len(row))
            p.append(np.stack([cx+ca*max(.000001,rx),np.full(seg,y),cz+sa*max(.000001,rz)],-1))
        self.grid(bone,np.asarray(p)@R(*rot)[:3,:3].T,color,mat,True)
    def bake(self):
        v=np.vstack(self.v);f=np.vstack(self.f).astype('i4')
        assert np.isfinite(v).all() and f.min()>=0 and f.max()<len(v)
        a,b,c=v[f,:3].transpose(1,0,2)
        n=norm(np.cross(b-a,c-a))
        for j in range(3):
            for i in range(3):
                v[:,3+j]+=np.bincount(f[:,i],weights=n[:,j],minlength=len(v))
        v[:,3:6]=norm(v[:,3:6])
        v[np.linalg.norm(v[:,3:6],axis=1)<.01,4]=1
        return v,f
