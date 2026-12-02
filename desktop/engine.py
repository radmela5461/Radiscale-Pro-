import json, os, shutil, subprocess, sys
from pathlib import Path

VERSION="0.4.0"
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
    try:duration=float(d.get("format",{}).get("duration") or v.get("duration") or 0)
    except (ValueError,TypeError):duration=0
    return duration,v

def scale(res):
    l,s=SIZES[res]
    w=f"if(gte(dar,1),min({l},{s}*dar),min({s},{l}*dar))"
    h=f"if(gte(dar,1),min({s},{l}/dar),min({l},{s}/dar))"
    return f"scale=w='max(2,2*floor({w}/2))':h='max(2,2*floor({h}/2))':flags=lanczos,setsar=1"

def command(src,dst,*,res="1080P",fps=60,rate=15,codec="H.264",color="Orijinal",mode="Otomatik",audio_rate="320k",motion=True,sharp=True,audio=False,index=0,backend="CPU",video=None,gpu_scale=False,hw_decode=False,hdr="SDR"):
    if res not in SIZES or fps not in (60,90,120) or not 15<=rate<=1000:raise ValueError("Çözünürlük, FPS veya bitrate geçersiz.")
    if codec not in ("H.264","H.265") or color not in ("Orijinal","OLED","AMOLED") or mode not in PRESETS or audio_rate not in ("192k","256k","320k","copy"):raise ValueError("Geçersiz profil.")
    if hdr!="Original stream" and audio and audio_rate=="copy":raise ValueError("Audio filters require AAC.")
    import gpu
    if hdr not in ("SDR","HDR10","HLG","Original stream"):raise ValueError("Invalid HDR mode")
    if hdr=="Original stream":
        return [tool("ffmpeg"),"-hide_banner","-nostdin","-y","-loglevel","error","-progress","pipe:1","-nostats","-i",str(src),"-map",f"0:{index}","-map","0:a:0?","-c","copy",str(dst)]
    source_hdr=bool(video and (video.get("color_transfer") in ("smpte2084","arib-std-b67") or video.get("color_primaries")=="bt2020"))
    if source_hdr:raise ValueError("HDR source: choose Original stream to retain the encoded video; HDR re-encoding is not validated.")
    if hdr!="SDR" and (backend!="CPU" or codec!="H.265"):
        raise ValueError("Experimental HDR conversion requires CPU and H.265.")
    if hdr!="SDR" and video and (video.get("color_space") not in (None,"unknown","bt709") or video.get("color_primaries") not in (None,"unknown","bt709")):raise ValueError("Experimental HDR requires BT.709 SDR source.")
    t=max(1,min(16,(os.cpu_count() or 2)-1))
    if mode=="Ekonomik":t=min(t,2)
    if mode=="Dengeli":t=min(t,6)
    cuda_scale=gpu_scale=="cuda"
    cuda_decode=hw_decode=="cuda"
    if cuda_scale:
        if backend!=gpu.NVIDIA or not video or hdr!="SDR":raise ValueError("CUDA scaling requires NVIDIA NVENC, SDR and source dimensions.")
        if cuda_decode and not gpu.nvidia_direct(video,dict(motion=motion,sharp=sharp,color=color)):
            raise ValueError("CUDA direct path cannot use CPU pixel filters or autorotation.")
        w,h=gpu.dimensions(video,res)
        filters=[]
        # CPU-only filters are explicit, before the one-time upload of each frame.
        if not cuda_decode:
            if motion:filters.append("minterpolate=fps="+str(fps))
            if sharp:filters.append("unsharp=5:5:1.0:5:5:0.0")
            if color!="Orijinal":filters.append("eq=contrast="+("1.05:saturation=1.08" if color=="OLED" else "1.10:saturation=1.15"))
            filters.extend(["format=nv12","hwupload"])
        filters.extend([f"scale_cuda=w={w}:h={h}:format=nv12:interp_algo=lanczos:passthrough=0","setsar=1"])
        vf=",".join(filters)
    else:
        vf=("minterpolate=fps=" if motion else "fps=")+str(fps)+","
    if not cuda_scale and gpu_scale and backend!="CPU" and video:
        w,h=gpu.dimensions(video,res)
        vf+=f"format=nv12,hwupload,scale_vulkan=w={w}:h={h},hwdownload,format=nv12,setsar=1"
    elif not cuda_scale:vf+=scale(res)
    if sharp and not cuda_scale:vf+=",unsharp=5:5:1.0:5:5:0.0"
    if color!="Orijinal" and not cuda_scale:vf+=",eq=contrast="+("1.05:saturation=1.08" if color=="OLED" else "1.10:saturation=1.15")
    enc=gpu.encoder(codec,backend)
    if hdr!="SDR":
        transfer="smpte2084" if hdr=="HDR10" else "arib-std-b67"
        vf+=",format=yuv420p,zscale=pin=709:tin=709:min=709:p=2020:t=linear:m=gbr:npl=100,format=gbrpf32le,zscale=p=2020:t="+transfer+":m=2020_ncl:r=limited:npl=100,format=yuv420p10le"
    a=[tool("ffmpeg"),"-hide_banner","-nostdin","-y","-loglevel","error","-progress","pipe:1","-nostats"]
    if cuda_scale:a+=["-init_hw_device","cuda=rs:0","-filter_hw_device","rs"]
    elif gpu_scale and backend!="CPU" and video:a+=["-init_hw_device","vulkan=rs:0","-filter_hw_device","rs"]
    if cuda_decode:a+=["-hwaccel","cuda","-hwaccel_device","rs","-hwaccel_output_format","cuda"]
    elif hw_decode and backend!="CPU":a+=["-hwaccel","d3d11va"]
    a+=["-i",str(src),"-map",f"0:{index}","-map","0:a:0?","-filter_threads",str(min(t,4)),"-vf",vf,"-c:v",enc,"-threads",str(t),"-b:v",f"{rate}M","-pix_fmt","cuda" if cuda_scale else "yuv420p10le" if hdr!="SDR" else "yuv420p" if backend=="CPU" else "nv12"]
    if cuda_scale:a+=["-r",str(fps),"-fps_mode","cfr"]
    a+=["-preset",PRESETS[mode]] if backend=="CPU" else gpu.flags(backend,mode)
    if hdr!="SDR":a+=["-color_primaries","bt2020","-color_trc",transfer,"-colorspace","bt2020nc","-color_range","tv"]
    if enc=="libx265":a+=["-x265-params",f"pools={t}:frame-threads={min(2,t)}"+(":hdr10=1:repeat-headers=1" if hdr=="HDR10" else "")]
    a+=["-c:a","copy"] if audio_rate=="copy" else ["-c:a","aac","-b:a",audio_rate]
    if audio:a+=["-af","afftdn,loudnorm=I=-16:TP=-1.5:LRA=11,alimiter=limit=0.95"]
    return a+["-movflags","+faststart",str(dst)]
