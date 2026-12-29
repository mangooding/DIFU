"""Relic animation in projected height units. Stage passes the rig's animated
grip point in plate UV. The framebuffer has the same y direction as the plate.
The solver is seekable. A sample frame does not depend on a previous call.
"""
from pathlib import Path
import numpy as np
import moderngl as gl

SOURCE = Path(__file__).resolve().parent

# (pass index, number of ribbons or projectiles, points per long edge, additive).
# The first instance uses the same seed in every full- and draft-size render.
PASSES = {
    1: [(0,36,167,False)],
    2: [(0,14,128,False), (1,56,2,True)],
    3: [(0,28,13,False)],
    4: [(0,1,2,True),(1,75,2,True)],
    5: [(0,10,2,False)],
    6: [(0,125,2,False),(1,167,2,True)],
    7: [(0,1,2,True),(1,31,2,True)],
    8: [(0,87,2,False),(1,144,2,True)],
    9: [(0,1,2,True),(1,28,2,True)],
    10:[(0,16,2,False)],
    11:[(0,107,2,False),(1,85,2,False)],
    12:[(0,260,2,False),(1,150,2,True)],
    13:[(0,58,2,False),(1,49,2,True)],
    14:[(0,1,2,True),(1,10,9,False),(2,53,2,True)],
    15:[(0,5,161,False),(1,100,2,True)],
    16:[(0,1,2,True),(1,192,2,True)],
    17:[(0,326,2,False),(1,156,2,True)],
    18:[(0,28,110,False),(1,175,2,False)]
}

def turbulence(rng):
    # Two independent periodic spectra, one for velocity, one for vapor
    # density. Prefiltering into mip levels keeps wisps stable in motion.
    freq = np.fft.fftfreq(256) * 256
    radius = np.hypot(freq[:,None],freq)
    channels = []
    for slope in (1.30,1.43,1.04):
        z = rng.normal(size=(256,256))
        a = np.fft.ifft2(np.fft.fft2(z) * np.maximum(4.0,radius)**(-slope)).real
        channels.append(a/a.std())
    return np.clip(128+np.stack(channels,-1)*44,0,255).astype('u1').tobytes()

class Relics:
    def __init__(self,ctx):
        self.ctx = ctx
        p = self.p = ctx.program(vertex_shader=(SOURCE/'relics.vert').read_text('utf8'),
                                  fragment_shader=(SOURCE/'relics.frag').read_text('utf8'))
        rng = np.random.default_rng(27723)
        self.seeds = ctx.buffer(rng.random((384,4),dtype='f4').tobytes())
        self.vao = ctx.vertex_array(p,[(self.seeds,'4f/i','seed')])
        self.vapor = ctx.texture((256,256),3,turbulence(rng))
        self.vapor.build_mipmaps()
        self.vapor.filter = (gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        p['field'].value = 7
    def draw(self,n,t,u,anchor,face,side,skip_primary=False):
        c,p = self.ctx,self.p
        c.disable(gl.DEPTH_TEST)
        c.enable(gl.BLEND)
        try:
            self.vapor.use(7)
            p['pin'].value = tuple(map(float,anchor))
            p['head'].value = tuple(map(float,face))
            p['moment'].value = (float(t),float(u),1. if side>0 else -1.)
            p['n'].value = int(n)
            for index,amount,steps,light in PASSES[n]:
                if skip_primary and index==0:continue
                p['layer'].value = index
                p['intervals'].value = float(steps-1)
                c.blend_func = (gl.SRC_ALPHA,gl.ONE if light else gl.ONE_MINUS_SRC_ALPHA,
                                gl.ZERO,gl.ONE)
                self.vao.render(gl.TRIANGLE_STRIP,vertices=steps*2,instances=amount)
        finally:
            c.blend_func = gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
            c.disable(gl.BLEND | gl.DEPTH_TEST)
