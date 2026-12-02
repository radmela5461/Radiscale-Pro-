import unittest, tkinter as tk
from unittest.mock import patch
from pathlib import Path
from PIL import Image
import main,dashboard,settings
class DashboardTests(unittest.TestCase):
    def test_branding(self):
        with Image.open(dashboard.asset("radiscale_logo.png")) as im:self.assertEqual(im.size,(108,108))
        with Image.open(dashboard.asset("radiscale.ico")) as im:self.assertIn((32,32),im.ico.sizes())
    def test_ui(self):
        with patch.object(settings,"load",return_value={}),patch.object(settings,"save"),patch.object(main.App,"check"):
            app=main.App()
            try:
                app.update()
                for label,var,value in [("Çözünürlük",app.res,"4K"),("FPS",app.fps,"120"),("Codec",app.codec,"H.265"),("Renk profili",app.color,"AMOLED"),("Ses bitrate",app.audio_rate,"192k")]:
                    bar=app.choicebars[label]
                    bar.buttons[value].invoke();app.update()
                    self.assertEqual(var.get(),value)
                    self.assertEqual(bar.buttons[value].cget("bg"),app.colors[3])
                app.rate.set("100");app.progress.set(37);app.refresh_rings()
                self.assertEqual([r.value for r in app.rings],["120","100","37%"])
                app.themebox.set("light");app.change_theme();app.update()
                self.assertEqual(app.colors,dashboard.PALETTES["light"])
                self.assertEqual(app.res.get(),"4K")
                app.langbox.set("English");app.change_lang();app.update()
                self.assertEqual(app.lang,"en")
                self.assertEqual(app.codec.get(),"H.265")
                self.assertEqual(app.backend.get(),"Auto GPU")
            finally:app.destroy()
if __name__=="__main__":unittest.main()
