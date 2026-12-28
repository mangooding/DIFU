"""Integrate the residents in the original projector, before dust and lettering."""
from render import Stage, FPS, ROOT, SRC, gl, np, Image, VTX, smooth, pose
import math
from typeplates import font,setline,levels,ImageDraw,ImageFilter
from puppet import mesh,Rig
from relics import Relics
NAMES="长舌鬼 红线娘 山魈 白无常 掌甑婆 旱魃 马面 黑无常 饿鬼 牛头 负碑鬼 夜叉 水鬼 钟馗 缀玉鬼 罗刹 磨鬼 崔判官".split()
PALETTE=[
 ('ff4322','e7b580'),('ff9573','959aa6'),('ecb576','b6d9e8'),('ffca6f','87ebec'),
 ('ffb959','ffd796'),('ff6823','df8a41'),('e9ffff','b9cae4'),('c9fbff','619fd3'),
 ('ffba3f','bda68a'),('ffa537','ff7c26'),('e3efef','b2c2c8'),('ffce6f','e9ac55'),
 ('ffce80','65b3b8'),('ffc264','8497aa'),('bfe1c3','78b7aa'),('ff8223','f36e29'),
 ('ffe1b1','b6b3a2'),('ff5c42','c2d3e0')]
EYES={1:(201,98,219,98),2:(174,129,196,133),4:(173,110,193,109),5:(195,144,219,149),
      6:(116,70,143,72),9:(114,123,146,119),13:(185,134,212,139),14:(157,81,184,86),
      15:(169,109,194,111),16:(187,101,217,101),17:(143,151,177,145),18:(181,90,209,92)}
def rgb(code):return tuple(i/255 for i in bytes.fromhex(code))
def titles(n,x):
    path=ROOT/'cast'/'letters'/f'{n:02}.png'
    if path.is_file():return path
    # Render a new type negative at master size, retaining the film's scale.
    path.parent.mkdir(exist_ok=True)
    label=Image.new('RGBA',(3840,2160))
    p=ImageDraw.Draw(label)
    gold=(248,217,164,255)
    setline(p,(x,725),f'{n:02}',font('times.ttf',65),gold,7)
    p.line((x-38,804,x+38,804),fill='#e56645',width=6)
    setline(p,(x,985),levels[n-1],font('STZHONGS.TTF',104),(255,248,230,255),27,True,1)
    setline(p,(x,1321),NAMES[n-1],font('STZHONGS.TTF',64),gold,22,True)
    shade=Image.new('RGBA',label.size,(4,4,3))
    shade.putalpha(label.getchannel('A').filter(ImageFilter.GaussianBlur(11)).point(lambda x:min(255,x*3)))
    Image.alpha_composite(shade,label).save(path,compress_level=2)
    return path
class Cast(Stage):
    rig_type=Rig
    def __init__(self,width):
        super().__init__(width)
        c=self.ctx
        self.relics=Relics(c)
        self.gx,self.gy,ids=mesh()
        self.vertices=c.buffer(reserve=self.gx.size*8*4,dynamic=True)
        self.element=c.buffer(ids.tobytes())
        self.sk=c.program(vertex_shader=(SRC/'skin.vert').read_text('utf8'),fragment_shader=(SRC/'skin.frag').read_text('utf8'))
        self.body=c.vertex_array(self.sk,[(self.vertices,'2f 3f 1f 2f','st','xyz','head','earlier')],self.element)
        self.sk['actor'].value=4;self.sk['noiseMap'].value=2
        self.air=c.program(vertex_shader=VTX,fragment_shader=(SRC/'atmosphere.frag').read_text('utf8'))
        self.air['noiseMap'].value=2
        self.mist=c.vertex_array(self.air,[])
        self.actor=None
        self.prev=None
    def load(self,k):
        n=k-10
        if self.actor:self.actor.release()
        if self.mask:self.mask.release()
        for tx in self.cache.values():tx.release()
        self.cache.clear()
        path=ROOT/'cast'/'court.png' if n==10 else ROOT/'art'/f'{k:02}.png'
        self.cache[k]=self.texture(path)
        self.cache[k].use(0);self.cache[k].use(1)
        self.cam['k'].value=k
        self.actor=self.texture(ROOT/'cast'/f'{n:02}.png',True)
        self.actor.build_mipmaps()
        self.actor.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        self.actor.use(4)
        self.rig=self.rig_type(n,self.gx,self.gy)
        self.prev=None
        xpos=280 if self.rig.side==-1 or n==10 else 3560
        self.mask=self.texture(titles(n,xpos),True)
        self.mask.use(3);self.nz.use(2)
        key,fill=map(rgb,PALETTE[n-1])
        self.sk['layer'].value=n
        self.sk['side'].value=float(self.rig.side)
        self.sk['key'].value=key
        self.sk['fill'].value=fill
        self.sk['eyes'].value=EYES.get(n,(0.,)*4)
        self.air['shade'].value=xpos/3840.
        self.air['lightColor'].value=key
        self.air['fogColor'].value=tuple(ch*.59 for ch in fill)
    def paint_cast(self,k,start,length,j):
        n=k-10;u=j/(length-1);t=j/FPS;s=(start+j)/FPS
        c=self.ctx;side=self.rig.side
        impact=math.exp(-max(0,u-.545)*16)*smooth((u-.5)*19) if n==12 else 0
        # Counter-track the architecture. Never push a plate's edge into frame.
        a=(1.-u) if n in (2,6,11,15,16) else u
        x,y,z,r=pose(k,a*.70)
        x-=side*.145*(1.-1./z) if n not in (1,10,18) else 0
        if n==10:x,y,z,r=.50,.5,1.035+.16*u,0.
        buf,anchor,face=self.rig.sample(u,t)
        if hasattr(self,'direct'):
            x,y,z,r=self.direct(n,t,u,anchor,face,x,y,z,r)
        elif n==12:y+=.012*impact*math.sin(65*t)
        self.cam['cam'].value=(x,y,z,r*.7)
        self.cam['clock'].value=(u,t,s,1.)
        self.image.render(gl.TRIANGLES,vertices=3)
        # Skin the relief and reproject both its surface and its effect sockets.
        last=self.prev
        if not last or not 0 < j-last[0] <= 1.000001:
            last=(j-1,buf[:,2:4])
        self.vertices.write(np.concatenate((buf,last[1]),axis=1).tobytes())
        self.prev=(j,buf[:,2:4].copy())
        self.sk['track'].value=anchor
        self.sk['cue'].value=(t,u,float(self.size[0]),(smooth((t-5.)/.96)**2 if length==144 else smooth((u-.55)/.45)**2) if n==18 else 0.)
        c.enable(gl.BLEND)
        c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.body.render(gl.TRIANGLES)
        c.disable(gl.BLEND)
        if hasattr(self,'enact'):
            self.enact(n,t,u,anchor,face,side)
        elif n!=18 or u<.96:self.relics.draw(n,t,u,anchor,face,side)
        c.enable(gl.BLEND)
        self.air['track'].value=anchor
        self.air['params'].value=(t,u,float(n),(.82 if n in (4,6,9,13,14,16) else .14))
        self.mist.render(gl.TRIANGLES,vertices=3)
        c.disable(gl.BLEND)
        self.fx.paint(k,t,s,u,.61)
    def frame(self,k,start,length,j,clean=False):
        self.paint_cast(k,start,length,j)
        if not clean:
            t=j/FPS;u=j/(length-1);c=self.ctx
            f=smooth((t+.026)/.18)*smooth((length/FPS-t)/.21)
            self.title['control'].value=(float(k),u,t,f)
            c.enable(gl.BLEND)
            c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
            self.typo.render(gl.TRIANGLES,vertices=3)
            c.disable(gl.BLEND)
        return self.screen.read(components=4,alignment=1)
