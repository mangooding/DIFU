"""Memory-constrained 4K render for Embodied.

Run in the project root. The raster process exits before the H.264 encoder
starts. One 6-second take needs 1.8 GB temporary disk and up to 531 MB of
lossless RGBA overlap. The raw video pipe uses the same conversion as Writer.
"""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parents[1]
CACHE=Path(os.environ.get('DIFU_CACHE',ROOT/'work'/'embodied')).resolve()
WIDTH,HEIGHT=3840,2160
FRAMES=144

def plate(n,out):
    from embodied8 import Studio
    from ink7 import cue,LAPS
    from render import av,Image

    class Spool(Studio):
        def load(self,k):
            self.tail=range(LAPS[k-11])
            if self.tail:
                # Keep only one full-resolution overlap texture resident.
                self.file=tempfile.TemporaryFile(dir=CACHE)
                self.past=self.ctx.texture(self.size,4)
                self.open_layer(k-1)
                self.prime(k-1,cue(k-1,143))
                self.paper.use()
                for j in self.tail:
                    self.paint_cast(k-1,864+(k-12)*144,144,cue(k-1,144+j))
                    self.file.write(self.paper.read(components=4,alignment=1))
                self.file.seek(0)
            self.open_layer(k)

        def previous_image(self,j):
            data=self.file.read(WIDTH*HEIGHT*4)
            self.past.write(data)
            if j+1==len(self.tail):self.file.close()
            return self.past

    stage=Spool(WIDTH)
    stage.load(n+10)
    with open(out,'wb') as f:
        for j in range(FRAMES):
            px=stage.frame(n+10,864+(n-1)*FRAMES,FRAMES,j)
            if (n,j)==(14,75):
                cover=Image.frombytes('RGBA',stage.size,px).convert('RGB')
                cover.resize((1920,1080),Image.Resampling.LANCZOS).save(
                    ROOT/'art'/'embodied.jpg',quality=94,subsampling=0)
                del cover
            rgb=av.VideoFrame(WIDTH,HEIGHT,'rgba')
            rgb.planes[0].update(px)
            del px
            yuv=rgb.reformat(format='yuv420p',dst_colorspace='ITU709',threads=2)
            for plane in yuv.planes:
                assert plane.line_size==plane.width
                f.write(memoryview(plane))
            del rgb,yuv
            if j==71:print(f'{n:02} — 72/144',flush=True)

def encode(n,src,dst):
    assert src.stat().st_size==WIDTH*HEIGHT*FRAMES*3//2
    tmp=dst.with_suffix('.encoding.mp4')
    subprocess.run(['ffmpeg','-v','error','-xerror','-nostdin','-y','-filter_threads','1',
        '-thread_queue_size','1','-threads','1','-f','rawvideo','-pix_fmt','yuv420p',
        '-s','3840x2160','-r','24','-i',str(src),'-an','-c:v','libx264','-threads','3',
        '-crf','16','-preset','veryfast','-x264-params','keyint=48:min-keyint=1:scenecut=30:'
        'aq-mode=3:aq-strength=0.82:vbv-maxrate=94000:vbv-bufsize=94000:sync-lookahead=0',
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',str(tmp)],check=True)
    probe=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','stream=width,height,nb_frames','-of','csv=p=0',str(tmp)])
    assert probe.strip()==b'3840,2160,144',probe
    tmp.replace(dst)
    src.unlink()

def render(layers):
    CACHE.mkdir(parents=True,exist_ok=True)
    for n in layers:
        path=CACHE/f'layer{n:02}.mp4'
        if path.exists():
            print('reuse',path.name,flush=True)
            continue
        start=time.monotonic()
        raw=CACHE/f'layer{n:02}.yuv'
        if not raw.exists() or raw.stat().st_size!=WIDTH*HEIGHT*FRAMES*3//2:
            subprocess.run([sys.executable,'-B','-u',__file__,'--plate',str(n)],check=True)
        encode(n,raw,path)
        print(f'{n:02} done in {time.monotonic()-start:.1f}s',flush=True)

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--plate',type=int,choices=range(1,19))
    cli.add_argument('--layers',type=int,nargs='+',choices=range(1,19))
    arg=cli.parse_args()
    if arg.plate:plate(arg.plate,CACHE/f'layer{arg.plate:02}.yuv')
    else:render(arg.layers or range(1,19))
