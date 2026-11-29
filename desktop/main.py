import os,queue,subprocess,sys,tempfile,threading,tkinter as tk
from tkinter import ttk,filedialog,messagebox
from pathlib import Path
from datetime import datetime
import engine, gpu, i18n, settings
import base64

BG="#060d13"; CARD="#101e28"; TEXT="#e9f7fc"; CYAN="#24deec"; EDGE="#284857"

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Radiscale Pro Desktop v"+engine.VERSION);self.geometry("1080x840");self.minsize(850,720);self.configure(bg=BG)
        self.files=[];self.q=queue.Queue();self.stop=threading.Event();self.proc=None;self.busy=False;self.ready=False;self.closing=False
        self.output=tk.StringVar(value=str(Path.home()/"Videos"/"radiscale"));self.res=tk.StringVar(value="1080P");self.fps=tk.StringVar(value="60");self.rate=tk.StringVar(value="15");self.codec=tk.StringVar(value="H.264");self.color=tk.StringVar(value="Orijinal");self.mode=tk.StringVar(value="Otomatik");self.audio_rate=tk.StringVar(value="320k")
        self.motion=tk.BooleanVar(value=False);self.sharp=tk.BooleanVar(value=False);self.audio=tk.BooleanVar(value=False)
        self.backend=tk.StringVar(value=gpu.GPU_AUTO);self.hdr=tk.StringVar(value="SDR");self.gpu_scale=tk.BooleanVar(value=True);self.lang="tr";self.preview_id=0;self.preview_image=None
        self.saved_vars={k:getattr(self,k) for k in ("output","res","fps","rate","codec","color","mode","audio_rate","motion","sharp","audio","backend","hdr","gpu_scale")}
        saved=settings.load();self.lang=saved.get("lang","tr") if saved.get("lang","tr") in i18n.LANGS else "tr"
        for k,v in self.saved_vars.items():
            if k in saved:
                try:v.set(saved[k])
                except tk.TclError:pass
        for v in self.saved_vars.values():v.trace_add("write",lambda *args:self.save_settings())
        self.status=tk.StringVar(value=self.t("Motor kontrol ediliyor…"));self.progress=tk.DoubleVar(value=0)
        self.build();self.protocol("WM_DELETE_WINDOW",self.close);self.after(100,self.poll)
        threading.Thread(target=self.check,daemon=True).start()
    def t(self,key):return i18n.tr(self.lang,key)
    def save_settings(self):settings.save({"lang":self.lang,**{k:v.get() for k,v in self.saved_vars.items()}})
    def change_lang(self,event=None):
        self.lang=next(k for k,v in i18n.LANGS.items() if v==self.langbox.get());self.save_settings()
        for w in self.winfo_children():w.destroy()
        self.build()
        if not self.busy:self.status.set(self.t("FFmpeg ve FFprobe hazır" if self.ready else "Motor kontrol ediliyor…"))
        for f in self.files:self.list.insert("end",Path(f).name)
        if self.files:self.preview(self.files[0])
        self.startbtn.configure(state="normal" if self.ready and not self.busy else "disabled")
    def combo(self,parent,var,values):
        labels=[self.t(x) for x in values];box=ttk.Combobox(parent,values=labels,state="readonly",width=19)
        if var.get() not in values:var.set(values[0])
        box.current(list(values).index(var.get()));box.bind("<<ComboboxSelected>>",lambda e:var.set(values[box.current()]));box.pack(side="right")
        return box
    def label(self,p,text):
        return tk.Label(p,text=self.t(text),bg=CARD,fg=TEXT,font=("Segoe UI",10),anchor="w")
    def card(self,p,title):
        f=tk.Frame(p,bg=CARD,highlightbackground=EDGE,highlightthickness=1,padx=14,pady=10)
        tk.Label(f,text=self.t(title),bg=CARD,fg=CYAN,font=("Segoe UI",11,"bold")).pack(anchor="w",pady=(0,7));return f
    def build(self):
        s=ttk.Style(self);s.theme_use("clam");s.configure("TCombobox",fieldbackground="#142935",foreground=TEXT,background="#142935",arrowcolor=CYAN);s.map("TCombobox",fieldbackground=[("readonly","#142935")],foreground=[("readonly",TEXT)]);s.configure("TProgressbar",background=CYAN,troughcolor="#203744")
        tk.Label(self,text="◈  Radiscale Pro   |   DESKTOP",bg=BG,fg=CYAN,font=("Segoe UI",25,"bold"),pady=14).pack(anchor="w",padx=20)
        langrow=tk.Frame(self,bg=BG);langrow.pack(fill="x",padx=22);tk.Label(langrow,text=self.t("Dil"),bg=BG,fg=TEXT).pack(side="left");self.langbox=ttk.Combobox(langrow,values=list(i18n.LANGS.values()),state="readonly",width=17);self.langbox.set(i18n.LANGS[self.lang]);self.langbox.pack(side="left",padx=8);self.langbox.bind("<<ComboboxSelected>>",self.change_lang)
        b=tk.Frame(self,bg=BG,padx=18);b.pack(fill="both",expand=True);b.columnconfigure(0,weight=1);b.columnconfigure(1,weight=1);b.rowconfigure(1,weight=1)
        f=self.card(b,"KAYNAK VİDEOLAR");f.grid(row=0,column=0,sticky="nsew",padx=5,pady=5)
        self.list=tk.Listbox(f,bg=BG,fg=TEXT,height=4);self.list.pack(fill="both",expand=True);self.list.bind("<<ListboxSelect>>",lambda e:self.preview(self.files[self.list.curselection()[0]]) if self.list.curselection() else None)
        tk.Button(f,text=self.t("Video seç +"),command=self.pick,bg=CYAN,fg=BG,pady=6,relief="flat").pack(fill="x")
        m=self.card(b,"İŞLEM PANELİ");m.grid(row=0,column=1,sticky="nsew",padx=5,pady=5)
        self.preview_label=tk.Label(m,text=self.t("Önizleme"),bg=BG,fg=TEXT);self.preview_label.pack(fill="x");self.gpu_info=tk.Label(m,text=getattr(self,"gpu_summary","GPU …"),bg=CARD,fg=CYAN,wraplength=360,justify="left");self.gpu_info.pack(fill="x")
        tk.Label(m,textvariable=self.status,bg=CARD,fg=CYAN,wraplength=360,justify="left").pack(fill="x",pady=10);ttk.Progressbar(m,variable=self.progress,maximum=100).pack(fill="x")
        c=self.card(b,"ÇIKTI AYARLARI");c.grid(row=1,column=0,sticky="nsew",padx=5,pady=5)
        for label,var,values in [("Çözünürlük",self.res,tuple(engine.SIZES)),("FPS",self.fps,("60","90","120")),("Codec",self.codec,("H.264","H.265")),("Renk profili",self.color,("Orijinal","OLED","AMOLED")),("Performans",self.mode,tuple(engine.PRESETS)),("Ses bitrate",self.audio_rate,("192k","256k","320k","copy")),("GPU motoru",self.backend,(gpu.GPU_AUTO,*gpu.BACKENDS,gpu.CPU)),("Dinamik aralık",self.hdr,("SDR","HDR10","HLG","Original stream"))]:
            r=tk.Frame(c,bg=CARD);r.pack(fill="x",pady=5);self.label(r,label).pack(side="left");self.combo(r,var,values)
        a=self.card(b,"GÖRÜNTÜ & SES");a.grid(row=1,column=1,sticky="nsew",padx=5,pady=5)
        self.label(a,"Video bitrate (15–1000 Mbps)").pack(anchor="w");tk.Entry(a,textvariable=self.rate,bg="#142935",fg=TEXT,insertbackground=TEXT).pack(fill="x")
        sl=ttk.Scale(a,from_=15,to=1000,command=lambda v:self.rate.set(str(round(float(v)))));sl.set(int(self.rate.get()) if self.rate.get().isdigit() else 15);sl.pack(fill="x")
        for label,var in [("Hareket interpolasyonu (kapalı: kare tekrarı)",self.motion),("Keskinleştirme",self.sharp),("Ses gürültüsü azaltma / normalizasyon",self.audio),("GPU ölçekleme",self.gpu_scale)]:
            tk.Checkbutton(a,text=self.t(label),variable=var,bg=CARD,fg=TEXT,activebackground=CARD,activeforeground=CYAN,selectcolor=BG,anchor="w").pack(fill="x",pady=4)
        tk.Label(a,text=self.t("CPU filtreleri kullanılabilir"),bg=CARD,fg=TEXT,wraplength=360,justify="left").pack(anchor="w");self.label(a,"Kayıt konumu").pack(anchor="w")
        tk.Entry(a,textvariable=self.output,bg=BG,fg=TEXT,insertbackground=TEXT).pack(fill="x");tk.Button(a,text=self.t("Klasör seç"),command=self.folder).pack(fill="x",pady=4)
        footer=tk.Frame(self,bg=BG,padx=20,pady=12);footer.pack(fill="x")
        self.startbtn=tk.Button(footer,text=self.t("▶ UPSCALE BAŞLAT"),bg=CYAN,fg=BG,relief="flat",font=("Segoe UI",13,"bold"),pady=9,command=self.start,state="disabled");self.startbtn.pack(side="left",fill="x",expand=True)
        tk.Button(footer,text=self.t("İptal"),command=self.cancel,bg=CARD,fg=TEXT,padx=20,pady=9).pack(side="right",padx=10)
    def check(self):
        try:
            engine.verify();self.q.put(("ready",self.t("FFmpeg ve FFprobe hazır")))
            usable=gpu.candidates("H.264",gpu.GPU_AUTO)
            self.q.put(("gpu_info",", ".join(usable) if usable else self.t("GPU bulunamadı; CPU seçilebilir.")))
        except Exception as e:self.q.put(("status",str(e)))
    def pick(self):
        if self.busy:return
        x=filedialog.askopenfilenames(filetypes=[(self.t("Videolar"),"*.mp4 *.mkv *.mov *.avi *.webm *.m4v"),(self.t("Tüm dosyalar"),"*.*")])
        if x:
            self.files=list(x);self.list.delete(0,"end")
            for f in x:self.list.insert("end",Path(f).name)
            self.preview(x[0])
    def preview(self,path):
        self.preview_id+=1;token=self.preview_id
        def work():
            try:
                p=subprocess.run([engine.tool("ffmpeg"),"-v","error","-ss","0.1","-i",path,"-frames:v","1","-vf","scale=320:180:force_original_aspect_ratio=decrease","-f","image2pipe","-vcodec","png","pipe:1"],capture_output=True,timeout=20,creationflags=engine.FLAGS,check=True)
                self.q.put(("preview",(token,base64.b64encode(p.stdout).decode("ascii"))))
            except Exception:pass
        threading.Thread(target=work,daemon=True).start()
    def folder(self):
        if self.busy:return
        x=filedialog.askdirectory()
        if x:self.output.set(x)
    def start(self):
        if self.busy or not self.ready:return
        if not self.files:messagebox.showinfo("Radiscale",self.t("Önce video seçin."));return
        try:
            opts=dict(res=self.res.get(),fps=int(self.fps.get()),rate=int(self.rate.get()),codec=self.codec.get(),color=self.color.get(),mode=self.mode.get(),audio_rate=self.audio_rate.get(),motion=self.motion.get(),sharp=self.sharp.get(),audio=self.audio.get(),hdr=self.hdr.get())
            engine.command("a","b",**opts)
            requested=self.backend.get();prefer_scale=self.gpu_scale.get()
            if opts["hdr"] not in ("SDR","Original stream") and requested!=gpu.CPU:raise ValueError("HDR10 / HLG experimental conversion requires CPU + H.265.")
            if opts["hdr"]=="Original stream" and not messagebox.askyesno("Radiscale",self.t("Original stream")+"\n"+self.t("Akış kopyalama: çözünürlük ve FPS değişmez.")):return
            if not self.output.get().strip():raise ValueError("Kayıt klasörü gerekli.")
            dest=Path(self.output.get());dest.mkdir(parents=True,exist_ok=True)
        except Exception as e:messagebox.showerror(self.t("Ayar hatası"),str(e));return
        self.busy=True;self.stop.clear();self.startbtn.configure(state="disabled");self.progress.set(0)
        threading.Thread(target=self.render,args=(list(self.files),dest,opts,requested,prefer_scale),daemon=True).start()
    def render(self,files,dest,opts,requested,prefer_scale):
        ok=0;errors=[]
        for n,src in enumerate(files,1):
            if self.stop.is_set():break
            partial=None
            try:
                dur,v=engine.probe(src)
                if self.stop.is_set():break
                name=Path(src).stem[:85]+("_original_" if opts["hdr"]=="Original stream" else "_"+opts["res"]+"_"+str(opts["fps"])+"FPS_")+datetime.now().strftime("%Y%m%d_%H%M%S_%f")
                ext=".mkv" if opts["hdr"]=="Original stream" else ".mp4"
                final=dest/(name+ext);partial=dest/(name+".partial"+ext)
                backends=[gpu.CPU] if opts["hdr"]=="Original stream" else gpu.candidates(opts["codec"],requested)
                if not backends:raise RuntimeError(self.t("GPU bulunamadı; CPU seçilebilir."))
                if self.stop.is_set():break
                if dur>0 and opts["hdr"]!="Original stream":
                    import shutil
                    if shutil.disk_usage(dest).free<dur*(opts["rate"]+1)*125000+64*1024*1024:raise OSError("Insufficient free disk space")
                plans=[]
                for backend in backends:
                    if backend!=gpu.CPU and prefer_scale and gpu.vulkan_available():plans.extend([(backend,True,True),(backend,True,False)])
                    if backend!=gpu.CPU:plans.append((backend,False,True))
                    plans.append((backend,False,False))
                diagnostics=[]
                for backend,scaling,decode in plans:
                    if self.stop.is_set():break
                    self.q.put(("status",f"{self.t('İşleniyor')} {n}/{len(files)}: {backend} | "+("Vulkan" if scaling else "CPU scale")+(" | D3D11VA" if decode else "")+(" | CPU motion" if opts["motion"] else "")))
                    try:
                        self.encode(src,partial,v,dur,opts,backend,scaling,decode,n,len(files))
                        break
                    except Exception as exc:
                        diagnostics.append(str(exc))
                        partial.unlink(missing_ok=True)
                else:raise RuntimeError("\n".join(diagnostics)[-1800:])
                if self.stop.is_set():break
                partial.replace(final);ok+=1;self.q.put(("progress",100*n/len(files)))
            except Exception as e:errors.append(Path(src).name+": "+str(e))
            finally:
                self.proc=None
                if partial is not None:
                    try:partial.unlink(missing_ok=True)
                    except OSError:pass
        self.q.put(("done",(self.t("İptal edildi.")+" " if self.stop.is_set() else "")+f"{ok}/{len(files)} "+self.t("video kaydedildi.")+"\n"+"\n".join(errors)))
    def encode(self,src,partial,v,dur,opts,backend,scaling,decode,n,total):
        with tempfile.TemporaryFile() as log:
            p=subprocess.Popen(engine.command(src,partial,index=int(v["index"]),video=v,backend=backend,gpu_scale=scaling,hw_decode=decode,**opts),stdout=subprocess.PIPE,stderr=log,text=True,encoding="utf-8",errors="replace",creationflags=engine.FLAGS);self.proc=p
            if self.stop.is_set():p.terminate()
            for line in p.stdout:
                if dur>0 and line.startswith("out_time_us="):
                    try:self.q.put(("progress",100*(n-1+max(0,min(.99,int(line.split("=")[1])/1e6/dur)))/total))
                    except ValueError:pass
            code=p.wait();self.proc=None
            if self.stop.is_set():return
            if code or not partial.is_file() or not partial.stat().st_size:
                log.seek(0);raise RuntimeError(log.read()[-1400:].decode("utf-8","replace") or "FFmpeg hatası")
    def cancel(self):
        self.stop.set();p=self.proc
        if p is not None and p.poll() is None:
            try:p.terminate()
            except OSError:pass
    def close(self):
        if self.busy:
            if messagebox.askyesno("Radiscale",self.t("İşlem iptal edilsin mi?")):self.closing=True;self.cancel()
        else:self.destroy()
    def poll(self):
        try:
            while True:
                k,v=self.q.get_nowait()
                if k=="gpu_info":
                    self.gpu_summary=v;self.gpu_info.configure(text=v)
                elif k=="preview":
                    token,data=v
                    if token==self.preview_id:
                        try:self.preview_image=tk.PhotoImage(data=data);self.preview_label.configure(image=self.preview_image,text="")
                        except tk.TclError:pass
                elif k=="progress":self.progress.set(v)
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
