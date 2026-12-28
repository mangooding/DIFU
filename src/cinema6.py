"""DIFU · Nocturne. Indexed 3D raster, directional shadow, atmosphere and print."""
from render import Stage, VTX, SRC, WORK, ROOT, np, gl, Image, smooth
from players import PALETTE,rgb,titles
from bronze4 import Model,norm,p3,T
from blocking4 import skeleton,bell
import portrait6,implements4,realm5,court5,route6,dais4
import math,time,procession6,court6

def code(path):return (SRC/path).read_text('utf8')
def mat(program,key,a):program[key].write(a.T.astype('f4').tobytes())
def assign(prog,**mapping):
    for k,v in mapping.items():
        if isinstance(v,np.ndarray):v=tuple(v)
        prog[k].value=v
def project(matrix,p):
    v=matrix@np.r_[p,1]
    return tuple(.5+.5*v[:2]/max(.001,v[3]))
def animate(n,t):
    b=portrait6.pose(n,t)
    for mod in (implements4,court6,realm5,procession6):mod.animate(n,t,b)
    return b

class Studio(Stage):
    def __init__(self,width):
        super().__init__(width)
        c=self.ctx
        self.dept=c.depth_texture(self.size);self.dept.compare_func=''
        self.pic=c.texture(self.size,4)
        self.vel=c.texture(self.size,2,dtype='f2')
        self.film=c.framebuffer([self.pic,self.vel],self.dept)
        self.surface=c.framebuffer([self.pic],self.dept)
        self.still=c.texture(tuple(v//2 for v in self.size),3)
        self.refDepth=c.depth_renderbuffer(self.still.size)
        self.ref=c.framebuffer([self.still],self.refDepth)
        self.mist=c.texture(tuple(v//4 for v in self.size),4)
        self.air=c.framebuffer([self.mist])
        self.last=c.texture((4,768),4,dtype='f4')
        self.last.filter=(gl.NEAREST,gl.NEAREST)
        for tex in (self.pic,self.vel,self.still,self.mist,self.dept):tex.repeat_x=tex.repeat_y=False
        self.reflect=c.program(vertex_shader=code('sculpt6.vert'),fragment_shader=code('mirror6.frag'))
        self.reflect['joints'].value=4
        self.volume=c.program(vertex_shader=VTX,fragment_shader=code('medium6.frag'))
        assign(self.volume,depthMap=8,noiseMap=2,shadowMap=5)
        self.rays=c.vertex_array(self.volume,[])
        self.sm=c.depth_texture((2048,2048))
        self.sm.compare_func='<=';self.sm.repeat_x=self.sm.repeat_y=False
        self.shadow=c.framebuffer(depth_attachment=self.sm)
        self.bloom=c.texture(tuple(v//4 for v in self.size),3)
        self.glow=c.framebuffer([self.bloom])
        self.skeleton=c.texture((4,768),4,dtype='f4')
        self.skeleton.filter=(gl.NEAREST,gl.NEAREST)
        self.world=c.program(vertex_shader=code('sculpt6.vert'),fragment_shader=code('sculpt6.frag'))
        assign(self.world,joints=4,noiseMap=2,depthMap=5,oldBones=9,mirror=10,invSize=(1/self.size[0],1/self.size[1]))
        self.lamp=c.program(vertex_shader=code('sculpt6.vert'),fragment_shader='#version 330\nvoid main(){}')
        self.lamp['joints'].value=4
        self.sky=c.program(vertex_shader=VTX,fragment_shader=code('horizon5.frag'))
        self.dome=c.vertex_array(self.sky,[])
        assign(self.sky,noiseMap=2)
        self.print=c.program(vertex_shader=VTX,fragment_shader=code('grade6.frag'))
        assign(self.print,film=6,fog=7,depthMap=8,noiseMap=2,motionMap=11,medium=12)
        self.projector=c.vertex_array(self.print,[])
        self.hi=c.program(vertex_shader=VTX,fragment_shader="""#version 330
in vec2 uv;uniform sampler2D film;out vec4 color;
void main(){vec3 p=texture(film,uv).rgb;color=vec4(max(vec3(0.),p-.63),1.);}""")
        self.hi['film'].value=6
        self.filter=c.vertex_array(self.hi,[])
        self.spark=c.program(vertex_shader=code('ghost4.vert'),fragment_shader=code('ghost4.frag'))
        self.seeds=c.buffer(np.random.default_rng(124).random((1800,4),dtype='f4').tobytes())
        self.embers=c.vertex_array(self.spark,[(self.seeds,'4f/i','seed')])
        self.trash=[]
    def load(self,k):
        n=k-10
        for r in self.trash:r.release()
        m=Model()
        for mod in (portrait6,implements4,court6,realm5,procession6):mod.build(m,n)
        vertices,tri=m.bake()
        self.names=list(m.bones)
        print(n,len(tri),'triangles',len(self.names),'joints',flush=True)
        assert len(self.names)<=768
        c=self.ctx
        v=c.buffer(vertices.tobytes());idx=c.buffer(tri.tobytes())
        self.model=c.vertex_array(self.world,[(v,'3f 3f 3f 1f 1f','pos','normal','dye','metal','bone')],idx)
        self.castshadow=c.vertex_array(self.lamp,[(v,'3f 24x 1f 1f','pos','metal','bone')],idx)
        self.water=c.vertex_array(self.reflect,[(v,'3f 3f 3f 1f 1f','pos','normal','dye','metal','bone')],idx)
        self.prev=None
        self.label=280 if n in (1,3,5,7,9,10,12,14,16,18) else 3560
        self.mask=self.texture(titles(n,self.label),True)
        self.trash=[self.water,self.model,self.castshadow,v,idx,self.mask]
        self.nz.use(2);self.mask.use(3);self.skeleton.use(4);self.last.use(9)
        self.key,self.fill=map(rgb,PALETTE[n-1])
        self.haze=rgb('6eb0c6' if n in (4,7,8,13,15) else 'd9794c' if n in (5,6,9,10,16,18) else '8492b5')
        assign(self.sky,hue=self.haze)
        assign(self.world,ice=self.fill,fire=self.key,hue=self.haze)
        assign(self.spark,n=n,light=self.key)
        assign(self.print,tint=self.key)
    def frame(self,k,start,length,j,clean=False):
        n=k-10;u=j/143;t=j/24;c=self.ctx
        b=animate(n,t)
        joints=np.array([b[key] for key in self.names],dtype='f4')
        assert np.isfinite(joints).all(),(n,t)
        self.skeleton.write(joints.transpose(0,2,1).tobytes(),viewport=(0,0,4,len(joints)))
        eye,view,lens,focus=route6.camera(n,t,b)
        # Recover the immediately preceding shutter time even when scrubbing.
        if self.prev is None or self.prev[0]!=j-1:
            if j:
                old=animate(n,(j-1)/24)
                prior=route6.camera(n,(j-1)/24,old)[1]
                bones=np.array([old[key] for key in self.names],dtype='f4')
            else:prior,bones=view,joints
        else:_,prior,bones=self.prev
        if route6.insert(n,t)!=route6.insert(n,t-1/24):
            prior,bones=view,joints
        self.prev=(j,view,joints)
        self.last.write(bones.transpose(0,2,1).tobytes(),viewport=(0,0,4,len(bones)))
        mat(self.world,'oldView',prior)
        source=p3(b['spark'])
        bright=bell(t%3 if n==12 else t,1.5 if n==12 else 3.,.36)
        energy=(1.03 if n in (4,6,9,14,16) else .30)+.72*bright
        if route6.insert(n,t):
            source=p3(b[procession6.bone(route6.carrier(n)[0],'votive')],0,-.13)
            energy=1.77
        key=norm(np.array([(-.81 if n%3 else .85)+.051*t,.94,.50]))
        focusPt=np.array([0,1.,0])
        sun=np.diag([1/3.36,1/3.36,-1/8,1.])@dais4.view_matrix(focusPt+key*6.,focusPt)
        sun[2,3]-=.75
        c.disable(gl.BLEND|gl.CULL_FACE)
        self.shadow.use();self.shadow.clear(depth=1.);self.sm.use(5)
        c.enable(gl.DEPTH_TEST)
        # Shared cloud of incandescent dust at the splice point.
        gate=(1.-smooth(abs(6.-t)/.24) if n%3==0 and n<18 else 0.)+(1.-smooth(t/.24) if n%3==1 and n>1 else 0.)
        assign(self.print,gate=gate)
        assign(self.lamp,time=t)
        assign(self.world,time=t)
        mat(self.lamp,'projection',sun)
        self.castshadow.render()
        # Half-resolution reflected camera. Start from an inverted eye,
        # then clip geometry under the local waterline in the mirror pass.
        level=-.079 if n in (4,9,13) else -.003
        flip=T(0,level*2,0);flip[1,1]=-1.
        reflected=view@flip
        self.ref.use();self.ref.clear(depth=1.)
        mat(self.reflect,'projection',reflected)
        assign(self.reflect,time=t,light=key,hue=self.haze,point=source,fire=self.key,waterline=level)
        self.water.render()
        self.still.build_mipmaps()
        self.film.use();self.film.clear(depth=1.)
        self.surface.use()
        c.disable(gl.DEPTH_TEST)
        mat(self.sky,'lens',lens);self.sky['time'].value=t
        self.dome.render(vertices=3)
        self.film.use();self.still.use(10)
        mat(self.world,'reflectionView',reflected)
        c.enable(gl.DEPTH_TEST)
        self.sm.use(5)
        mat(self.world,'sun',sun);mat(self.world,'projection',view)
        assign(self.world,light=key,eye=eye,point=source,step1=p3(b['footL'])[[0,2]],step2=p3(b['footR'])[[0,2]],
                cue=(t,max(bright,.8*smooth((t-3.)*6.)),energy,n))
        self.model.render();self.surface.use()
        c.enable(gl.BLEND)
        c.blend_func=gl.SRC_ALPHA,gl.ONE
        self.surface.depth_mask=False
        mat(self.spark,'view',view);assign(self.spark,t=t,pin=source)
        self.embers.render(gl.TRIANGLE_STRIP,vertices=4,instances=1800)
        self.surface.depth_mask=True
        c.disable(gl.BLEND|gl.DEPTH_TEST)
        self.air.use();self.dept.use(8);self.vel.use(11)
        mat(self.volume,'sun',sun);mat(self.volume,'lens',lens)
        assign(self.volume,eye=eye,hue=self.haze,point=source,fire=self.key,cue=(t,bright,energy))
        self.rays.render(vertices=3)
        self.glow.use();self.mist.use(12);self.pic.use(6);self.filter.render(vertices=3)
        self.bloom.build_mipmaps()
        self.screen.use()
        self.bloom.use(7);self.dept.use(8)
        flash=smooth((t-5.18)/.772)**2 if n==18 else 0.
        assign(self.print,cue=(t,focus,flash,self.label/3840.),contact=project(view,source))
        self.projector.render(vertices=3)
        if not clean:
            self.title['control'].value=(k,u,t,smooth((t-(.43 if n%3==1 else .12))/.31)*smooth(((5.50 if n%3==0 else 5.86)-t)/.33))
            c.enable(gl.BLEND);c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
            self.typo.render(vertices=3);c.disable(gl.BLEND)
        return self.screen.read(components=4,alignment=1)
