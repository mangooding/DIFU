"""DIFU VIII · Embodied. A full 3-D performance on the flat Ink stage.

Only figures and their carried objects enter the geometry and shadow passes.
The handoff, plate camera, typography and schedule are shared with Ink.
"""
from math import radians,sin,cos,tan
from types import SimpleNamespace
from render import Stage,SRC,ROOT,gl,VTX,np,pose
from players import PALETTE,rgb,titles
from bronze4 import Model,norm,p3,T
from blocking4 import ease,bell
from dais4 import view_matrix
from relics import Relics
from ink7 import Studio as Ink,cue
import portrait8,props8

# Framing is an off-axis lens. The three angles give an individual arc
# around each performance, with both feet visible during at least one beat.
# x, azimuths, wide and tight vertical fields in metres, attention to hand,
# high/low camera angle, timing of the portrait.
SHOTS=[
    (.715, 55, 13,   2, 2.52,1.00,.23, -4, 3.28),
    (.292,-39, -5,  33, 2.50, .90,.36,  6, 2.95),
    (.690, 37, -4, -48, 2.65,1.04,.27, -3, 3.26),
    (.283,-36,-14,  20, 2.89,1.04,.33,  3, 3.34),
    (.706, 49,  2, -20, 2.52,1.15,.40,  8, 3.24),
    (.272,-53,-15,  12, 2.54,1.06,.29, -7, 2.92),
    (.682, 60, 16, -35, 3.11,1.44,.16, -6, 3.40),
    (.294,-52,  4,  39, 2.88,1.30,.25, -4, 3.10),
    (.667, 17, 41,   9, 2.50, .94,.38,  6, 3.47),
    (.500,-40, -5,  45, 2.84,1.27,.08, -9, 3.25),
    (.264,-60,-35,  16, 2.70,1.37,.24,  3, 2.96),
    (.712,-29,-59, -71, 2.66,1.73,.29,  5, 4.53),
    (.296,-34,-13,  23, 2.49,1.10,.38,  8, 3.13),
    (.681, 45, 13, -22, 2.59,1.18,.31, -3, 3.09),
    (.268,-50,-19,  22, 2.64,1.09,.33,  5, 3.00),
    (.715, 46, 10, -14, 2.64,1.14,.29, -6, 3.07),
    (.306,-29,  8,  40, 2.53, .93,.37,  5, 2.84),
    (.67, 48,  5, -29, 2.83,1.38,.36, -3, 3.64),
]

def rig(n,t):
    b=portrait8.pose(n,t)
    props8.animate(n,t,b)
    return b

def lens(n,t,b):
    x,a,m,d,wide,tight,attention,tilt,peak=SHOTS[n-1]
    z=t/6
    # Start with a clean silhouette. For the more contemplative gestures
    # linger on the eyes before releasing back to the whole drawing.
    start=1.36 if n!=12 else 1.82
    back=.97 if n in (2,4,6,8,10,13,15,17) else .57
    if n in (5,9,11,14,16,18):back=.30
    push=ease(start,peak,t)-back*ease(peak+.43,6.,t)
    if n==12:push=ease(start,3.39,t)-.38*ease(4.68,6.,t)
    height=wide*(tight/wide)**push
    az=radians(a+(m-a)*(.44*min(t/peak,1)+.56*ease(0,peak,t))+
                (d-m)*(.44*max(0,(t-peak)/(6-peak))+.56*ease(peak,6.,t)))
    alt=radians(tilt*(1-1.28*z)+2.1*sin(z*3.14))
    aperture=tan(radians(13.2+1.8*sin(z*3.14)))
    depth=height/(2*aperture)
    head=p3(b['head'],0,.016,.056)
    hand=p3(b['prop'])
    if n in (4,9,13,14,16,17,18):hand=p3(b['spark'])
    aim=head*(1.-attention)+hand*attention
    aim[1]+=.022 if n in (4,8,10,18) else -.037
    full=np.array([.0,.414*wide,.047])
    target=full+push*(aim-full)
    eye=target+depth*np.array([sin(az)*cos(alt),sin(alt),cos(az)*cos(alt)])
    near=.075;far=30.
    view=view_matrix(eye,target)
    proj=np.array([[.5625/aperture,0,0,0],[0,1/aperture,0,0],
                   [0,0,-(far+near)/(far-near),-2*far*near/(far-near)],[0,0,-1.,0.]])
    # See the pestle from behind the lower hand, with its head striking
    # towards the painted column and the title on the vacant left margin.
    if n==12:proj[0,0]*=-1.
    column=x+(.5-x)*(.22*push+.06*z)
    return eye,T(2*column-1.,-.078*push,0.)@proj@view,1./height

def project(matrix,p):
    q=matrix@np.r_[p,1.]
    return tuple(.5+.5*q[:2]/max(.001,q[3]))

def put(prog,**values):
    for field,val in values.items():
        if isinstance(val,np.ndarray) and val.ndim==2:
            prog[field].write(val.T.astype('f4').tobytes())
        else:prog[field].value=tuple(val) if isinstance(val,np.ndarray) else val

def family(k):
    if k.startswith('iris'):return 3
    if k.startswith(('arch','tress','beard','brow','lash')):return 2
    if k.startswith(('head','jaw','lip','lid','nose','hand','digit','mid','tip','mouth','ala')):return 1
    return 0

class Studio(Ink):
    def __init__(self,width):
        Stage.__init__(self,width)
        self.setup_ink()
        c=self.ctx
        self.relics=Relics(c)
        self.background=c.texture(self.size,4)
        self.plate=c.framebuffer([self.background])
        self.body=c.texture(self.size,4)
        self.flow=c.texture(self.size,2,dtype='f2')
        self.depth=c.depth_texture(self.size)
        self.depth.compare_func=''
        self.raster=c.framebuffer([self.body,self.flow],self.depth)
        self.palette=c.texture((4,768),4,dtype='f4')
        self.history=c.texture((4,768),4,dtype='f4')
        self.palette.filter=self.history.filter=(gl.NEAREST,gl.NEAREST)
        self.shadow=c.depth_texture((2048,2048))
        self.shadow.compare_func='<='
        self.sun=c.framebuffer(depth_attachment=self.shadow)
        for tx in (self.body,self.flow,self.depth,self.shadow,self.background):
            tx.repeat_x=tx.repeat_y=False
        vert=(SRC/'body8.vert').read_text('utf8')
        self.light=c.program(vertex_shader=vert,fragment_shader='#version 330\nvoid main(){}')
        self.light['joints'].value=4
        self.carve=c.program(vertex_shader=vert,fragment_shader=(SRC/'body8.frag').read_text('utf8'))
        put(self.carve,joints=4,oldBones=8,noiseMap=2,shadowMap=9,scenery=0,
            invSize=(1/self.size[0],1/self.size[1]))
        self.mix=c.program(vertex_shader=VTX,fragment_shader=(SRC/'bond8.frag').read_text('utf8'))
        put(self.mix,painting=10,figure=11,depthOfFigure=12,speed=13,noiseMap=2)
        self.bond=c.vertex_array(self.mix,[])
        self.trash=[]

    def open_layer(self,k):
        n=k-10;c=self.ctx
        for ob in self.trash:ob.release()
        self.trash=[]
        side=-1 if SHOTS[n-1][0]>=.5 else 1
        self.rig=SimpleNamespace(side=side)
        label=280 if side<0 else 3560
        self.mask=self.texture(titles(n,label),True)
        path=ROOT/'cast'/'court.png' if n==10 else ROOT/'art'/f'{k:02}.png'
        self.scene=self.texture(path)
        self.scene.build_mipmaps()
        self.scene.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        self.cam['k'].value=k
        model=Model()
        portrait8.build(model,n)
        props8.build(model,n)
        table,faces=model.bake()
        self.names=list(model.bones)
        assert len(self.names)<=768
        print(f'layer {n:02}: {len(faces)} triangles, {len(self.names)} joints',flush=True)
        groups=np.asarray([family(bone) for bone in self.names],dtype='f4')
        v=c.buffer(np.column_stack((table,groups[table[:,10].astype(int)])).astype('f4').tobytes())
        ids=c.buffer(faces.tobytes())
        self.actor=c.vertex_array(self.carve,[(v,'3f 3f 3f 1f 1f 1f','pos','normal','dye','metal','bone','group')],ids)
        self.caster=c.vertex_array(self.light,[(v,'3f 28x 1f 4x','pos','bone')],ids)
        self.trash=[self.actor,self.caster,v,ids,self.mask,self.scene]
        self.scene.use(0);self.scene.use(1);self.nz.use(2);self.mask.use(3)
        self.palette.use(4);self.history.use(8)
        key,fill=map(rgb,PALETTE[n-1])
        put(self.carve,key=key,fill=fill)
        put(self.mix,key=key,fill=fill,side=float(side))
        self.prev=None

    def sample(self,n,t):
        b=rig(n,t)
        eye,view,scale=lens(n,t,b)
        bones=np.asarray([b[key] for key in self.names],dtype='f4')
        assert np.isfinite(bones).all()
        return b,eye,view,scale,bones

    def prime(self,k,j):
        _,_,view,_,bones=self.sample(k-10,j/24)
        self.prev=(j,view,bones)

    def paint_cast(self,k,start,length,j):
        target=self.ctx.fbo
        c=self.ctx;n=k-10;u=j/143;t=j/24
        b,eye,view,scale,bones=self.sample(n,t)
        prior=old=None
        if self.prev and .001<j-self.prev[0]<=1.0001:
            _,prior,old=self.prev
        elif j==0:prior,old=view,bones
        else:
            _,_,prior,_,old=self.sample(n,max(0,j-1)/24)
        self.prev=(j,view,bones)
        for atlas,batch in [(self.palette,bones),(self.history,old)]:
            atlas.write(batch.transpose(0,2,1).tobytes(),viewport=(0,0,4,len(batch)))
        side=self.rig.side
        lamp=p3(b['spark'])
        pin=project(view,lamp)
        face=project(view,p3(b['head'],0,0,.09))
        # Use the actual 3D tip to drive the flat background and foreground.
        a=1-u if n in (2,6,11,15,16) else u
        x,y,z,r=pose(k,a*.70)
        if n not in (1,10,18):x-=side*.145*(1.-1./z)
        if n==10:x,y,z,r=.50,.50,1.035+.16*u,0.
        track=self.direct(n,t,u,pin,face,x,y,z,r)
        self.plate.use()
        put(self.cam,cam=track,clock=(u,t,(start+j)/24,1.))
        self.image.render(vertices=3)
        beat=bell(t%3,1.5,.35) if n==12 else bell(t,3.,.36)
        power=(1.01 if n in (4,6,9,13,14,16) else .22)+.66*beat
        direction=norm(np.array([side*(.79+.085*sin(.87*t+n)),.75,.71])+
                       .18*norm(eye-[0,1.25,0]))
        centre=np.array([0,1.17,.07])
        sun=np.diag([1/1.83,1/1.83,-1/5,1.])@view_matrix(centre+direction*3.4,centre)
        # The light pass sees no scenery. The image has no virtual floor.
        c.enable(gl.DEPTH_TEST)
        self.sun.use();self.sun.clear(depth=1.)
        put(self.light,projection=sun)
        self.caster.render()
        self.raster.use();self.raster.clear(0.,0.,0.,0.,depth=1.)
        self.shadow.use(9)
        put(self.carve,projection=view,oldView=prior,sun=sun,lamp=lamp,eye=eye,
            direction=direction,cue=(t,beat,power,n))
        self.actor.render()
        c.disable(gl.DEPTH_TEST)
        target.use()
        self.background.use(10);self.body.use(11);self.depth.use(12);self.flow.use(13)
        def sole(tag):
            pt=p3(b['foot'+tag],0,-.09,.045)
            pt[1]=0
            return project(view,pt)
        put(self.mix,ankleL=sole('L'),ankleR=sole('R'),pin=pin,cue=(t,scale,beat,n))
        self.bond.render(vertices=3)
        if n in (9,15,16):
            # Modelled flames and taut thread replace the old billboard.
            self.relics.draw(n,t,u,pin,face,side,skip_primary=True)
        elif n!=1:self.enact(n,t,u,pin,face,side)
        self.fx.paint(k,t,(start+j)/24,u,.61)
