import unittest
from unittest.mock import patch
from types import SimpleNamespace
import gpu, engine, main, settings

class Hotfix(unittest.TestCase):
    def test_exact_target(self):
        with patch.object(gpu,"target_available",side_effect=lambda codec,b,w,h,fps,rate,mode:b=="AMD AMF") as probe:
            result=gpu.target_candidates("H.265",gpu.GPU_AUTO,{"width":1080,"height":1920},"4K",120,100,"Kalite")
            self.assertEqual(result,["AMD AMF"])
            probe.assert_any_call("H.265","Windows Media Foundation",2160,3840,120,100,"Kalite")
    def test_fallback_requires_opt_in(self):
        with patch.object(gpu,"vulkan_available",return_value=False):
            self.assertEqual(gpu.render_plans([],True,False),[])
            self.assertEqual(gpu.render_plans([],True,True),[(gpu.CPU,False,False)])
            self.assertEqual(gpu.render_plans(["Windows Media Foundation"],False,False),[("Windows Media Foundation",False,True),("Windows Media Foundation",False,False)])
            self.assertEqual(gpu.render_plans(["Windows Media Foundation"],False,True)[-1],(gpu.CPU,False,False))
    def test_target_mf_rejection(self):
        import subprocess
        gpu.target_available.cache_clear()
        try:
            with patch.object(engine,"tool",return_value="ffmpeg"),patch.object(engine,"run",side_effect=subprocess.CalledProcessError(1,["ffmpeg"],stderr="MF_E_UNSUPPORTED_D3D_TYPE")):
                self.assertFalse(gpu.target_available("H.265","Windows Media Foundation",3840,2160,120,100,"Otomatik"))
        finally:gpu.target_available.cache_clear()
    def test_wheel_child_and_rebuild(self):
        with patch.object(settings,"load",return_value={}),patch.object(settings,"save"),patch.object(main.App,"check"):
            app=main.App()
            try:
                app.geometry("800x540");app.update()
                c=app.scroll_canvas
                self.assertLess(c.yview()[1],1.0)
                btn=app.choicebars["FPS"].buttons["120"]
                old=app.fps.get()
                btn.event_generate("<MouseWheel>",delta=-120);app.update()
                self.assertGreater(c.yview()[0],0)
                self.assertEqual(app.fps.get(),old)
                btn.event_generate("<MouseWheel>",delta=120);app.update()
                self.assertAlmostEqual(c.yview()[0],0,places=2)
                app.themebox.set("light");app.change_theme();app.update()
                c=app.scroll_canvas
                app.choicebars["Codec"].buttons["H.265"].event_generate("<MouseWheel>",delta=-120);app.update()
                self.assertGreater(c.yview()[0],0)
                self.assertEqual(app.codec.get(),"H.264")
                self.assertFalse(app.cpu_fallback.get())
            finally:app.destroy()
if __name__=="__main__":unittest.main()
