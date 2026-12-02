"""Verify executable and actual H.264 output from unpacked package payload."""
import json, subprocess, sys, tempfile
from pathlib import Path
def run(args,timeout=90):
    return subprocess.run([str(a) for a in args],capture_output=True,text=True,check=True,timeout=timeout).stdout
def main():
    root=Path(sys.argv[1]).resolve()/"App"
    exe=root/"RadiscalePro.exe"
    run([exe,"--self-test"],60)
    ff=root/"_internal"/"ffmpeg.exe";probe=root/"_internal"/"ffprobe.exe"
    with tempfile.TemporaryDirectory() as d:
        output=Path(d)/"test.mp4"
        run([ff,"-v","error","-y","-f","lavfi","-i","testsrc2=s=160x90:r=24:d=1","-f","lavfi","-i","sine=frequency=440:duration=1","-vf","scale=320:180,fps=60","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-shortest",output])
        data=json.loads(run([probe,"-v","error","-show_streams","-of","json",output]))
        assert any(s.get("codec_name")=="h264" and s.get("width")==320 and s.get("height")==180 and s.get("r_frame_rate")=="60/1" for s in data["streams"])
        assert any(s.get("codec_name")=="aac" for s in data["streams"])
    print("MSIX payload executable and real CPU conversion verified")
if __name__=="__main__":main()
