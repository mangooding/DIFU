"""DIFU / Ink. Flat jointed paintings and paired, live brush transitions."""
from math import sin, cos, pi
from render import gl, VTX, SRC, FPS, np
from puppet import axis, S, ramp
from ritual import Ritual, Performer

# Duration in frames, starting at the named INCOMING layer. Offsets leave
# the strike (frame 72) and both blows of the pestle on their original beats.
LAPS=(0,12,10,16,14,10,10,12,13,10,14,10,16,15,12,10,12,16)
# Extra width for the first view, horizontal travel and vertical reframing.
BLOCK=(
    (50,-.026,10),(64,.031,12),(52,-.040,12),(94,.051,13),
    (68,-.064,9),(71,-.052,11),(46,.025,5),(60,.039,13),
    (88,-.041,12),(47,.018,5),(76,.062,7),(39,-.054,3),
    (66,.052,4),(55,-.049,12),(82,.046,10),(59,-.030,10),
    (89,.043,19),(52,-.021,12),
)

class Drawing(Performer):
    """Solve on the scanned paper in 320 x 480 coordinates. Pins 0/1
    are the tool and face. They take precisely the same path as the paint."""
    def project(self,u,t,dx,dy,rot,twist,nod,turn,tip,act,rise,breath,slam,hinge):
        x,y=self.X,self.Y
        n=self.n
        nx,ny=self.neck
        wx,wy=self.wr
        # A turn is a small lateral shift of the features above the neck.
        # No surface depth, perspective division or orbit is used.
        hx,hy=axis(x-nx,y-ny,tip+.09*turn)
        bx=x+(hx+nx-x+turn*22)*self.head
        by=y+(hy+ny-y-34*nod)*self.head
        ax,ay=axis(x-wx,y-wy,rot+.12*twist)
        bx+=dx*self.arm+(ax+wx-x)*self.tool
        by+=dy*self.arm+(ay+wy-y)*self.tool
        if n==1:
            silk=(1.-S(119,206,x))*(1.-S(155,193,y))
            by+=(13*np.sin(t*5+x*.034)-12*act)*silk
            bx+=6*np.sin(y*.035-t*6)*silk
        elif n==2:
            a=-.193*hinge*np.tanh((x-279)*.32)*(1.-S(147,165,y))*S(217,248,x)
            cx=x-279; cy=y-160
            bx+=cx*(np.cos(a)-1)-cy*np.sin(a)
            by+=cx*np.sin(a)+cy*(np.cos(a)-1)
        elif n in (4,7):
            plume=S(80,155,self.side*(nx-x))*S(34,118,y)
            by+=plume*(11*np.sin(y*.04+x*.047+5*t)+7*breath)*(1.-self.tool)
        elif n==10:
            bx+=S(212,321,y)*np.tanh((x-165)*.11)*12*(act-.2)
            by-=S(210,312,y)*29*rise
        elif n==14:
            by+=4*cos(t*7)
        # Sleeve hems lag the body. Keep the robe anchored at the bottom.
        w=self.wind*(1.-S(413,480,y))
        bx+=w*(6*np.sin(self.phase-3*t)+7*np.sin(.017*y-2*t))*self.side
        by+=w*4*np.cos(self.phase-3*t)-(3*breath+1.8*sin(t*5))*S(480,139,y)
        bx,by,_=self.articulate(t,bx,by,0.)
        sway=.031*sin(n+u*3)-.064*self.side*(u-.5)
        if n==12:
            sway+=.088*(.5-slam)
            # The left hand can raise the entire pestle, but the lowest
            # folds of the robe stay connected to the edge of the sheet.
            by+=S(394.,480.,y)*(y-by)
        bx,by=axis(bx-160,by-367,sway)
        a,b,h0,h1,top0,top1=self.frustum
        wide,travel,up=BLOCK[n-1]
        # Open on the action, move across the painting; on three held notes
        # the cut travels out from the face to its surroundings instead.
        q=.25*u+.75*ramp(.015,.90,u)
        if n in (4,11,15):
            h0,h1=h0-11,h1+49
        else:
            h0=min(h0+wide,449)
        h=h0*(h1/h0)**q
        top=min(459-h,top0-up+(top1-top0+up)*q)
        centre=a+(b-a)*q-travel*(1-q)+.013*sin(pi*u)*self.side
        px=centre+bx*.5625/h
        py=(by+367-top)/h
        self.buffer[:,2]=px[2:]
        self.buffer[:,3]=py[2:]
        # z stays identically zero throughout.
        return self.buffer,(float(px[0]),float(py[0])),(float(px[1]),float(py[1]))

def cue(k,j):
    # Extend the previous layer into the incoming one, retiming just its
    # settling motion. Last outgoing sample is exactly 143, never a hold.
    if j<=96 or k==28:return j
    return 96+(j-96)*47/(47+LAPS[k-10])

class Studio(Ritual):
    rig_type=Drawing
    def __init__(self,width):
        super().__init__(width)
        self.setup_ink()

    def setup_ink(self):
        c=self.ctx
        self.wet=c.texture(self.size,4)
        self.wet.repeat_x=self.wet.repeat_y=False
        self.paper=c.framebuffer([self.wet])
        self.wash=c.program(vertex_shader=VTX,fragment_shader=(SRC/'ink7.frag').read_text('utf8'))
        self.printing=c.vertex_array(self.wash,[])
        for unit,name in [(2,'noiseMap'),(5,'present'),(6,'past')]:
            self.wash[name].value=unit
        self.tail=[]
        self.current=None

    def open_layer(self,k):
        super().load(k)

    def prime(self,k,j):
        self.prev=(j,self.rig.sample(j/143,j/FPS)[0][:,2:4].copy())

    def previous_image(self,j):
        return self.tail[j][1]

    def load(self,k):
        # Store only the overlap in GPU memory. It is recomputed on an
        # isolated/resumed render, so rendering a single chapter also works.
        c=self.ctx
        count=LAPS[k-11]
        for buf,tx in self.tail:
            buf.release();tx.release()
        self.tail.clear()
        for _ in range(count):
            tx=c.texture(self.size,4)
            self.tail.append((c.framebuffer([tx]),tx))
        if count:
            if self.current!=k-1:self.open_layer(k-1)
            self.prime(k-1,cue(k-1,143))
            for i,(out,_) in enumerate(self.tail):
                out.use()
                self.paint_cast(k-1,864+(k-12)*144,144,cue(k-1,144+i))
        self.open_layer(k)
        self.current=k

    def direct(self,n,t,u,anchor,face,x,y,z,r):
        self.cam['grip'].value=anchor
        self.cam['gaze'].value=face
        # A restrained rostrum track on one piece of paper. Keep horizons
        # level. Never expose borders by centring an oversized crop off-sheet.
        self.pin=anchor
        z=1.032+.44*max(0.,z-1.)+.026*sin(pi*u)
        room=.492*(1.-1./z)
        x=.5+max(-room,min(room,.63*(x-.5)+.018*(2*u-1)*self.rig.side))
        y=.5+max(-room,min(room,.64*(y-.5)))
        return x,y,z,0.

    def frame(self,k,start,length,j,clean=False):
        self.paper.use()
        self.paint_cast(k,start,length,cue(k,j))
        self.screen.use()
        self.wet.use(5)
        cross=j<len(self.tail)
        (self.previous_image(j) if cross else self.wet).use(6)
        self.wash['stage'].value=(k-10,j/FPS,(j+1)/(len(self.tail)+1) if cross else 1.,self.rig.side)
        self.wash['pin'].value=self.pin
        self.printing.render(gl.TRIANGLES,vertices=3)
        if not clean:
            # Lay text on dry paper only. Keep the hand-off free of letters.
            f=ramp(len(self.tail)-2,len(self.tail)+7,j)*ramp(143,134,j)
            self.title['control'].value=(float(k),j/(length-1),j/FPS,f)
            self.ctx.enable(gl.BLEND)
            self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
            self.typo.render(gl.TRIANGLES,vertices=3)
            self.ctx.disable(gl.BLEND)
        return self.screen.read(components=4,alignment=1)
