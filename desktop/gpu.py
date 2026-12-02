"""Probe real encoder availability, never infer acceleration from brand alone."""
import functools, subprocess, tempfile, os, shutil
from pathlib import Path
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


@functools.lru_cache(maxsize=32)
def target_available(codec,backend,width,height,fps,rate,mode):
    """Test the requested dimensions, frame rate, bitrate and actual MP4 output.
    A small generic startup probe is not sufficient for HEVC/MF or 8K/120.
    """
    if backend==CPU:return True
    try:
        with tempfile.TemporaryDirectory(prefix="radiscale-gpu-") as tmp:
            out=Path(tmp)/"probe.mp4"
            engine.run([engine.tool("ffmpeg"),"-hide_banner","-v","error","-y",
                "-f","lavfi","-i",f"color=c=black:s={width}x{height}:r={fps}",
                "-frames:v","6","-an","-c:v",encoder(codec,backend),
                *flags(backend,mode),"-pix_fmt","nv12","-b:v",f"{rate}M",
                "-movflags","+faststart",str(out)],35)
            if not out.is_file() or not out.stat().st_size:return False
            _,v=engine.probe(out)
            from fractions import Fraction
            return (v.get("codec_name")==("hevc" if codec=="H.265" else "h264")
                    and (v.get("width"),v.get("height"))==(width,height)
                    and Fraction(v.get("avg_frame_rate","0/1"))==fps)
    except (OSError,RuntimeError,ValueError,ZeroDivisionError,subprocess.SubprocessError):return False

def target_candidates(codec,requested,video,res,fps,rate,mode,cancelled=lambda:False):
    if requested==CPU:return [CPU]
    if requested not in (GPU_AUTO,*BACKENDS):raise ValueError("Invalid GPU backend")
    w,h=dimensions(video,res)
    order=list(BACKENDS) if requested==GPU_AUTO else [requested]
    result=[]
    for backend in order:
        if cancelled():break
        if target_available(codec,backend,w,h,fps,rate,mode):result.append(backend)
    return result

def render_plans(backends,prefer_scale,allow_cpu=False):
    """Keep the requested codec/resolution/FPS; CPU only by explicit consent."""
    plans=[]
    vulkan=prefer_scale and any(b!=CPU for b in backends) and vulkan_available()
    for b in backends:
        if b!=CPU:
            if vulkan:plans.extend([(b,True,True),(b,True,False)])
            plans.append((b,False,True))
        plans.append((b,False,False))
    if allow_cpu and CPU not in backends:plans.append((CPU,False,False))
    return plans


NVIDIA="NVIDIA NVENC"

def rotation(video):
    return float(next((v.get("rotation",0) for v in video.get("side_data_list",[]) if "rotation" in v),video.get("tags",{}).get("rotate",0)))

def nvidia_direct(video,opts):
    # FFmpeg 7.1's software autorotate and pixel filters cannot operate on CUDA surfaces.
    return rotation(video)%360==0 and not opts["motion"] and not opts["sharp"] and opts["color"]=="Orijinal"

def job_plans(backends,prefer_scale,allow_cpu,video,opts):
    """NVIDIA keeps scaled frames on CUDA through NVENC; never silently CPU-scale."""
    plans=[]
    for backend in backends:
        if backend==NVIDIA:
            if prefer_scale:
                if nvidia_direct(video,opts):
                    plans.append((backend,"cuda","cuda"))
                # CPU decoding/optional filters; upload once, GPU scale and NVENC.
                plans.append((backend,"cuda",False))
            else:
                plans.append((backend,False,False))
        else:
            plans.extend(render_plans([backend],prefer_scale,False))
    if allow_cpu and CPU not in backends:plans.append((CPU,False,False))
    return plans

def nvidia_stats():
    """Optional device-wide telemetry, not per-process utilization."""
    candidates=[shutil.which("nvidia-smi"),str(Path(os.environ.get("SystemRoot",r"C:\Windows"))/"System32"/"nvidia-smi.exe"),str(Path(os.environ.get("ProgramFiles",r"C:\Program Files"))/"NVIDIA Corporation"/"NVSMI"/"nvidia-smi.exe")]
    path=next((p for p in candidates if p and Path(p).is_file()),None)
    if not path:return ""
    try:
        return engine.run([path,"--query-gpu=name,utilization.gpu,utilization.encoder,utilization.decoder","--format=csv,noheader,nounits"],3).stdout.strip()
    except (OSError,RuntimeError,subprocess.SubprocessError):return ""

def describe_stats(raw):
    rows=[]
    for line in raw.splitlines():
        parts=[p.strip() for p in line.split(",")]
        if len(parts)!=4:continue
        name,compute,enc,dec=parts
        def pct(v):return v+"%" if v.isdigit() else "—"
        rows.append(f"{name} | GPU {pct(compute)} · NVENC {pct(enc)} · NVDEC {pct(dec)}")
    return "\n".join(rows)
