import json, os, shutil, subprocess, sys
from pathlib import Path

VERSION="0.1.0"
SIZES={"720P":(1280,720),"1080P":(1920,1080),"2K":(2560,1440),"4K":(3840,2160),"8K":(7680,4320)}
PRESETS={"Otomatik":"veryfast","Ekonomik":"ultrafast","Dengeli":"veryfast","Turbo":"superfast","Kalite":"fast"}
FLAGS=getattr(subprocess,"CREATE_NO_WINDOW",0)

def tool(name):
    exe=name+(".exe" if os.name=="nt" else "")
    root=Path(getattr(sys,"_MEIPASS",Path(__file__).resolve().parent))
    for p in (root/exe,root/"bin"/exe):
        if p.is_file():return str(p)
    p=shutil.which(name)
    if not p:raise RuntimeError(name+" bulunamadı.")
    return p

def run(args, timeout=60):
    return subprocess.run(args,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=timeout,creationflags=FLAGS,check=True)

def verify():
    for name in ("ffmpeg","ffprobe"):run([tool(name),"-version"],20)

def probe(path):
    d=json.loads(run([tool("ffprobe"),"-v","error","-show_streams","-show_format","-of","json",str(path)]).stdout)
    v=next((s for s in d["streams"] if s.get("codec_type")=="video" and not s.get("disposition",{}).get("attached_pic")),None)
    if v is None:raise ValueError("Video akışı bulunamadı.")
    if v.get("color_transfer") in ("smpte2084","arib-std-b67") or v.get("color_primaries")=="bt2020":raise ValueError("HDR kaynakları henüz desteklenmiyor.")
    return float(d.get("format",{}).get("duration") or v.get("duration") or 0),v

def scale(res):
    l,s=SIZES[res]
    w=f"if(gte(dar,1),min({l},{s}*dar),min({s},{l}*dar))"
    h=f"if(gte(dar,1),min({s},{l}/dar),min({l},{s}/dar))"
    return f"scale=w='max(2,2*floor({w}/2))':h='max(2,2*floor({h}/2))':flags=lanczos,setsar=1"

def command(src,dst,*,res="1080P",fps=60,rate=15,codec="H.264",color="Orijinal",mode="Otomatik",audio_rate="320k",motion=True,sharp=True,audio=False,index=0):
    if res not in SIZES or fps not in (60,90,120) or not 15<=rate<=1000:raise ValueError("Çözünürlük, FPS veya bitrate geçersiz.")
    if codec not in ("H.264","H.265") or color not in ("Orijinal","OLED","AMOLED") or mode not in PRESETS or audio_rate not in ("192k","256k","320k","copy"):raise ValueError("Geçersiz profil.")
    if audio and audio_rate=="copy":raise ValueError("Ses iyileştirme için AAC seçin.")
    t=max(1,min(16,(os.cpu_count() or 2)-1))
    if mode=="Ekonomik":t=min(t,2)
    if mode=="Dengeli":t=min(t,6)
    vf=("minterpolate=fps=" if motion else "fps=")+str(fps)+","+scale(res)
    if sharp:vf+=",unsharp=5:5:1.0:5:5:0.0"
    if color!="Orijinal":vf+=",eq=contrast="+("1.05:saturation=1.08" if color=="OLED" else "1.10:saturation=1.15")
    enc="libx265" if codec=="H.265" else "libx264"
    a=[tool("ffmpeg"),"-hide_banner","-nostdin","-y","-loglevel","error","-progress","pipe:1","-nostats","-i",str(src),"-map",f"0:{index}","-map","0:a:0?","-filter_threads",str(min(t,4)),"-vf",vf,"-c:v",enc,"-threads",str(t),"-preset",PRESETS[mode],"-b:v",f"{rate}M","-pix_fmt","yuv420p"]
    if enc=="libx265":a+=["-x265-params",f"pools={t}:frame-threads={min(2,t)}"]
    a+=["-c:a","copy"] if audio_rate=="copy" else ["-c:a","aac","-b:a",audio_rate]
    if audio:a+=["-af","afftdn,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.95"]
    return a+["-movflags","+faststart",str(dst)]
