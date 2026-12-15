"""Instanced curved leaves, lantern packets, rain, grains and z-axis flow."""
from pathlib import Path
import moderngl as gl
import numpy as np
from edit import pose
P=Path(__file__).resolve().parent
class Swarm:
    def __init__(self,c):
        self.c=c
        self.p=c.program(vertex_shader=(P/'flight.vert').read_text('utf8'),fragment_shader=(P/'flight.frag').read_text('utf8'))
        rng=np.random.default_rng(1806)
        seeds=c.buffer(rng.random((5400,4),dtype='f4').tobytes())
        self.obj=c.vertex_array(self.p,[(seeds,'4f/i','seed')])
    def draw(self,kind,n,mult=1.):
        self.p['kind'].value=kind
        self.p['strength'].value=mult
        self.obj.render(gl.TRIANGLE_STRIP,vertices=26 if kind==3 else 4,instances=n)
    def paint(self,k,t,s,u,alpha):
        if k in (2,5,8,9,10,32,33):
            alpha*=min(1.,(1.-u)*8.)
        if k==28:alpha*=min(1.,(1.-u)*3.)
        self.c.enable(gl.BLEND)
        self.c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.p['clock'].value=(t,s,u,alpha)
        self.p['cam'].value=pose(k,u)
        self.p['shot'].value=k
        if k==5:self.draw(3,265)
        if k in (1,33):self.draw(2,185,.64 if k==1 else .34)
        if k==33:
            self.draw(7,1)
            self.draw(8,96)
        if k==30:self.draw(4,274)
        if k==3 or k==13:self.draw(6,103 if k==3 else 180)
        self.c.blend_func=gl.SRC_ALPHA,gl.ONE
        if k in (9,10) or 11<=k<=28:self.draw(1,1048,.85 if k<28 else .28)
        if k in (4,7,29,31):self.draw(0,890,.55)
        if k in (2,5,8,30):self.draw(0,715,.87)
        if k==34:self.draw(0,368,.5)
        if k==32:self.draw(5,5148)
        if k in (16,22,26):self.draw(9,1360,1.25)
        self.c.disable(gl.BLEND)
