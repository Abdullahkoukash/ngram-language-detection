"""Render docs/example.json with Pillow. Pass the WiLI labels.csv path."""
import csv
import json
import os
import sys
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

docs = Path(__file__).resolve().parents[1]
data = json.loads((docs / "example.json").read_text())
with open(sys.argv[1], encoding="utf-8") as f:
    labels = {row["Label"]:row["English"] for row in csv.DictReader(f, delimiter=";")}
@lru_cache(None)
def font(size, mono=False):
    for fp in ([os.getenv("MONO_FONT"), "DejaVuSansMono.ttf", "/System/Library/Fonts/Menlo.ttc"] if mono else
               [os.getenv("SANS_FONT"), "DejaVuSans.ttf", "/System/Library/Fonts/HelveticaNeue.ttc"]):
        if fp:
            try: return ImageFont.truetype(fp,size)
            except OSError: pass
    raise RuntimeError("Set MONO_FONT and SANS_FONT to local fonts")

def frame(i):
    paper,ink,muted,teal,light = "#f4f1e7","#142e31","#44615d","#096b60","#9fdec6"
    im=Image.new("RGB",(900,437),paper); d=ImageDraw.Draw(im)
    def t(x,y,s,n,color=ink,mono=False):
        d.text((x,y),s,font=font(n,mono),fill=color,anchor="lt")
    t(32,23,"LANGUAGE IDENTIFICATION     /     WiLI-2018",16,teal,True)
    t(30,57,data["sentence"],40)
    j=32+i*31
    d.rounded_rectangle((j,123,j+4*31-2,173),radius=6,fill=light)
    for k,c in enumerate(data["sentence"].lower()):
        t(39+k*31,137,c if c!=" " else "·",25,ink,True)
    t(32,190,f"WINDOW {i+1:02} / {len(data['windows'])}    · = space",15,muted,True)
    d.rounded_rectangle((26,230,873,405),12,fill=ink)
    t(50,252,"CURRENT FRAGMENT",15,light,True)
    t(48,290,data["windows"][i].replace(" ","·"),44,paper,True)
    t(50,358,"Add its log score for each language.",18,paper)
    d.line((448,252,448,382),fill="#52736d",width=1)
    t(475,252,"TOP THREE SO FAR",15,light,True)
    for rank,(code,score) in enumerate(data['rankings'][i],1):
        y=289+(rank-1)*35
        t(477,y,str(rank),18,light,True);t(508,y,labels[code],20,paper)
        d.text((846,y),f"{score:.3f}",font=font(18,True),anchor="rt",fill=light if rank==1 else paper)
    return im

frames=[frame(i) for i in range(len(data["windows"]))]
frames[-1].save(docs/"german-result.png")
frames[0].save(docs/"german-windows.gif",save_all=True,append_images=frames[1:],
               duration=[1250]+[540]*(len(frames)-2)+[3200],loop=0,disposal=1)
