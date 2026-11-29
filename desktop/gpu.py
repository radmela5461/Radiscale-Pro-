"""Probe real encoder availability, never infer acceleration from brand alone."""
import functools, subprocess
import engine

BACKENDS={"NVIDIA NVENC":"nvenc","AMD AMF":"amf","Intel Quick Sync":"qsv","Windows Media Foundation":"mf"}
GPU_AUTO="Auto GPU"
CPU="CPU"

def encoder(codec,backend):
    stem="hevc" if codec=="H.265" else "h264"
    if backend==CPU:return "libx265" if stem=="hevc" else "libx264"
    return stem+"_"+BACKENDS[backend]

def flags(backend,mode):
    if backend=="NVIDIA NVENC":return ["-preset",{"Ekonomik":"p2","Turbo":"p2","Kalite":"p6"}.get(mode,"p4")]
    if backend=="AMD AMF":return ["-quality",{"Ekonomik":"speed","Turbo":"speed","Kalite":"quality"}.get(mode,"balanced")]
    if backend=="Intel Quick Sync":return ["-preset",{"Ekonomik":"veryfast","Turbo":"veryfast","Kalite":"slow"}.get(mode,"medium")]
    if backend=="Windows Media Foundation":return ["-hw_encoding","1"]
    return []

@functools.lru_cache(maxsize=16)
def available(codec,backend):
    if backend==CPU:return True
    try:
        engine.run([engine.tool("ffmpeg"),"-hide_banner","-v","error","-f","lavfi","-i","testsrc2=size=320x240:rate=30","-frames:v","4","-c:v",encoder(codec,backend),*flags(backend,"Otomatik"),"-pix_fmt","nv12","-f","null","-"],20)
        return True
    except (OSError,RuntimeError,subprocess.SubprocessError):return False

def candidates(codec,requested):
    if requested==CPU:return [CPU]
    if requested not in (GPU_AUTO,*BACKENDS):raise ValueError("Invalid GPU backend")
    order=list(BACKENDS) if requested==GPU_AUTO else [requested]
    return [b for b in order if available(codec,b)]

@functools.lru_cache(maxsize=1)
def vulkan_available():
    try:
        engine.run([engine.tool("ffmpeg"),"-v","error","-init_hw_device","vulkan=rs:0","-filter_hw_device","rs","-f","lavfi","-i","color=s=320x240:r=30","-frames:v","2","-vf","format=nv12,hwupload,scale_vulkan=w=640:h=480,hwdownload,format=nv12","-f","null","-"],20)
        return True
    except (OSError,RuntimeError,subprocess.SubprocessError):return False

def dimensions(video,res):
    l,s=engine.SIZES[res]
    w,h=int(video["width"]),int(video["height"])
    try:
        n,d=map(int,video.get("sample_aspect_ratio","1:1").split(":"))
        if n>0 and d>0:w=w*n/d
    except (ValueError,ZeroDivisionError):pass
    rotation=next((v.get("rotation",0) for v in video.get("side_data_list",[]) if "rotation" in v),video.get("tags",{}).get("rotate",0))
    if int(rotation)%180:w,h=h,w
    dar=w/h
    bw,bh=(l,s) if dar>=1 else (s,l)
    return max(2,int(min(bw,bh*dar)//2)*2),max(2,int(min(bh,bw/dar)//2)*2)
