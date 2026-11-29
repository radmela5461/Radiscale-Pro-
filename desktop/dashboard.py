import sys, tkinter as tk
from pathlib import Path

PALETTES={
    "amoled":("#000000","#101b24","#254353","#22deef","#ecf8fc","#9cb6c6","#00181c"),
    "oled":("#070e15","#101b24","#254353","#22deef","#ecf8fc","#9cb6c6","#00181c"),
    "light":("#edf5f8","#ffffff","#d0e0e8","#007d92","#0e2330","#4e6675","#ffffff"),
}
def palette(theme):
    if theme=="system":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as key:
                theme="light" if winreg.QueryValueEx(key,"AppsUseLightTheme")[0] else "oled"
        except (ImportError,OSError):theme="oled"
    return PALETTES.get(theme,PALETTES["amoled"])

def asset(name):
    return Path(getattr(sys,"_MEIPASS",Path(__file__).resolve().parent))/"assets"/name

class Card(tk.Frame):
    def __init__(self,parent,colors):
        bg,card,edge,*_=colors
        super().__init__(parent,bg=bg)
        self.canvas=tk.Canvas(self,bg=bg,bd=0,highlightthickness=0)
        self.canvas.place(x=0,y=0,relwidth=1,relheight=1)
        self.inner=tk.Frame(self,bg=card)
        self.inner.pack(fill="both",expand=True,padx=15,pady=13)
        self.canvas.bind("<Configure>",self.draw)
        self.colors=colors
    def draw(self,event):
        w,h=event.width-1,event.height-1;r=min(18,w/2,h/2)
        if r<=0:return
        self.canvas.delete("all")
        self.canvas.create_polygon(r,1,w-r,1,w,1,w,r,w,h-r,w,h,w-r,h,r,h,1,h,1,h-r,1,r,1,1,r,1,smooth=True,splinesteps=24,fill=self.colors[1],outline=self.colors[2],width=1)

class Ring(tk.Canvas):
    def __init__(self,parent,colors,label):
        self.colors=colors;self.label=label;self.value="—";self.fraction=0
        super().__init__(parent,bg=colors[1],width=100,height=112,bd=0,highlightthickness=0)
        self.bind("<Configure>",lambda e:self.draw())
    def set(self,value,fraction):
        self.value=str(value);self.fraction=max(0,min(1,fraction));self.draw()
    def draw(self):
        self.delete("all")
        w,h=self.winfo_width(),self.winfo_height()
        r=min(w*.38,h*.31);x=w/2;y=h*.4
        if r<3:return
        _,_,edge,accent,fg,muted,_=self.colors
        self.create_oval(x-r,y-r,x+r,y+r,outline=edge,width=5)
        if self.fraction>=.999:self.create_oval(x-r,y-r,x+r,y+r,outline=accent,width=5)
        elif self.fraction>0:self.create_arc(x-r,y-r,x+r,y+r,start=90,extent=-360*self.fraction,style="arc",outline=accent,width=5)
        self.create_text(x,y,text=self.value,fill=fg,font=("Segoe UI",17,"bold"))
        self.create_text(x,min(h-8,y+r+15),text=self.label,fill=muted,font=("Segoe UI",9))

class ChoiceBar(tk.Frame):
    def __init__(self,parent,colors,var,values,translate):
        super().__init__(parent,bg=colors[1])
        self.var=var;self.colors=colors;self.buttons={}
        if var.get() not in values:var.set(values[0])
        for i,value in enumerate(values):
            self.columnconfigure(i,weight=1,uniform="choice")
            b=tk.Button(self,text=translate(value),command=lambda v=value:var.set(v),bd=0,relief="flat",font=("Segoe UI",10),pady=9,takefocus=True)
            b.grid(row=0,column=i,sticky="ew",padx=2)
            self.buttons[value]=b
        self.trace=var.trace_add("write",lambda *args:self.refresh())
        self.bind("<Destroy>",self.cleanup)
        self.refresh()
    def cleanup(self,event):
        if event.widget is self:
            try:self.var.trace_remove("write",self.trace)
            except tk.TclError:pass
    def refresh(self):
        _,card,edge,accent,fg,_,active=self.colors
        for v,b in self.buttons.items():
            selected=v==self.var.get()
            b.configure(bg=accent if selected else card,fg=active if selected else fg,activebackground=accent,activeforeground=active,highlightbackground=edge,highlightcolor=accent,highlightthickness=1)
