"""Review takes and framing. Coordinates in all modules start at top left."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'.lib'))
from PIL import Image, ImageDraw
root=Path(__file__).resolve().parents[1]
def sheet(images, name, w, n=4):
    h=round(w*9/16)
    out=Image.new("RGB",(n*w,(h+16)*((len(images)+n-1)//n)),(15,15,15))
    pen=ImageDraw.Draw(out)
    for j,f in enumerate(images):
        with Image.open(f) as im:
            x,y=j%n*w,j//n*(h+16)
            out.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
            pen.text((x+6,y+h), f"{f.stem}    {im.width} x {im.height}",fill="#ebdac3")
    out.save(name,quality=90)
if __name__=='__main__':
    files=sorted((root/sys.argv[1]).glob("*.png"))
    sheet(files,root/'work'/(sys.argv[2]+'.jpg'),int(sys.argv[3]),int(sys.argv[4]))
