import unittest, tempfile
from pathlib import Path
from unittest.mock import patch
import engine,gpu

class NvidiaTests(unittest.TestCase):
    def opts(self,**overrides):
        return dict(dict(motion=False,sharp=False,color="Orijinal"),**overrides)
    def test_cuda_direct(self):
        v={"width":1920,"height":1080}
        for codec,name in (("H.264","h264_nvenc"),("H.265","hevc_nvenc")):
            a=engine.command("in","out",video=v,res="4K",fps=120,rate=100,codec=codec,backend=gpu.NVIDIA,gpu_scale="cuda",hw_decode="cuda",**self.opts())
            self.assertEqual(a[a.index("-c:v")+1],name)
            self.assertEqual(a[a.index("-hwaccel_output_format")+1],"cuda")
            self.assertEqual(a[a.index("-pix_fmt")+1],"cuda")
            vf=a[a.index("-vf")+1]
            self.assertIn("scale_cuda=w=3840:h=2160",vf)
            self.assertNotIn("hwdownload",vf)
            self.assertNotIn("hwupload",vf)
            self.assertNotIn("fps=",vf)
            self.assertEqual(a[a.index("-r")+1],"120")
            self.assertNotIn("libx265",a)
    def test_cuda_hybrid_and_rotation(self):
        v={"width":1920,"height":1080,"side_data_list":[{"rotation":90}]}
        a=engine.command("in","out",video=v,res="720P",backend=gpu.NVIDIA,gpu_scale="cuda",**self.opts(motion=True,sharp=True,color="OLED"))
        vf=a[a.index("-vf")+1]
        self.assertIn("minterpolate=fps=60",vf)
        self.assertIn("unsharp",vf)
        self.assertIn("eq=",vf)
        self.assertIn("format=nv12,hwupload,scale_cuda=w=720:h=1280",vf)
        self.assertNotIn("hwdownload",vf)
        self.assertNotIn("-hwaccel",a)
        with self.assertRaises(ValueError):engine.command("in","out",video=v,backend=gpu.NVIDIA,gpu_scale="cuda",hw_decode="cuda",**self.opts())
    def test_plans(self):
        v={"width":1920,"height":1080}
        self.assertEqual(gpu.job_plans([gpu.NVIDIA],True,False,v,self.opts()),[(gpu.NVIDIA,"cuda","cuda"),(gpu.NVIDIA,"cuda",False)])
        self.assertEqual(gpu.job_plans([gpu.NVIDIA],True,False,v,self.opts(motion=True)),[(gpu.NVIDIA,"cuda",False)])
        self.assertEqual(gpu.job_plans([gpu.NVIDIA],False,False,v,self.opts()),[(gpu.NVIDIA,False,False)])
        self.assertEqual(gpu.job_plans([gpu.NVIDIA],True,True,v,self.opts())[-1],(gpu.CPU,False,False))
        self.assertIn("NVENC 35%",gpu.describe_stats("GeForce RTX, 20, 35, 12"))
    def test_packaged_cuda_features(self):
        # Ensure the FFmpeg distribution actually contains the required features.
        for arg,expected in (("-encoders",("h264_nvenc","hevc_nvenc")),("-filters",("scale_cuda",)),("-hwaccels",("cuda",))):
            p=engine.run([engine.tool("ffmpeg"),"-hide_banner",arg])
            for name in expected:self.assertIn(name,p.stdout+p.stderr)
    def test_real_cuda_if_present(self):
        if not gpu.target_available("H.264",gpu.NVIDIA,1280,720,60,15,"Otomatik"):self.skipTest("No compatible NVIDIA hardware on runner")
        with tempfile.TemporaryDirectory() as tmp:
            src=Path(tmp)/"in.mp4";dst=Path(tmp)/"out.mp4"
            engine.run([engine.tool("ffmpeg"),"-y","-v","error","-f","lavfi","-i","testsrc2=size=160x90:rate=24:duration=1","-c:v","libx264",str(src)])
            _,v=engine.probe(src)
            engine.run(engine.command(src,dst,video=v,res="720P",fps=60,backend=gpu.NVIDIA,gpu_scale="cuda",hw_decode="cuda",**self.opts()),120)
            _,out=engine.probe(dst)
            self.assertEqual((out["width"],out["height"]),(1280,720))
            self.assertEqual(out["avg_frame_rate"],"60/1")
if __name__=="__main__":unittest.main()
