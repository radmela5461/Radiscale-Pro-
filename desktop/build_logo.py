"""Render the Android vector unchanged to Windows PNG and multi-size ICO."""
import re, xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parent/"assets"
NS="{http://schemas.android.com/apk/res/android}"
def paths(data):
    tokens=re.findall(r"[MLQCHVZ]|-?\d+(?:\.\d+)?",data)
    i=0;point=(0,0);shape=[]
    while i<len(tokens):
        cmd=tokens[i];i+=1
        n={"M":2,"L":2,"Q":4,"C":6,"H":1,"V":1,"Z":0}[cmd]
        v=list(map(float,tokens[i:i+n]));i+=n
        if cmd=="M":
            if shape:yield shape
            point=tuple(v);shape=[point]
        elif cmd=="Z":
            if shape:yield shape;shape=[]
        elif cmd in ("L","H","V"):
            point=tuple(v) if cmd=="L" else (v[0],point[1]) if cmd=="H" else (point[0],v[0])
            shape.append(point)
        else:
            x,y=point
            for k in range(1,33):
                t=k/32;u=1-t
                if cmd=="Q":p=(u*u*x+2*u*t*v[0]+t*t*v[2],u*u*y+2*u*t*v[1]+t*t*v[3])
                else:p=(u**3*x+3*u*u*t*v[0]+3*u*t*t*v[2]+t**3*v[4],u**3*y+3*u*u*t*v[1]+3*u*t*t*v[3]+t**3*v[5])
                shape.append(p)
            point=tuple(v[-2:])
    if shape:yield shape

def build():
    root=ET.parse(ROOT/"radiscale_logo.xml").getroot()
    scale=8
    image=Image.new("RGBA",(108*scale,108*scale))
    draw=ImageDraw.Draw(image)
    for p in root:
        for shape in paths(p.attrib[NS+"pathData"]):
            xy=[(round(x*scale),round(y*scale)) for x,y in shape]
            draw.polygon(xy,fill=p.attrib[NS+"fillColor"])
            if NS+"strokeColor" in p.attrib:
                draw.line(xy+[xy[0]],fill=p.attrib[NS+"strokeColor"],width=round(float(p.attrib[NS+"strokeWidth"])*scale),joint="curve")
    image.resize((108,108),Image.Resampling.LANCZOS).save(ROOT/"radiscale_logo.png")
    image.resize((256,256),Image.Resampling.LANCZOS).save(ROOT/"radiscale.ico",sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
if __name__=="__main__":build()
