"""DIFU · Incarnate. A 108 s negative assembled from three native-resolution reels."""
from render import Stage,FPS,WORK,OUT,av,Image,Fraction,timeline,CREDIT
import subprocess,argparse,time
CACHE=WORK/'incarnate'
CACHE.mkdir(parents=True,exist_ok=True)
MOVIE=OUT/'DIFU_Incarnate_4K.mp4'
SCORE=CACHE/'passage.wav'
LENGTHS=[72]*8+[54]*4+[36]*6
layers=[]
a=864
for n,count in enumerate(LENGTHS):
    k=n+11
    layers.append((k,a,count,timeline[k-1][3]))
    a+=count
assert a==1872
REELS={'opening':timeline[:10],'court':layers,'return':timeline[28:]}
class Writer:
    def __init__(self,path,width,ceiling=None):
        self.size=width,width*9//16
        self.path=path
        self.temp=path.with_suffix('.rendering.mp4')
        self.stream=av.open(str(self.temp),'w')
        v=self.stream.add_stream('libx264',rate=FPS)
        v.codec_context.width,v.codec_context.height=self.size
        v.codec_context.pix_fmt='yuv420p'
        v.codec_context.thread_count=3 if ceiling else 6
        v.codec_context.colorspace=v.codec_context.color_primaries=v.codec_context.color_trc=1
        v.codec_context.color_range=1
        v.codec_context.options={'crf':'16' if width==3840 else '17','preset':'veryfast',
            'x264-params':'keyint=48:min-keyint=1:scenecut=30:aq-mode=3:aq-strength=0.82'}
        if ceiling:
            opts=v.codec_context.options
            opts['x264-params']+=f':vbv-maxrate={ceiling}:vbv-bufsize={ceiling}:sync-lookahead=0'
            v.codec_context.options=opts
        self.video=v
        self.length=0
    def push(self,data):
        f=av.VideoFrame(*self.size,'rgba')
        f.planes[0].update(data)
        y=f.reformat(format='yuv420p',dst_colorspace='ITU709',threads=3)
        y.pts=self.length
        y.time_base=Fraction(1,FPS)
        self.stream.mux(self.video.encode(y))
        self.length+=1
    def close(self):
        self.stream.mux(self.video.encode())
        self.stream.close()
        with av.open(str(self.temp)) as src:assert src.streams.video[0].frames==self.length
        self.temp.replace(self.path)
def record(reel,width,ids,checks):
    t0=time.perf_counter()
    ispass=reel=='court'
    if ispass:
        from players import Cast
        stage=Cast(width)
    else:
        stage=Stage(width)
    folder=CACHE/('frames'+str(width))
    folder.mkdir(exist_ok=True)
    if not checks:
        assert not ids or width!=3840
        enc=Writer(CACHE/f'{reel}-{width}.mp4',width)
    for k,first,count,name in REELS[reel]:
        if ids and k-10 not in ids:continue
        stage.load(k)
        frames=range(count) if not checks else sorted(set(min(count-1,round((count-1)*p)) for p in checks))
        for j in frames:
            pixels=stage.frame(k,first,count,j)
            if not checks: enc.push(pixels)
            else:
                Image.frombytes('RGBA',stage.size,pixels).convert('RGB').save(folder/f'{k-10:02}_{j:02}.jpg',quality=94)
        elapsed=time.perf_counter()-t0
        print('%s %02d %s [%d] %.1fs'%(reel,k,name,len(frames),elapsed),flush=True)
    if not checks:enc.close()
def chapter_file():
    from players import NAMES
    lines=[';FFMETADATA1']
    cursor=0
    for shots in REELS.values():
        for k,_,count,name in shots:
            if 11<=k<=28:
                name=f'{k-10:02} · {name}　{NAMES[k-11]}'
            lines.extend(['[CHAPTER]', 'TIMEBASE=1/24',f'START={cursor}',
                          f'END={cursor+count}',f'title={name}'])
            cursor+=count
    assert cursor==2592
    path=CACHE/'incarnate.ffmeta'
    path.write_text('\n'.join(lines)+'\n',encoding='utf8')
    return path
def join(replace=False,check=False):
    files=[]
    for reel,seq in REELS.items():
        target=CACHE/f'{reel}-3840.mp4'
        with av.open(str(target)) as movie:
            v=movie.streams.video[0]
            assert v.frames==sum(t[2] for t in seq) and v.average_rate==24
            assert (v.codec_context.width,v.codec_context.height)==(3840,2160)
        files.append("file '"+target.name+"'")
    edit=CACHE/'picture.ffconcat'
    edit.write_text('ffconcat version 1.0\n'+'\n'.join(files)+'\n',encoding='ascii')
    with av.open(str(SCORE)) as f:
        audio=f.streams.audio[0]
        assert audio.duration*audio.time_base==108 and audio.codec_context.sample_rate==48000 and audio.codec_context.channels==2
    dest=MOVIE.with_suffix('.mux.mp4')
    cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-f','concat','-safe','1','-i',str(edit),'-i',str(SCORE),
        '-f','ffmetadata','-i',str(chapter_file()),'-map_chapters','2',
        '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-ar','48000',
        '-metadata','title=地府·十八层  /  DIFU · INCARNATE','-metadata','comment='+CREDIT,'-movflags','+faststart',str(dest)]
    if check:
        print(subprocess.list2cmdline(cmd));return
    if MOVIE.exists() and not replace:raise FileExistsError(str(MOVIE))
    subprocess.run(cmd,check=True)
    with av.open(str(dest)) as film:
        v=film.streams.video[0]
        assert (v.frames,v.codec_context.width,v.codec_context.height)==(2592,3840,2160)
        assert abs(film.duration/1e6-108)<.03
    dest.replace(MOVIE)
    print(MOVIE)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('reels',nargs='+',choices=[*REELS,'mux'])
    p.add_argument('--width',type=int,default=3840)
    p.add_argument('--layers',nargs='+',type=int)
    p.add_argument('--checks',nargs='+',type=float)
    p.add_argument('--replace',action='store_true')
    p.add_argument('--dry-run',action='store_true')
    opt=p.parse_args()
    for r in opt.reels:
        if r=='mux':join(opt.replace,opt.dry_run)
        elif opt.dry_run: print(r,opt.width,sum(row[2] for row in REELS[r]),'frames')
        else: record(r,opt.width,opt.layers,opt.checks)
