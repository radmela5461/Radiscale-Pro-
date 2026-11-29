import os,queue,subprocess,sys,tempfile,threading,tkinter as tk
from tkinter import ttk,filedialog,messagebox
from pathlib import Path
from datetime import datetime
import engine

BG="#060d13"; CARD="#101e28"; TEXT="#e9f7fc"; CYAN="#24deec"; EDGE="#284857"

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Radiscale Pro Desktop v"+engine.VERSION);self.geometry("960x740");self.minsize(720,650);self.configure(bg=BG)
        self.files=[];self.q=queue.Queue();self.stop=threading.Event();self.proc=None;self.busy=False;self.ready=False;self.closing=False
        self.output=tk.StringVar(value=str(Path.home()/"Videos"/"radiscale"));self.res=tk.StringVar(value="1080P");self.fps=tk.StringVar(value="60");self.rate=tk.StringVar(value="15");self.codec=tk.StringVar(value="H.264");self.color=tk.StringVar(value="Orijinal");self.mode=tk.StringVar(value="Otomatik");self.audio_rate=tk.StringVar(value="320k")
        self.motion=tk.BooleanVar(value=True);self.sharp=tk.BooleanVar(value=True);self.audio=tk.BooleanVar(value=False)
        self.status=tk.StringVar(value="Motor kontrol ediliyor…");self.progress=tk.DoubleVar(value=0)
        self.build();self.protocol("WM_DELETE_WINDOW",self.close);self.after(100,self.poll)
        threading.Thread(target=self.check,daemon=True).start()
    def label(self,p,text):
        return tk.Label(p,text=text,bg=CARD,fg=TEXT,font=("Segoe UI",10),anchor="w")
    def card(self,p,title):
        f=tk.Frame(p,bg=CARD,highlightbackground=EDGE,highlightthickness=1,padx=14,pady=10)
        tk.Label(f,text=title,bg=CARD,fg=CYAN,font=("Segoe UI",11,"bold")).pack(anchor="w",pady=(0,7));return f
    def build(self):
        s=ttk.Style(self);s.theme_use("clam");s.configure("TCombobox",fieldbackground="#142935",foreground=TEXT,background="#142935",arrowcolor=CYAN);s.map("TCombobox",fieldbackground=[("readonly","#142935")],foreground=[("readonly",TEXT)]);s.configure("TProgressbar",background=CYAN,troughcolor="#203744")
        tk.Label(self,text="◈  Radiscale Pro   |   DESKTOP",bg=BG,fg=CYAN,font=("Segoe UI",25,"bold"),pady=14).pack(anchor="w",padx=20)
        b=tk.Frame(self,bg=BG,padx=18);b.pack(fill="both",expand=True);b.columnconfigure(0,weight=1);b.columnconfigure(1,weight=1);b.rowconfigure(1,weight=1)
        f=self.card(b,"KAYNAK VİDEOLAR");f.grid(row=0,column=0,sticky="nsew",padx=5,pady=5)
        self.list=tk.Listbox(f,bg=BG,fg=TEXT,height=4);self.list.pack(fill="both",expand=True)
        tk.Button(f,text="Video seç +",command=self.pick,bg=CYAN,fg=BG,pady=6,relief="flat").pack(fill="x")
        m=self.card(b,"İŞLEM PANELİ");m.grid(row=0,column=1,sticky="nsew",padx=5,pady=5)
        self.label(m,os.environ.get("PROCESSOR_IDENTIFIER","CPU yazılımsal işleme")).pack(anchor="w")
        tk.Label(m,textvariable=self.status,bg=CARD,fg=CYAN,wraplength=360,justify="left").pack(fill="x",pady=10);ttk.Progressbar(m,variable=self.progress,maximum=100).pack(fill="x")
        c=self.card(b,"ÇIKTI AYARLARI");c.grid(row=1,column=0,sticky="nsew",padx=5,pady=5)
        for label,var,values in [("Çözünürlük",self.res,tuple(engine.SIZES)),("FPS",self.fps,("60","90","120")),("Codec",self.codec,("H.264","H.265")),("Renk profili",self.color,("Orijinal","OLED","AMOLED")),("Performans",self.mode,tuple(engine.PRESETS)),("Ses bitrate",self.audio_rate,("192k","256k","320k","copy"))]:
            r=tk.Frame(c,bg=CARD);r.pack(fill="x",pady=5);self.label(r,label).pack(side="left");ttk.Combobox(r,textvariable=var,values=values,state="readonly",width=13).pack(side="right")
        a=self.card(b,"GÖRÜNTÜ & SES");a.grid(row=1,column=1,sticky="nsew",padx=5,pady=5)
        self.label(a,"Video bitrate (15–1000 Mbps)").pack(anchor="w");tk.Entry(a,textvariable=self.rate,bg="#142935",fg=TEXT,insertbackground=TEXT).pack(fill="x")
        sl=ttk.Scale(a,from_=15,to=1000,command=lambda v:self.rate.set(str(round(float(v)))));sl.set(15);sl.pack(fill="x")
        for label,var in [("Hareket interpolasyonu (kapalı: kare tekrarı)",self.motion),("Keskinleştirme",self.sharp),("Ses gürültüsü azaltma / normalizasyon",self.audio)]:
            tk.Checkbutton(a,text=label,variable=var,bg=CARD,fg=TEXT,activebackground=CARD,activeforeground=CYAN,selectcolor=BG,anchor="w").pack(fill="x",pady=4)
        self.label(a,"HDR: bu sürümde SDR").pack(anchor="w");self.label(a,"Kayıt konumu").pack(anchor="w")
        tk.Entry(a,textvariable=self.output,bg=BG,fg=TEXT,insertbackground=TEXT).pack(fill="x");tk.Button(a,text="Klasör seç",command=self.folder).pack(fill="x",pady=4)
        footer=tk.Frame(self,bg=BG,padx=20,pady=12);footer.pack(fill="x")
        self.startbtn=tk.Button(footer,text="▶ UPSCALE BAŞLAT",bg=CYAN,fg=BG,relief="flat",font=("Segoe UI",13,"bold"),pady=9,command=self.start,state="disabled");self.startbtn.pack(side="left",fill="x",expand=True)
        tk.Button(footer,text="İptal",command=self.cancel,bg=CARD,fg=TEXT,padx=20,pady=9).pack(side="right",padx=10)
    def check(self):
        try:engine.verify();self.q.put(("ready","FFmpeg ve FFprobe hazır"))
        except Exception as e:self.q.put(("status",str(e)))
    def pick(self):
        if self.busy:return
        x=filedialog.askopenfilenames(filetypes=[("Videolar","*.mp4 *.mkv *.mov *.avi *.webm *.m4v"),("Tüm dosyalar","*.*")])
        if x:
            self.files=list(x);self.list.delete(0,"end")
            for f in x:self.list.insert("end",Path(f).name)
    def folder(self):
        if self.busy:return
        x=filedialog.askdirectory()
        if x:self.output.set(x)
    def start(self):
        if self.busy or not self.ready:return
        if not self.files:messagebox.showinfo("Radiscale","Önce video seçin.");return
        try:
            opts=dict(res=self.res.get(),fps=int(self.fps.get()),rate=int(self.rate.get()),codec=self.codec.get(),color=self.color.get(),mode=self.mode.get(),audio_rate=self.audio_rate.get(),motion=self.motion.get(),sharp=self.sharp.get(),audio=self.audio.get())
            engine.command("a","b",**opts)
            if not self.output.get().strip():raise ValueError("Kayıt klasörü gerekli.")
            dest=Path(self.output.get());dest.mkdir(parents=True,exist_ok=True)
        except Exception as e:messagebox.showerror("Ayar hatası",str(e));return
        self.busy=True;self.stop.clear();self.startbtn.configure(state="disabled");self.progress.set(0)
        threading.Thread(target=self.render,args=(list(self.files),dest,opts),daemon=True).start()
    def render(self,files,dest,opts):
        ok=0;errors=[]
        for n,src in enumerate(files,1):
            if self.stop.is_set():break
            partial=None
            try:
                dur,v=engine.probe(src)
                if self.stop.is_set():break
                name=Path(src).stem[:85]+"_"+opts["res"]+"_"+str(opts["fps"])+"FPS_"+datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                final=dest/(name+".mp4");partial=dest/(name+".partial.mp4")
                self.q.put(("status",f"İşleniyor {n}/{len(files)}: {Path(src).name}"))
                with tempfile.TemporaryFile() as log:
                    p=subprocess.Popen(engine.command(src,partial,index=int(v["index"]),**opts),stdout=subprocess.PIPE,stderr=log,text=True,encoding="utf-8",errors="replace",creationflags=engine.FLAGS);self.proc=p
                    if self.stop.is_set():p.terminate()
                    for line in p.stdout:
                        if dur>0 and line.startswith("out_time_us="):
                            try:self.q.put(("progress",100*(n-1+max(0,min(.99,int(line.split("=")[1])/1e6/dur)))/len(files)))
                            except ValueError:pass
                    code=p.wait();self.proc=None
                    if self.stop.is_set():break
                    if code or not partial.is_file() or not partial.stat().st_size:
                        log.seek(0);raise RuntimeError(log.read()[-1400:].decode("utf-8","replace") or "FFmpeg hatası")
                partial.replace(final);ok+=1;self.q.put(("progress",100*n/len(files)))
            except Exception as e:errors.append(Path(src).name+": "+str(e))
            finally:
                self.proc=None
                if partial is not None:
                    try:partial.unlink(missing_ok=True)
                    except OSError:pass
        self.q.put(("done",("İptal edildi. " if self.stop.is_set() else "")+f"{ok}/{len(files)} video kaydedildi."+"\n"+"\n".join(errors)))
    def cancel(self):
        self.stop.set();p=self.proc
        if p is not None and p.poll() is None:
            try:p.terminate()
            except OSError:pass
    def close(self):
        if self.busy:
            if messagebox.askyesno("Radiscale","İşlem iptal edilsin mi?"):self.closing=True;self.cancel()
        else:self.destroy()
    def poll(self):
        try:
            while True:
                k,v=self.q.get_nowait()
                if k=="progress":self.progress.set(v)
                elif k=="ready":self.ready=True;self.status.set(v);self.startbtn.configure(state="normal")
                elif k=="done":
                    self.busy=False;self.status.set(v[:220]);self.startbtn.configure(state="normal")
                    if self.closing:self.destroy();return
                    messagebox.showinfo("Radiscale",v)
                else:self.status.set(v)
        except queue.Empty:pass
        self.after(100,self.poll)

if __name__=="__main__":
    if "--self-test" in sys.argv:engine.verify();sys.exit(0)
    App().mainloop()
