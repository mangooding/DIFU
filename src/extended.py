"""DIFU: Extended. Independent take negatives, a frame-accurate edit and two deliverables."""
import argparse, time, subprocess, json, hashlib, os, shutil, gc
from pathlib import Path
from render import av, Image, OUT, WORK, CREDIT, ROOT, timeline, np
from incarnate import Writer, CACHE as V2, record
from ritual import Ritual
from players import NAMES

WORKDIR=WORK/'extended'
WORKDIR.mkdir(exist_ok=True)
UHD=OUT/'DIFU_Extended_4K.mp4'
HD=OUT/'DIFU_Extended_HD.mp4'
SCORE=WORKDIR/'score.wav'
BRONZE=False
WORLD=False
NOCTURNE=False
INK=False
EMBODIED=False
def use_bronze():
    # Both 174-second editions share the negative cut and exact vocal master.
    global BRONZE,WORKDIR,UHD,HD
    BRONZE=True
    WORKDIR=Path(os.environ.get('DIFU_CACHE',WORK/'bronze')).resolve()
    WORKDIR.mkdir(parents=True,exist_ok=True)
    if not SCORE.exists():raise FileNotFoundError('Run python src/extended_score.py first')
    UHD=OUT/'DIFU_Bronze_4K.mp4'
    HD=OUT/'DIFU_Bronze_HD.mp4'
def use_world():
    global BRONZE,WORLD,WORKDIR,UHD,HD
    WORLD=BRONZE=True
    WORKDIR=Path(os.environ.get('DIFU_CACHE',WORK/'world')).resolve()
    WORKDIR.mkdir(parents=True,exist_ok=True)
    if not SCORE.exists():raise FileNotFoundError('Run python src/extended_score.py first')
    place=WORKDIR if 'DIFU_CACHE' in os.environ else OUT.resolve()
    UHD=place/'DIFU_World_4K.mp4'
    HD=place/'DIFU_World_HD.mp4'
def use_nocturne():
    global NOCTURNE,BRONZE,WORKDIR,UHD,HD
    NOCTURNE=BRONZE=True
    WORKDIR=Path(os.environ.get('DIFU_CACHE',WORK/'nocturne')).resolve()
    WORKDIR.mkdir(parents=True,exist_ok=True)
    if not SCORE.exists():raise FileNotFoundError('Run python src/extended_score.py first')
    place=WORKDIR if 'DIFU_CACHE' in os.environ else OUT.resolve()
    UHD=place/'DIFU_Nocturne_4K.mp4'
    HD=place/'DIFU_Nocturne_HD.mp4'
def use_ink(embodied=False):
    global INK,EMBODIED,WORKDIR,UHD,HD
    EMBODIED=embodied
    INK=True
    name='Embodied' if embodied else 'Ink'
    WORKDIR=Path(os.environ.get('DIFU_CACHE',WORK/name.lower())).resolve()
    WORKDIR.mkdir(parents=True,exist_ok=True)
    if not SCORE.exists():raise FileNotFoundError('Run python src/extended_score.py first')
    place=WORKDIR if 'DIFU_CACHE' in os.environ else OUT.resolve()
    UHD=place/f'DIFU_{name}_4K.mp4'
    HD=place/f'DIFU_{name}_HD.mp4'
ALL=range(1,19)
SECS=174
COUNT=SECS*24
FRAMES=144

def shot(n):
    return WORKDIR/f'layer{n:02}.mp4'

def run(ids,check,replace):
    start=time.monotonic()
    if INK:
        if EMBODIED:from embodied8 import Studio
        else:from ink7 import Studio
        stage=Studio(640 if check else 3840)
    elif BRONZE:
        if NOCTURNE:from cinema6 import Studio
        elif WORLD:from cinema5 import Studio
        else:from cinema4 import Studio
        stage=Studio(640 if check else 3840)
    else:stage=Ritual(640 if check else 3840)
    positions=[23,44,75,98,133] if EMBODIED else [6,24,72,103,139] if INK else [4,34,72,108,140] if NOCTURNE else [13,36,70,106,126] if WORLD else [11,43,72,90,131]
    if EMBODIED:poster=(14,75,'embodied')
    elif INK:poster=(4,74,'ink')
    elif NOCTURNE:poster=(13,74,'nocturne')
    elif WORLD:poster=(14,70,'world')
    elif BRONZE:poster=(14,75,'bronze')
    else:poster=(4,72,'extended')
    if check:
        grid=Image.new('RGB',(5*352,6*198))
    for n in ids:
        dest=shot(n)
        if not check and dest.exists() and not replace:
            print('reuse',dest.name,flush=True)
            continue
        stage.load(n+10)
        if not check: enc=Writer(dest,3840,94000 if INK or BRONZE else None)
        for j in positions if check else range(FRAMES):
            pixels=stage.frame(n+10,864+(n-1)*FRAMES,FRAMES,j)
            if check:
                frame=Image.frombytes('RGBA',stage.size,pixels).convert('RGB')
                grid.paste(frame.resize((352,198)),(352*positions.index(j),198*((n-1)%6)))
                grid.save(WORKDIR/f'test{(n-1)//6}.jpg',quality=93)
            else:
                enc.push(pixels)
                if (n,j)==poster[:2]:
                    cover=Image.frombytes('RGBA',stage.size,pixels).convert('RGB')
                    cover.resize((1920,1080),Image.Resampling.LANCZOS).save(
                        ROOT/'art'/(poster[2]+'.jpg'),quality=94,subsampling=0)
        if not check:
            enc.close()
            del enc, pixels
            gc.collect()
        print(f'{n:02} {NAMES[n-1]} {time.monotonic()-start:.1f}s',flush=True)
    if not check and ids==list(ALL): join(replace)

def mark():
    data=[';FFMETADATA1']
    cursor=0
    for k,_,count,title in timeline:
        if 11<=k<=28:
            count=FRAMES
            title=f'{k-10:02} · {title}　{NAMES[k-11]}'
        data+=['[CHAPTER]','TIMEBASE=1/24',f'START={cursor}',f'END={cursor+count}',f'title={title}']
        cursor+=count
    assert cursor==COUNT
    path=WORKDIR/'extended.ffmeta'
    path.write_text('\n'.join(data)+'\n',encoding='utf8')
    return path

def ffmpeg(*args):
    subprocess.run(['ffmpeg','-hide_banner','-nostdin','-loglevel','error','-y',*map(str,args)],check=True)

def inspect(path,width,decode=False):
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_chapters','-show_streams','-show_format','-of','json',str(path)]))
    v,a=info['streams'][:2]
    assert (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==('h264',width,width*9//16,'24/1',COUNT)
    assert v['color_space']==v['color_transfer']==v['color_primaries']=='bt709'
    assert (a['codec_name'],a['channels'],a['sample_rate'])==('aac',2,'48000')
    assert all(abs(float(s['duration'])-SECS)<.022 for s in (v,a,info['format']))
    shots=info['chapters']
    assert len(shots)==34
    for i,name in enumerate(NAMES):
        chapter=shots[10+i]
        assert abs(float(chapter['start_time'])-36-i*6)<.001
        assert abs(float(chapter['end_time'])-42-i*6)<.001
        assert name in chapter['tags']['title']
    assert abs(float(shots[-1]['end_time'])-SECS)<.001
    print(path.name,v['nb_frames'],'frames',len(shots),'chapters',path.stat().st_size,'bytes',flush=True)
    if not decode:return
    grid=Image.new('RGB',(3*512,6*288))
    with av.open(str(path)) as src:
        st=src.streams.video[0]
        st.codec_context.thread_type='AUTO'
        st.codec_context.thread_count=4
        prev=None
        for j,frame in enumerate(src.decode(st)):
            assert abs(float(frame.pts*frame.time_base)-j/24)<.00001
            if 864<=j<3456:
                y=np.frombuffer(frame.planes[0],dtype=np.uint8).reshape(-1,frame.planes[0].line_size)[:frame.height:16,:frame.width:16]
                assert not np.array_equal(prev,y),j
                prev=y.copy()
                i,p=divmod(j-864,FRAMES)
                if p==79:
                    rgb=frame.reformat(width=512,height=288,format='rgb24',src_colorspace='ITU709',interpolation='LANCZOS')
                    grid.paste(rgb.to_image(),(512*(i%3),288*(i//3)))
        assert j+1==COUNT
    grid.save(WORKDIR/'master.jpg',quality=93)
    print('Passed decode, timing and motion checks',flush=True)

def join(replace):
    if UHD.exists() and not replace:raise FileExistsError(UHD)
    for name in ('opening','return'):
        if not (V2/(name+'-3840.mp4')).exists():record(name,3840,None,None)
    reels=[V2/'opening-3840.mp4',*map(shot,ALL),V2/'return-3840.mp4']
    data=['ffconcat version 1.0']
    for p,frames in zip(reels,[864]+[FRAMES]*18+[720]):
        with av.open(str(p)) as clip:
            v=clip.streams.video[0]
            assert (v.frames,v.codec_context.width,v.codec_context.height,v.average_rate)==(frames,3840,2160,24)
        if p.parent==WORKDIR:data.append("file '"+p.name+"'")
        elif p.parent.parent==WORKDIR.parent:data.append("file '../"+p.parent.name+"/"+p.name+"'")
        else:
            shutil.copyfile(p,WORKDIR/p.name)
            data.append("file '"+p.name+"'")
    with av.open(str(SCORE)) as clip:
        a=clip.streams.audio[0]
        assert (a.duration*a.time_base,a.codec_context.sample_rate,a.codec_context.channels)==(SECS,48000,2)
    edit=WORKDIR/'cuts.ffconcat'
    edit.write_text('\n'.join(data)+'\n',encoding='ascii')
    temp=UHD.with_suffix('.mux.mp4')
    ffmpeg('-f','concat','-safe',0,'-i',edit,'-i',SCORE,'-f','ffmetadata','-i',mark(),'-map_chapters',2,
        '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-ar',48000,
        '-metadata','title=地府·十八层  /  DIFU · '+('EMBODIED' if EMBODIED else 'INK' if INK else 'NOCTURNE' if NOCTURNE else 'WORLD' if WORLD else 'BRONZE' if BRONZE else 'EXTENDED'),'-metadata','comment='+CREDIT,'-movflags','+faststart',temp)
    inspect(temp,3840)
    temp.replace(UHD)

def web(replace):
    if HD.exists() and not replace:raise FileExistsError(HD)
    temp=HD.with_suffix('.mux.mp4')
    ffmpeg('-threads',4,'-i',UHD,'-map','0:v:0','-map','0:a:0','-map_chapters',0,'-vf',
        'scale=1920:1080:flags=lanczos+accurate_rnd:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p',
        '-c:v','libx264','-threads',6,'-preset','veryfast','-crf',16.5,'-x264-params','keyint=48:min-keyint=1:scenecut=32:aq-mode=3:aq-strength=0.84',
        '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-color_range','tv','-c:a','copy','-movflags','+faststart',temp)
    inspect(temp,1920)
    temp.replace(HD)
    if WORLD:
        base=HD.parent.as_uri()+'/' if HD.parent!=OUT.resolve() else 'output/'
        (OUT/'world.local.js').write_text('window.DIFU_WORLD_BASE='+json.dumps(base)+';\n',encoding='ascii')

def verify():
    lines=[]
    for dest,width in ((UHD,3840),(HD,1920)):
        inspect(dest,width,width==3840)
        with dest.open('rb') as f:
            lines.append(hashlib.file_digest(f,'sha256').hexdigest()+'  '+dest.name)
    release=8 if EMBODIED else 7 if INK else 6 if NOCTURNE else 5 if WORLD else 4 if BRONZE else 3
    (ROOT/'web'/f'v{release}.0.0.sha256').write_text('\n'.join(lines)+'\n',encoding='ascii',newline='\n')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('steps',nargs='+',choices=['proof','render','mux','hd','verify'])
    p.add_argument('--layers',type=int,nargs='+',choices=ALL)
    p.add_argument('--replace',action='store_true')
    p.add_argument('--bronze',action='store_true')
    p.add_argument('--world',action='store_true')
    p.add_argument('--nocturne',action='store_true')
    p.add_argument('--ink',action='store_true')
    p.add_argument('--embodied',action='store_true')
    args=p.parse_args()
    if args.embodied:use_ink(True)
    elif args.ink:use_ink()
    elif args.nocturne:use_nocturne()
    elif args.world:use_world()
    elif args.bronze:use_bronze()
    for step in args.steps:
        if step in ('proof','render'):run(args.layers or list(ALL),step=='proof',args.replace)
        elif step=='mux':join(args.replace)
        elif step=='hd':web(args.replace)
        else:verify()
