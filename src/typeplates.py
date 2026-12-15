"""Typeset transparent 4K masks. Pre-rendered typography ships with project."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'.lib'))
from PIL import Image,ImageFont,ImageDraw,ImageFilter
import os
from edit import names,levels
root=Path(__file__).resolve().parents[1]
dest=root/'type'
dest.mkdir(exist_ok=True)
fonts=Path(os.getenv('WINDIR','C:/Windows'))/'Fonts'
def font(f,n):return ImageFont.truetype(str(fonts/f),n)
def setline(pen,xy,txt,face,col,spacing,vertical=False,stroke=0):
    lengths=[face.getlength(a) if not vertical else face.size for a in txt]
    shift=-(sum(lengths)+(len(txt)-1)*spacing)*.5
    for letter,dx in zip(txt,lengths):
        k=shift+.5*dx
        px=xy[0]+(0 if vertical else k)
        py=xy[1]+(k if vertical else 0)
        l,t,r,b=face.getbbox(letter)
        pen.text((round(px-.5*(l+r)),round(py-.5*(t+b))),letter,font=face,fill=col,stroke_width=stroke)
        shift+=dx+spacing
def generate(k):
    im=Image.new('RGBA',(3840,2160))
    pen=ImageDraw.Draw(im)
    ivory=(255,240,201,255)
    white=(255,248,226,255)
    red=(172,44,22,255)
    if k in (2,4,5,7,30,31,32):
        x=279
        label={2:'鬼门关',4:'酆都',5:'生死簿',7:'十王殿',30:'望乡台',31:'孟婆',32:'六道轮回'}[k]
        y=985
        setline(pen,(x,y),label,font('STZHONGS.TTF',99),ivory,36,True)
        v=int(y+len(label)*68+31)
        pen.rectangle((x-16,v,x+16,v+36),outline='#d3512d',width=4)
        pen.rectangle((x-7,v+9,x+7,v+26),outline='#d3512d',width=3)
    elif 11<=k<=28:
        x=280
        setline(pen,(x,1060),levels[k-11],font('STZHONGS.TTF',101),white,36,True)
        setline(pen,(x,837),f'{k-10:02}',font('times.ttf',66),ivory,5)
        pen.line((x-40,903,x+40,903),fill='#ee6747',width=6)
    elif k in (10,33):
        txt={10:'第一层的一日，是人间三千七百五十年。',33:'人间，才落下一滴雨。'}[k]
        face=font('STZHONGS.TTF',76)
        x=1920
        pen.text((x,1833),txt,anchor="mm",font=face,fill=white,stroke_width=1)
    elif k==34:
        cn=font('STZHONGS.TTF',344)
        en=font('times.ttf',64)
        xx=[934,1360,2033,2459,2885]
        for x,txt in zip(xx,'地府十八层'):
            setline(pen,(x,968),txt,cn,ivory,0,stroke=1)
        pen.ellipse((1674,953,1714,993),fill='#c94723')
        setline(pen,(1920,1360),'DIFU   /   THE EIGHTEEN DEPTHS',en,ivory,21)
    shadow=Image.new('RGBA',im.size,(2,4,5,0))
    shadow.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(10)).point(lambda x:min(255,x*2)))
    Image.alpha_composite(shadow,im).save(dest/f'{k:02}.png',compress_level=3)
if __name__=='__main__':
    for k in [2,4,5,7,10,*range(11,29),30,31,32,33,34]:generate(k)
