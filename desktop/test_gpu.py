import unittest,tempfile
from unittest.mock import patch
from pathlib import Path
import engine,gpu,i18n

class Tests(unittest.TestCase):
    def test_locales(self):
        self.assertEqual(len(i18n.LANGS),12)
        for lang,row in i18n.ROWS.items():
            self.assertEqual(len(row.split("|")),len(i18n.KEYS),lang)
            for k in i18n.KEYS:self.assertTrue(i18n.tr(lang,k),lang)
    def test_backends(self):
        with patch.object(gpu,"available",side_effect=lambda c,b:b=="AMD AMF"):
            self.assertEqual(gpu.candidates("H.264",gpu.GPU_AUTO),["AMD AMF"])
            self.assertEqual(gpu.candidates("H.264","NVIDIA NVENC"),[])
            self.assertEqual(gpu.candidates("H.264",gpu.CPU),[gpu.CPU])
        with patch.object(gpu,"available",return_value=False):
            self.assertEqual(gpu.candidates("H.264",gpu.GPU_AUTO),[])
        for vendor,suffix in gpu.BACKENDS.items():
            args=engine.command("a","b",codec="H.265",backend=vendor,video={"width":160,"height":90},gpu_scale=True,hw_decode=True)
            self.assertEqual(args[args.index("-c:v")+1],"hevc_"+suffix)
            self.assertIn("scale_vulkan=w=1920:h=1080",args[args.index("-vf")+1])
            self.assertIn("d3d11va",args)
            self.assertNotIn("libx265",args)
    def test_orientation(self):
        self.assertEqual(gpu.dimensions({"width":1920,"height":1080,"side_data_list":[{"rotation":90}]},"720P"),(720,1280))
        self.assertEqual(gpu.dimensions({"width":640,"height":480},"720P"),(960,720))
    def test_copy(self):
        args=engine.command("a","b",hdr="Original stream",video={"color_transfer":"smpte2084"})
        self.assertEqual(args[args.index("-c")+1],"copy")
        self.assertNotIn("-vf",args)
        with self.assertRaises(ValueError):engine.command("a","b",video={"color_transfer":"arib-std-b67"})
    def test_hdr_conversion_arguments(self):
        for hdr,transfer in (("HDR10","smpte2084"),("HLG","arib-std-b67")):
            args=engine.command("a","b",codec="H.265",hdr=hdr)
            self.assertEqual(args[args.index("-color_trc")+1],transfer)
            self.assertEqual(args[args.index("-pix_fmt")+1],"yuv420p10le")
        with self.assertRaises(ValueError):engine.command("a","b",codec="H.265",hdr="HDR10",backend="NVIDIA NVENC")
    def test_actual_desktop_render_controller(self):
        import main,threading,queue
        from types import SimpleNamespace
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);src=root/"input.mp4";dest=root/"out";dest.mkdir()
            engine.run([engine.tool("ffmpeg"),"-y","-v","error","-f","lavfi","-i","testsrc2=size=160x90:rate=24:duration=0.8","-c:v","libx264",str(src)])
            app=SimpleNamespace(stop=threading.Event(),q=queue.Queue(),proc=None,t=lambda s:s)
            app.encode=lambda *args:main.App.encode(app,*args)
            opts=dict(res="720P",fps=60,rate=15,codec="H.264",color="Orijinal",mode="Ekonomik",audio_rate="320k",motion=False,sharp=False,audio=False,hdr="SDR")
            main.App.render(app,[str(src)],dest,opts,gpu.CPU,False)
            out=list(dest.glob("*.mp4"))
            self.assertEqual(len(out),1)
            self.assertNotIn("partial",out[0].name)
            self.assertEqual(engine.probe(out[0])[1]["avg_frame_rate"],"60/1")
            events=list(app.q.queue)
            self.assertIn(("progress",100.0),events)
            self.assertTrue(any(k=="done" and v.startswith("1/1") for k,v in events),events)

if __name__=="__main__":unittest.main()
