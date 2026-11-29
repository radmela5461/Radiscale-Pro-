import os,queue,subprocess,sys,tempfile,threading,tkinter as tk
from tkinter import ttk,filedialog,messagebox
from pathlib import Path
from datetime import datetime
import engine, gpu, i18n, settings, dashboard
import base64

BG="#060d13"; CARD="#101e28"; TEXT="#e9f7fc"; CYAN="#24deec"; EDGE="#284857"

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Radiscale Pro Desktop v"+engine.VERSION);self.geometry("1080x840");self.minsize(740,540);self.configure(bg=BG)
        self.files=[];self.q=queue.Queue();self.stop=threading.Event();self.proc=None;self.busy=False;self.ready=False;self.closing=False
        self.output=tk.StringVar(value=str(Path.home()/"Videos"/"radiscale"));self.res=tk.StringVar(value="1080P");self.fps=tk.StringVar(value="60");self.rate=tk.StringVar(value="15");self.codec=tk.StringVar(value="H.264");self.color=tk.StringVar(value="Orijinal");self.mode=tk.StringVar(value="Otomatik");self.audio_rate=tk.StringVar(value="320k")
        self.motion=tk.BooleanVar(value=False);self.sharp=tk.BooleanVar(value=False);self.audio=tk.BooleanVar(value=False)
        self.backend=tk.StringVar(value=gpu.GPU_AUTO);self.hdr=tk.StringVar(value="SDR");self.gpu_scale=tk.BooleanVar(value=True);self.cpu_fallback=tk.BooleanVar(value=False);self.lang="tr";self.preview_id=0;self.preview_image=None
        self.saved_vars={k:getattr(self,k) for k in ("output","res","fps","rate","codec","color","mode","audio_rate","motion","sharp","audio","backend","hdr","gpu_scale","cpu_fallback")}
        saved=settings.load();self.theme=saved.get("theme","amoled");self.lang=saved.get("lang","tr") if saved.get("lang","tr") in i18n.LANGS else "tr"
        for k,v in self.saved_vars.items():
            if k in saved:
                try:v.set(saved[k])
                except tk.TclError:pass
        # Reset old CPU recovery preferences once when upgrading to the GPU-first engine.
        if saved.get("gpu_policy")!=2:
            self.backend.set(gpu.GPU_AUTO);self.gpu_scale.set(True);self.cpu_fallback.set(False)
        for v in self.saved_vars.values():v.trace_add("write",lambda *args:self.save_settings())
        self.save_settings()
        self.status=tk.StringVar(value=self.t("Motor kontrol ediliyor…"));self.progress=tk.DoubleVar(value=0)
        self.build();self.protocol("WM_DELETE_WINDOW",self.close);self.after(100,self.poll)
        threading.Thread(target=self.check,daemon=True).start()
        self.telemetry_stop=threading.Event()
        threading.Thread(target=self.telemetry,daemon=True).start()
    def t(self,key):return i18n.tr(self.lang,key)
    def save_settings(self):settings.save({"gpu_policy":2,"theme":self.theme,"lang":self.lang,**{k:v.get() for k,v in self.saved_vars.items()}})
    def change_lang(self,event=None):
        self.lang=next(k for k,v in i18n.LANGS.items() if v==self.langbox.get());self.save_settings()
        self.rebuild()
    def change_theme(self,event=None):
        self.theme=self.themebox.get();self.save_settings();self.rebuild()
    def rebuild(self):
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
        outer=dashboard.Card(p,self.colors);f=outer.inner
        tk.Label(f,text=self.t(title),bg=CARD,fg=CYAN,font=("Segoe UI",11,"bold")).pack(anchor="w",pady=(0,7));return outer,f
    def build(self):
        global BG,CARD,EDGE,CYAN,TEXT,MUTED,ACTIVE
        self.colors=dashboard.palette(self.theme)
        BG,CARD,EDGE,CYAN,TEXT,MUTED,ACTIVE=self.colors
        self.configure(bg=BG)
        s=ttk.Style(self);s.theme_use("clam")
        s.configure("TCombobox",fieldbackground=CARD,foreground=TEXT,background=EDGE,arrowcolor=CYAN)
        s.map("TCombobox",fieldbackground=[("readonly",CARD)],foreground=[("readonly",TEXT)])
        s.configure("TProgressbar",background=CYAN,troughcolor=EDGE)
        s.configure("Horizontal.TScale",background=CYAN,troughcolor=EDGE)
        header=tk.Frame(self,bg=BG,padx=18,pady=12);header.pack(fill="x")
        try:
            self.logo_full=tk.PhotoImage(file=str(dashboard.asset("radiscale_logo.png")))
            self.logo=self.logo_full.subsample(2,2)
            self.iconphoto(True,self.logo_full)
            if os.name=="nt":self.iconbitmap(str(dashboard.asset("radiscale.ico")))
            tk.Label(header,image=self.logo,bg=BG).pack(side="left",padx=(0,10))
        except tk.TclError:pass
        title=tk.Frame(header,bg=BG);title.pack(side="left")
        tk.Label(title,text="Radiscale Pro",bg=BG,fg=TEXT,font=("Segoe UI",25,"bold")).pack(anchor="w")
        tk.Label(title,text="UNIVERSAL EDITION · DESKTOP · v"+engine.VERSION,bg=BG,fg=CYAN,font=("Segoe UI",9)).pack(anchor="w")
        tools=tk.Frame(header,bg=BG);tools.pack(side="right")
        tk.Label(tools,text=self.t("Dil"),bg=BG,fg=MUTED).grid(row=0,column=0,padx=4)
        self.langbox=ttk.Combobox(tools,values=list(i18n.LANGS.values()),state="readonly",width=14);self.langbox.set(i18n.LANGS[self.lang]);self.langbox.grid(row=0,column=1,pady=2);self.langbox.bind("<<ComboboxSelected>>",self.change_lang)
        tk.Label(tools,text=self.t("Tema"),bg=BG,fg=MUTED).grid(row=1,column=0,padx=4)
        self.themebox=ttk.Combobox(tools,values=("amoled","oled","light","system"),state="readonly",width=14);self.themebox.set(self.theme);self.themebox.grid(row=1,column=1,pady=2);self.themebox.bind("<<ComboboxSelected>>",self.change_theme)
        footer=tk.Frame(self,bg=BG,padx=20,pady=10);footer.pack(side="bottom",fill="x")
        self.startbtn=tk.Button(footer,text=self.t("▶ UPSCALE BAŞLAT"),bg=CYAN,fg=ACTIVE,relief="flat",font=("Segoe UI",13,"bold"),pady=10,command=self.start,state="disabled");self.startbtn.pack(side="left",fill="x",expand=True)
        tk.Button(footer,text=self.t("İptal"),command=self.cancel,bg=CARD,fg=TEXT,relief="flat",padx=20,pady=10).pack(side="right",padx=10)
        viewport=tk.Frame(self,bg=BG);viewport.pack(fill="both",expand=True)
        canvas=tk.Canvas(viewport,bg=BG,highlightthickness=0);scroll=ttk.Scrollbar(viewport,orient="vertical",command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set);scroll.pack(side="right",fill="y");canvas.pack(side="left",fill="both",expand=True)
        b=tk.Frame(canvas,bg=BG,padx=14);window=canvas.create_window(0,0,window=b,anchor="nw")
        b.bind("<Configure>",lambda e:canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>",lambda e:canvas.itemconfigure(window,width=e.width))
        self.scroll_canvas=canvas;self.wheel_remainder=0
        b.columnconfigure(0,weight=1,uniform="column");b.columnconfigure(1,weight=1,uniform="column")
        def section(title,row,col):
            outer,inner=self.card(b,title);outer.grid(row=row,column=col,sticky="nsew",padx=5,pady=5);return inner
        f=section("KAYNAK VİDEOLAR",0,0)
        self.preview_label=tk.Label(f,text=self.t("Önizleme"),bg=BG,fg=MUTED,height=2);self.preview_label.pack(fill="x")
        self.list=tk.Listbox(f,bg=BG,fg=TEXT,height=3,selectbackground=CYAN,selectforeground=ACTIVE,relief="flat");self.list.pack(fill="x",pady=5)
        self.list.bind("<<ListboxSelect>>",lambda e:self.preview(self.files[self.list.curselection()[0]]) if self.list.curselection() else None)
        tk.Button(f,text=self.t("Video seç +"),command=self.pick,bg=CYAN,fg=ACTIVE,pady=9,relief="flat").pack(fill="x")
        m=section("İŞLEM PANELİ",0,1)
        self.gpu_info=tk.Label(m,text=getattr(self,"gpu_summary","GPU …"),bg=CARD,fg=CYAN,wraplength=310,justify="left");self.gpu_info.pack(fill="x")
        self.gpu_stats_label=tk.Label(m,text=getattr(self,"gpu_stats",""),bg=CARD,fg=MUTED,wraplength=380,justify="left");self.gpu_stats_label.pack(fill="x")
        rings=tk.Frame(m,bg=CARD);rings.pack(fill="x",pady=5)
        self.rings=[dashboard.Ring(rings,self.colors,label) for label in ("FPS","Mbps","%")]
        for ring in self.rings:ring.pack(side="left",fill="x",expand=True)
        tk.Label(m,textvariable=self.status,bg=CARD,fg=TEXT,wraplength=310,justify="left").pack(fill="x",pady=6)
        ttk.Progressbar(m,variable=self.progress,maximum=100).pack(fill="x")
        c=section("ÇIKTI AYARLARI",1,0)
        self.choicebars={}
        for label,var,values in [("Çözünürlük",self.res,tuple(engine.SIZES)),("FPS",self.fps,("60","90","120")),("Codec",self.codec,("H.264","H.265")),("Renk profili",self.color,("Orijinal","OLED","AMOLED")),("Ses bitrate",self.audio_rate,("192k","256k","320k","copy"))]:
            self.label(c,label).pack(anchor="w",pady=(5,1))
            bar=dashboard.ChoiceBar(c,self.colors,var,values,self.t);bar.pack(fill="x");self.choicebars[label]=bar
        self.label(c,"Dinamik aralık").pack(anchor="w",pady=(8,2));r=tk.Frame(c,bg=CARD);r.pack(fill="x");self.combo(r,self.hdr,("SDR","HDR10","HLG","Original stream"))
        a=section("GÖRÜNTÜ & SES",1,1)
        self.label(a,"Video bitrate (15–1000 Mbps)").pack(anchor="w")
        tk.Entry(a,textvariable=self.rate,bg=BG,fg=TEXT,insertbackground=TEXT,relief="flat",font=("Segoe UI",13)).pack(fill="x",pady=5)
        sl=ttk.Scale(a,from_=15,to=1000,command=lambda v:self.rate.set(str(round(float(v)))))
        try:sl.set(max(15,min(1000,int(self.rate.get()))))
        except ValueError:sl.set(15)
        sl.pack(fill="x")
        for label,var in [("Hareket interpolasyonu (kapalı: kare tekrarı)",self.motion),("Keskinleştirme",self.sharp),("Ses gürültüsü azaltma / normalizasyon",self.audio),("GPU ölçekleme",self.gpu_scale),("GPU başarısızsa CPU kullan",self.cpu_fallback)]:
            tk.Checkbutton(a,text=self.t(label),variable=var,bg=CARD,fg=TEXT,activebackground=CARD,activeforeground=CYAN,selectcolor=BG,anchor="w",wraplength=310,justify="left").pack(fill="x",pady=5)
        self.label(a,"GPU motoru").pack(anchor="w");r=tk.Frame(a,bg=CARD);r.pack(fill="x");self.combo(r,self.backend,(gpu.GPU_AUTO,*gpu.BACKENDS,gpu.CPU))
        self.label(a,"Performans").pack(anchor="w",pady=(8,2));r=tk.Frame(a,bg=CARD);r.pack(fill="x");self.combo(r,self.mode,tuple(engine.PRESETS))
        tk.Label(a,text=self.t("CPU filtreleri kullanılabilir"),bg=CARD,fg=MUTED,wraplength=310,justify="left").pack(anchor="w",pady=6)
        out=section("Kayıt konumu",2,0)
        tk.Entry(out,textvariable=self.output,bg=BG,fg=TEXT,insertbackground=TEXT,relief="flat").pack(fill="x",pady=3)
        tk.Button(out,text=self.t("Klasör seç"),command=self.folder,bg=CARD,fg=TEXT,relief="flat",pady=8).pack(fill="x")
        self.bind_scroll_tree(viewport)
        self.refresh_rings()
    def bind_scroll_tree(self,root):
        # A Canvas-only binding does not receive events from nested labels/buttons.
        tag="RadiscaleScroll"
        self.bind_class(tag,"<MouseWheel>",self.scroll_wheel)
        self.bind_class(tag,"<Button-4>",self.scroll_wheel)
        self.bind_class(tag,"<Button-5>",self.scroll_wheel)
        def walk(w):
            tags=w.bindtags()
            if tag not in tags:w.bindtags((tag,*tags))
            for child in w.winfo_children():walk(child)
        walk(root)
    def scroll_wheel(self,event):
        if getattr(event,"num",None)==4:steps=-1
        elif getattr(event,"num",None)==5:steps=1
        else:
            self.wheel_remainder+=getattr(event,"delta",0)
            steps=-int(self.wheel_remainder/120)
            self.wheel_remainder+=steps*120
        if steps:self.scroll_canvas.yview_scroll(steps,"units")
        return "break"
    def refresh_rings(self):
        try:f=int(self.fps.get())
        except ValueError:f=0
        try:r=int(self.rate.get())
        except ValueError:r=0
        p=self.progress.get()
        for ring,value,fraction in zip(self.rings,(f,r,str(round(p))+"%"),(f/120,r/1000,p/100)):ring.set(value,fraction)
    def check(self):
        try:
            engine.verify();self.q.put(("ready",self.t("FFmpeg ve FFprobe hazır")))
            usable=gpu.candidates("H.264",gpu.GPU_AUTO)
            self.q.put(("gpu_info",", ".join(usable) if usable else self.t("GPU bulunamadı; CPU seçilebilir.")))
        except Exception as e:self.q.put(("status",str(e)))
    def telemetry(self):
        while not self.telemetry_stop.is_set():
            if self.busy:
                info=gpu.describe_stats(gpu.nvidia_stats())
                if info:self.q.put(("gpu_stats",info))
            self.telemetry_stop.wait(2)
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
            requested=self.backend.get();prefer_scale=self.gpu_scale.get();allow_cpu=self.cpu_fallback.get()
            if opts["hdr"] not in ("SDR","Original stream") and requested!=gpu.CPU:raise ValueError("HDR10 / HLG experimental conversion requires CPU + H.265.")
            if opts["hdr"]=="Original stream" and not messagebox.askyesno("Radiscale",self.t("Original stream")+"\n"+self.t("Akış kopyalama: çözünürlük ve FPS değişmez.")):return
            if not self.output.get().strip():raise ValueError("Kayıt klasörü gerekli.")
            dest=Path(self.output.get());dest.mkdir(parents=True,exist_ok=True)
        except Exception as e:messagebox.showerror(self.t("Ayar hatası"),str(e));return
        self.busy=True;self.stop.clear();self.startbtn.configure(state="disabled");self.progress.set(0)
        threading.Thread(target=self.render,args=(list(self.files),dest,opts,requested,prefer_scale,allow_cpu),daemon=True).start()
    def render(self,files,dest,opts,requested,prefer_scale,allow_cpu=False):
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
                self.q.put(("status",self.t("GPU çıktı ayarları sınanıyor…")))
                backends=[gpu.CPU] if opts["hdr"]=="Original stream" else gpu.target_candidates(opts["codec"],requested,v,opts["res"],opts["fps"],opts["rate"],opts["mode"],self.stop.is_set)
                if not backends and not allow_cpu and not self.stop.is_set():
                    raise RuntimeError(self.t("GPU seçilen çıktı ayarlarını desteklemiyor.")+" "+f"{opts['codec']} · {opts['res']} · {opts['fps']} FPS · {opts['rate']} Mbps. "+self.t("Başka GPU/codec seçin veya CPU seçeneğini etkinleştirin."))
                if self.stop.is_set():break
                if dur>0 and opts["hdr"]!="Original stream":
                    import shutil
                    if shutil.disk_usage(dest).free<dur*(opts["rate"]+1)*125000+64*1024*1024:raise OSError("Insufficient free disk space")
                plans=gpu.job_plans(backends,prefer_scale,allow_cpu,v,opts)
                diagnostics=[]
                for backend,scaling,decode in plans:
                    if self.stop.is_set():break
                    self.q.put(("progress",100*(n-1)/len(files)))
                    self.q.put(("status",f"{self.t('İşleniyor')} {n}/{len(files)}: {backend} | "+("CUDA scale" if scaling=="cuda" else "Vulkan" if scaling else "CPU scale")+(" | NVDEC" if decode=="cuda" else " | D3D11VA" if decode else " | CPU decode")+(" | CPU motion" if opts["motion"] else "")+(" | CPU filters" if opts["sharp"] or opts["color"]!="Orijinal" else "")))
                    try:
                        self.encode(src,partial,v,dur,opts,backend,scaling,decode,n,len(files))
                        break
                    except Exception as exc:
                        diagnostics.append(backend+": "+str(exc))
                        partial.unlink(missing_ok=True)
                else:raise RuntimeError(self.t("Kodlama başarısız. Başka GPU/codec veya CPU deneyin.")+"\n"+"\n".join(diagnostics)[-1000:])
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
        else:self.telemetry_stop.set();self.destroy()
    def poll(self):
        try:
            while True:
                k,v=self.q.get_nowait()
                if k=="gpu_stats":
                    self.gpu_stats=v;self.gpu_stats_label.configure(text=v)
                elif k=="gpu_info":
                    self.gpu_summary=v;self.gpu_info.configure(text=v)
                elif k=="preview":
                    token,data=v
                    if token==self.preview_id:
                        try:self.preview_image=tk.PhotoImage(data=data);self.preview_label.configure(image=self.preview_image,text="",height=0)
                        except tk.TclError:pass
                elif k=="progress":self.progress.set(v)
                elif k=="ready":self.ready=True;self.status.set(v);self.startbtn.configure(state="normal")
                elif k=="done":
                    self.busy=False;self.status.set(v[:220]);self.startbtn.configure(state="normal")
                    if self.closing:self.telemetry_stop.set();self.destroy();return
                    (messagebox.showwarning if not v.startswith("1/1") and "\n" in v and v.split("\n",1)[1].strip() else messagebox.showinfo)("Radiscale",v)
                else:self.status.set(v)
        except queue.Empty:pass
        self.refresh_rings()
        self.after(100,self.poll)

if __name__=="__main__":
    if "--self-test" in sys.argv:engine.verify();sys.exit(0)
    App().mainloop()
