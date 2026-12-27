"""DIFU. Native resolution off-screen OpenGL 3.3 → BT.709 → libav.
All geometry, optics and lighting are functions of the integer film frame.
"""
from pathlib import Path
import sys, argparse, time, math, json, os
from fractions import Fraction
SRC=Path(__file__).resolve().parent
ROOT=SRC.parent
sys.path.insert(0,str(ROOT/'.lib'))
import numpy as np
import moderngl as gl
from PIL import Image
import av
from scipy.ndimage import gaussian_filter
from edit import timeline, FPS, pose, total
from particles import Swarm
from finish import CREDIT
WORK=ROOT/'work'
OUT=ROOT/'output'
for d in (WORK,OUT): d.mkdir(exist_ok=True)
VTX="""#version 330
out vec2 uv;
void main(){
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2.-1.,0.,1.);
}"""
def clip(x):return max(0.,min(1.,x))
def smooth(x):
    x=clip(x)
    return x*x*(3.-2.*x)
class Stage:
    camera_file='camera.frag'
    def __init__(self,width):
        self.size=size=(width,width*9//16)
        self.ctx=c=gl.create_standalone_context(require=330)
        print('OpenGL',c.info['GL_RENDERER'],size,flush=True)
        self.screen=c.simple_framebuffer(size,components=4)
        self.screen.use()
        self.cam=c.program(vertex_shader=VTX,fragment_shader=(SRC/self.camera_file).read_text('utf8'))
        self.image=c.vertex_array(self.cam,[])
        self.title=c.program(vertex_shader=VTX,fragment_shader=(SRC/'letters.frag').read_text('utf8'))
        self.typo=c.vertex_array(self.title,[])
        self.fx=Swarm(c)
        r=np.random.default_rng(3750)
        a=r.standard_normal((1024,1024),dtype='f4')
        clouds=np.zeros_like(a)
        for step,w in ((36,.55),(15,.29),(6,.18),(2.5,.1),(.8,.05)):
            b=gaussian_filter(a,step,mode='wrap')
            clouds+=w*b/b.std()
        nz=np.stack((clouds*65+128,gaussian_filter(a,(.58,3.8),mode='wrap')*415+128,a*48+128),axis=-1)
        self.nz=c.texture((1024,1024),3,np.clip(nz,0,255).astype('u1').tobytes())
        self.nz.use(2)
        self.cam['sheet'].value=0
        self.cam['after'].value=1
        self.cam['noiseMap'].value=2
        self.title['mask'].value=3
        self.title['noiseMap'].value=2
        self.cache={}
        self.mask=None
    def texture(self,path,mask=False):
        with Image.open(path) as im:
            pic=im.convert('RGBA' if mask else 'RGB')
        tx=self.ctx.texture(pic.size,len(pic.getbands()),pic.tobytes())
        tx.repeat_x=tx.repeat_y=False
        tx.filter=(gl.LINEAR,gl.LINEAR)
        return tx
    def load(self,k):
        nxt=min(k+1,len(timeline))
        for j in list(self.cache):
            if j not in (k,nxt): self.cache.pop(j).release()
        for i,j in enumerate((k,nxt)):
            if j not in self.cache:
                self.cache[j]=self.texture(ROOT/'art'/f'{j:02}.png')
            self.cache[j].use(i)
        if self.mask:self.mask.release()
        self.mask=None
        mask=ROOT/'type'/f'{k:02}.png'
        if mask.exists():
            self.mask=self.texture(mask,True)
            self.mask.use(3)
        self.cam['k'].value=k
        self.cam['future'].value=pose(nxt,0)
    def frame(self,k,start,length,j,clean=False):
        u=j/(length-1)
        t=j/FPS
        s=(start+j)/FPS
        alpha=smooth(s/.78)*smooth((total/FPS-s)/.76)
        self.cam['cam'].value=pose(k,u)
        self.cam['clock'].value=(u,t,s,alpha)
        self.image.render(gl.TRIANGLES,vertices=3)
        self.fx.paint(k,t,s,u,alpha)
        if self.mask and not clean:
            fade=.05 if 11<=k<=28 else .6 if k==34 else .36
            opacity=smooth((t+.035)/fade)*smooth((length/FPS-t)/fade)*alpha
            if k==33:opacity*=smooth((t-1.21)/.56)
            if k in (2,5,10,31,32,33):opacity*=smooth((.863-u)*10)
            self.title['control'].value=(float(k),u,t,opacity)
            self.ctx.enable(gl.BLEND)
            self.ctx.blend_func=(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA)
            self.typo.render(gl.TRIANGLES,vertices=3)
            self.ctx.disable(gl.BLEND)
        return self.screen.read(components=4,alignment=1)
class Master:
    def __init__(self,file,size,crf):
        self.size=size
        self.f=av.open(str(file),'w',options={'movflags':'+faststart'})
        self.f.metadata.update({'title':'地府·十八层  /  DIFU · THE EIGHTEEN DEPTHS','comment':CREDIT})
        v=self.v=self.f.add_stream('libx264',rate=FPS)
        v.width,v.height=size
        v.pix_fmt='yuv420p'
        v.codec_context.thread_count=6
        v.codec_context.colorspace=v.codec_context.color_primaries=v.codec_context.color_trc=1
        v.codec_context.color_range=1
        v.options={'crf':str(crf),'preset':'veryfast','x264-params':'keyint=48:min-keyint=1:scenecut=30:aq-mode=3:aq-strength=0.82'}
        self.a=self.f.add_stream('aac',rate=48000)
        self.a.layout='stereo'
        self.a.bit_rate=320000
        self.src=av.open(str(ROOT/'audio/score.wav'))
        self.track=self.src.decode(audio=0)
        self.samples=0
    def push(self,rgba,n):
        f=av.VideoFrame(*self.size,'rgba')
        f.planes[0].update(rgba)
        y=f.reformat(format='yuv420p',dst_colorspace='ITU709',threads=3)
        y.pts=n
        y.time_base=Fraction(1,FPS)
        self.f.mux(self.v.encode(y))
        while self.samples<(n+1)*48000//FPS:
            block=next(self.track)
            self.samples+=block.samples
            self.f.mux(self.a.encode(block))
    def finish(self):
        assert self.samples==total*48000//FPS
        self.f.mux(self.v.encode())
        self.f.mux(self.a.encode())
        self.f.close()
        self.src.close()
def run(opt):
    start=time.perf_counter()
    mode=opt.mode
    width=opt.width or (3840 if mode in ('master','stills') else 960)
    movie=mode in ('master','draft')
    destination=(OUT/'DIFU_4K.mp4' if mode=='master' else WORK/'draft.mp4')
    task=destination.with_suffix('.rendering.mp4')
    if movie and destination.exists() and not opt.replace: raise FileExistsError('use --replace for '+str(destination))
    if mode=='master': assert width==3840
    stage=Stage(width)
    if movie:enc=Master(task,stage.size,16 if mode=='master' else 18)
    folder=ROOT/'UHD' if mode in ('stills','master') else WORK/mode
    folder.mkdir(exist_ok=True)
    nframes=0
    for k,first,count,name in timeline:
        if not movie and opt.only and k not in opt.only:continue
        stage.load(k)
        if movie:frames=range(count)
        elif mode=='samples':frames=[1,count//3,round(count*.68),count-3]
        else:frames=[count//2]
        for j in frames:
            if mode=='master' and j==count//2:
                clean=stage.frame(k,first,count,j,True)
                Image.frombytes('RGBA',stage.size,clean).convert('RGB').save(folder/f'{k:02}.png',compress_level=2)
            data=stage.frame(k,first,count,j,mode=='stills')
            if movie:enc.push(data,first+j)
            else:
                suffix='_'+str(j).zfill(3) if mode=='samples' else ''
                Image.frombytes('RGBA',stage.size,data).convert('RGB').save(folder/f'{k:02}{suffix}.png',compress_level=2)
            nframes+=1
        elapsed=time.perf_counter()-start
        print(f'{k:02d} {name} | {first:04d} + {count} | {elapsed:.1f}s | {nframes/elapsed:.2f} fps',flush=True)
    if movie:
        enc.finish()
        task.replace(destination)
        print(destination,flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['proof','samples','stills','draft','master'])
    parser.add_argument('--width',type=int)
    parser.add_argument('--only',type=int,nargs='+')
    parser.add_argument('--replace',action='store_true')
    run(parser.parse_args())
