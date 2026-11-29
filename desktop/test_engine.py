import tempfile,unittest
from pathlib import Path
import engine
class Tests(unittest.TestCase):
    def test_render(self):
        engine.verify()
        with tempfile.TemporaryDirectory() as p:
            for size,target in (("160x90",(1280,720)),("90x160",(720,1280))):
                a=Path(p)/("in"+size+".mp4");b=Path(p)/("out"+size+".mp4")
                engine.run([engine.tool("ffmpeg"),"-y","-v","error","-f","lavfi","-i",f"testsrc2=size={size}:rate=24:duration=0.8","-c:v","libx264",str(a)])
                engine.run(engine.command(a,b,res="720P",fps=60),180)
                dur,v=engine.probe(b)
                self.assertEqual((v["width"],v["height"]),target)
                self.assertEqual(v["avg_frame_rate"],"60/1")
                self.assertGreater(dur,0.2)
    def test_invalid(self):
        with self.assertRaises(ValueError):engine.command("a","b",rate=14)
if __name__=="__main__":unittest.main()
