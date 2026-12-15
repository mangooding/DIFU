"""Downsample the release negative once. Copy the AAC stream without loss."""
from pathlib import Path
import subprocess as sp
import argparse, sys, json
ROOT=Path(__file__).resolve().parents[1]
CREDIT=('渡声 · The Crossing | Wordless female chant · 80 BPM. '
        'Adapted vocal samples from VocalSet, Wilkins, Seetharaman, Wahl & Pardo (2018), '
        'https://zenodo.org/records/1442513 | CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ '
        'Pitch, duration, arrangement and mix modified.')
M=ROOT/'output'/'DIFU_4K.mp4'
H=M.with_name('DIFU_HD.mp4')
def read(file):
    data=sp.check_output(['ffprobe','-loglevel','error','-of','json','-show_streams','-show_format',str(file)])
    obj=json.loads(data)
    info={j['codec_type']:j for j in obj['streams']}
    v=info['video']
    a=info['audio']
    assert (v['width'],v['height'])==((3840,2160) if file.name.startswith('DIFU_4K.') else (1920,1080))
    assert v['pix_fmt']=='yuv420p' and v['codec_name']=='h264'
    assert int(v['nb_frames'])==2016 and v['avg_frame_rate']=='24/1'
    assert all(v[p]=='bt709' for p in ('color_transfer','color_space','color_primaries'))
    assert a['codec_name']=='aac' and a['channels']==2 and int(a['sample_rate'])==48000
    assert all(abs(float(z['duration'])-84)<.023 for z in (v,a,obj['format']))
    print(file.name,v['width'],v['height'],v['nb_frames'],v['avg_frame_rate'],a['duration'],obj['format']['size'],flush=True)
def convert(replace=False,dry=False):
    temp=H.with_suffix('.encoding.mp4')
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(M),'-map','0:v:0','-map','0:a:0',
         '-vf','scale=1920:1080:flags=lanczos+accurate_rnd:in_color_matrix=bt709:out_color_matrix=bt709,format=yuv420p',
         '-c:v','libx264','-threads','6','-preset','veryfast','-crf','16.5',
         '-x264-params','keyint=48:min-keyint=1:scenecut=32:aq-mode=3:aq-strength=0.84',
         '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-color_range','tv',
         '-c:a','copy','-movflags','+faststart',str(temp)]
    if dry:
        print(sp.list2cmdline(cmd))
        return
    read(M)
    if H.exists() and not replace:raise FileExistsError('use --replace for '+str(H))
    sp.run(cmd,check=True)
    read(temp)
    temp.replace(H)
def rescore(dry=False):
    """Replace the mix on an existing pair without another image encode."""
    queue=[]
    for file in (M,H):
        temp=file.with_suffix('.sound.mp4')
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(file),'-i',str(ROOT/'audio/score.wav'),
             '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','320k',
             '-metadata','comment='+CREDIT,'-movflags','+faststart',str(temp)]
        if dry:print(sp.list2cmdline(cmd))
        else:
            sp.run(cmd,check=True)
            read(temp)
            queue.append((temp,file))
    for temp,file in queue:temp.replace(file)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--replace',action='store_true')
    args.add_argument('--dry-run',action='store_true')
    args.add_argument('--check',action='store_true')
    args.add_argument('--rescore',action='store_true')
    opt=args.parse_args()
    if opt.check:
        read(M)
        read(H)
    elif opt.rescore:rescore(opt.dry_run)
    else:convert(opt.replace,opt.dry_run)
