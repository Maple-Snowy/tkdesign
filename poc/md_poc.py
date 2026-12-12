
import tkinter as tk
import tkinter.ttk as ttk
from PIL import Image, ImageDraw, ImageFilter
import os

C = {
 "primary":"#6750A4","on_primary":"#FFFFFF","primary_container":"#EADDFF",
 "on_primary_container":"#21005D","secondary_container":"#E8DEF8",
 "on_surface":"#1D1B20","on_surface_variant":"#49454F","surface":"#FEF7FF",
 "surface_variant":"#E7E0EC","surface_container":"#F3EDF7","outline":"#79747E",
 "outline_variant":"#CAC4D0","error":"#B3261E",
}
def hx(c): return tuple(int(c[i:i+2],16) for i in (1,3,5))

def make_button(w,h,r,fill,pressed=False,outline=None):
    img=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(img)
    box=[0,0,w-1,h-1]
    if fill: d.rounded_rectangle(box,radius=r,fill=hx(fill))
    if pressed and fill:
        ov=Image.new("RGBA",(w,h),(*hx(C["primary"]),int(255*0.18)))
        m=Image.new("L",(w,h),0); ImageDraw.Draw(m).rounded_rectangle(box,radius=r,fill=255)
        ov.putalpha(Image.composite(ov.getchannel("A"),Image.new("L",(w,h),0),m))
        img=Image.alpha_composite(img,ov)
    if outline: d.rounded_rectangle([1,1,w-2,h-2],radius=r,outline=hx(outline),width=2)
    return img

def make_card(w,h,r,fill,outline=None,level=1):
    pad=14; W,H=w+2*pad,h+2*pad; box=[pad,pad,w+pad,h+pad]
    ELEV={1:[(1,2,0),(1,3,1)], 2:[(1,2,0),(2,4,1),(2,6,2)], 3:[(1,3,0),(3,6,1),(4,10,2)]}[level]
    sh=Image.new("RGBA",(W,H),(0,0,0,0))
    for (dy,blur,spr) in ELEV:
        L=Image.new("RGBA",(W,H),(0,0,0,0))
        ImageDraw.Draw(L).rounded_rectangle([box[0]+spr,box[1]+dy+spr,box[2]+spr,box[3]+dy+spr],radius=r,fill=(30,15,45,70))
        sh=Image.alpha_composite(sh,L.filter(ImageFilter.GaussianBlur(blur)))
    body=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(body)
    d.rounded_rectangle(box,radius=r,fill=hx(fill))
    if outline: d.rounded_rectangle(box,radius=r,outline=hx(outline),width=1)
    return Image.alpha_composite(sh,body), pad

def make_switch(sel):
    W,H=52,32; img=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    if sel: d.rounded_rectangle([0,0,W-1,H-1],radius=16,fill=hx(C["primary"])); d.ellipse([W-24,4,W-4,28],fill=hx(C["on_primary"]))
    else:   d.rounded_rectangle([1,1,W-2,H-2],radius=15,fill=hx(C["surface_variant"]),outline=hx(C["outline"]),width=2); d.ellipse([10,10,24,24],fill=hx(C["outline"]))
    return img

def make_progress(w,frac):
    H=4; img=Image.new("RGBA",(w,H),(0,0,0,0)); d=ImageDraw.Draw(img)
    d.rounded_rectangle([0,0,w-1,H-1],radius=2,fill=hx(C["surface_variant"]))
    iw=max(4,int(w*frac)); d.rounded_rectangle([0,0,iw-1,H-1],radius=2,fill=hx(C["primary"]))
    return img

def make_checkbox(checked):
    S=28; img=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(img)
    if checked:
        d.rounded_rectangle([0,0,S-1,S-1],radius=2,fill=hx(C["primary"]))
        d.line([7,14,12,20],fill=hx(C["on_primary"]),width=3); d.line([12,20,21,8],fill=hx(C["on_primary"]),width=3)
    else: d.rounded_rectangle([1,1,S-2,S-2],radius=2,outline=hx(C["outline"]),width=2)
    return img

def make_radio(sel):
    S=24; img=Image.new("RGBA",(S,S),(0,0,0,0)); d=ImageDraw.Draw(img)
    d.ellipse([1,1,S-2,S-2],outline=hx(C["primary"] if sel else C["outline"]),width=2)
    if sel: d.ellipse([7,7,S-8,S-8],fill=hx(C["primary"]))
    return img

def make_textfield(w,h,focus=False):
    r=4; img=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(img)
    d.rounded_rectangle([0,0,w-1,h-1],radius=r,outline=hx(C["primary"] if focus else C["outline"]),width=2 if focus else 1)
    return img

def make_fab():
    S=56; pad=14; W,H=S+2*pad,S+2*pad
    ELEV=[(1,3,0),(3,6,1),(4,10,2)]
    sh=Image.new("RGBA",(W,H),(0,0,0,0))
    for (dy,blur,spr) in ELEV:
        L=Image.new("RGBA",(W,H),(0,0,0,0))
        ImageDraw.Draw(L).ellipse([pad+spr,pad+dy+spr,pad+S+spr,pad+S+dy+spr],fill=(30,15,45,85))
        sh=Image.alpha_composite(sh,L.filter(ImageFilter.GaussianBlur(blur)))
    body=Image.new("RGBA",(W,H),(0,0,0,0))
    ImageDraw.Draw(body).ellipse([pad,pad,pad+S,pad+S],fill=hx(C["primary"]))
    return Image.alpha_composite(sh,body), pad

def make_tab(w,h,active):
    img=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(img)
    if active:
        d.rounded_rectangle([0,0,w-1,h-1],radius=8,fill=hx(C["primary_container"]))
        d.rectangle([0,h-3,w-1,h-1],fill=hx(C["primary"]))
    return img

Wd,Hd=760,1010
root=tk.Tk(); root.title("Material 3 for ttk - PoC"); root.geometry("760x1240")
root.configure(bg=C["surface"])
canvas=tk.Canvas(root,width=Wd,height=Hd,bg=C["surface"],highlightthickness=0); canvas.pack()
os.makedirs("/tmp/poc",exist_ok=True); _n=[0]; IMGS=[]
def put(x,y,pil):
    _n[0]+=1; p=f"/tmp/poc/img{_n[0]:03d}.png"; pil.save(p)
    img=tk.PhotoImage(file=p); IMGS.append(img)
    canvas.create_image(x,y,anchor="nw",image=img); return img
def txt(x,y,s,size=14,color=C["on_surface"],weight="normal"):
    canvas.create_text(x,y,anchor="nw",text=s,font=("DejaVu Sans",-size,"bold" if weight=="bold" else "normal"),fill=color)
def label(x,y,s): txt(x,y,s,size=11,color=C["on_surface_variant"],weight="bold")

txt(40,34,"Material Design 3 for tkinter",size=26,color=C["on_surface"],weight="bold")
txt(40,78,"Feasibility PoC - Pillow pre-rendered backgrounds + tk vector text",size=13,color=C["on_surface_variant"])

label(40,130,"BUTTONS")
by=152
btns=[("Filled",C["primary"],C["on_primary"]),("Tonal",C["primary_container"],C["on_primary_container"]),
      ("Outlined",None,C["primary"]),("Text",None,C["primary"])]
bx=40
for name,fill,fg in btns:
    w=118; put(bx,by,make_button(w,40,20,fill,outline=C["outline"] if fill is None else None)); txt(bx+w//2,by+20,name,size=14,color=fg); bx+=w+22
by2=by+56
put(40,by2,make_button(118,40,20,C["primary"],pressed=True)); txt(99,by2+20,"Pressed (layer)",size=13,color=C["on_primary"])
put(180,by2,make_button(118,40,20,C["surface_variant"])); txt(239,by2+20,"Disabled",size=14,color="#938F99")

label(40,300,"CARD  (elevation 1, radius medium)")
cy=322; cardimg,pad=make_card(680,132,12,C["surface_container"]); put(40,cy,cardimg)
txt(40+pad+24,cy+pad+22,"Card title",size=18,color=C["on_surface"],weight="bold")
txt(40+pad+24,cy+pad+58,"Supporting text on surface-container with a\nsoft two-layer drop shadow rendered by Pillow.",size=13,color=C["on_surface_variant"])

label(40,500,"INPUTS")
ty=522
txt(40,ty-16,"Label",size=11,color=C["primary"],weight="bold")
put(40,ty,make_textfield(300,56)); txt(60,ty+28,"Outlined text field",size=13,color=C["on_surface_variant"])
put(420,ty,make_textfield(300,56,focus=True)); txt(440,ty+28,"Focused field",size=13,color=C["on_surface"])

label(40,612,"SWITCH / CHECK / RADIO")
sy=634
put(40,sy,make_switch(True)); txt(104,sy+8,"On",size=13,color=C["on_surface"])
put(190,sy,make_switch(False)); txt(254,sy+8,"Off",size=13,color=C["on_surface"])
put(360,sy,make_checkbox(True)); txt(400,sy+6,"Checked",size=13,color=C["on_surface"])
put(500,sy,make_checkbox(False)); txt(540,sy+6,"Unchecked",size=13,color=C["on_surface"])
put(640,sy+2,make_radio(True)); txt(672,sy+6,"On",size=13,color=C["on_surface"])

label(40,700,"LINEAR PROGRESS")
py=724; put(40,py,make_progress(400,0.6)); txt(460,py+2,"60%  (track + indicator)",size=12,color=C["on_surface_variant"])

label(40,770,"FAB  (elevation 3)")
fabimg,pad2=make_fab(); put(40,792,fabimg); canvas.create_text(40+pad2+28,792+pad2+28,text="+",font=("DejaVu Sans",-30,"bold"),fill=C["on_primary"])
label(200,770,"TABS")
tw=150; tx=200
for i,name in enumerate(["Overview","Details","More"]):
    put(tx,804,make_tab(tw,44,i==0)); txt(tx+tw//2,804+18,name,size=14,color=(C["on_primary_container"] if i==0 else C["on_surface_variant"])); tx+=tw+8

ttk_frame=ttk.Frame(root); ttk_frame.pack(fill="x",side="bottom",pady=(6,14))
style=ttk.Style(); style.theme_use("clam")
FAM="DejaVu Sans"
style.configure("TButton",background=C["primary"],foreground=C["on_primary"],borderwidth=0,padding=(12,8),font=(FAM,9,"bold"))
style.map("TButton",background=[("active",C["primary"]),("pressed",C["on_primary_container"])])
style.configure("TProgressbar",troughcolor=C["surface_variant"],background=C["primary"],lightcolor=C["primary"],darkcolor=C["primary"],borderwidth=0)
style.configure("TCombobox",fieldbackground=C["surface"],background=C["surface"],foreground=C["on_surface"],arrowcolor=C["primary"],bordercolor=C["outline"],padding=6)
style.configure("TNotebook",background=C["surface"],borderwidth=0)
style.configure("TNotebook.Tab",background=C["surface_variant"],foreground=C["on_surface"],padding=(14,6))
style.map("TNotebook.Tab",background=[("selected",C["primary_container"])])
ttk.Label(ttk_frame,text="Real ttk widgets re-skinned (clam):",foreground=C["on_surface_variant"],background=C["surface"],font=(FAM,9)).pack(anchor="w",padx=14)
row=ttk.Frame(ttk_frame); row.pack(fill="x",padx=14,pady=(4,0))
ttk.Button(row,text="Filled",style="TButton").pack(side="left",padx=(0,10))
ttk.Progressbar(row,length=180,style="TProgressbar",value=60).pack(side="left",padx=10)
ttk.Combobox(row,width=18,style="TCombobox",values=["Option A","Option B"]).pack(side="left")
nb=ttk.Notebook(ttk_frame,style="TNotebook"); nb.pack(fill="x",padx=14,pady=(8,0))
for t in ["Tab 1","Tab 2"]:
    f=ttk.Frame(nb); nb.add(f,text=t); ttk.Label(f,text="content",background=C["surface"],foreground=C["on_surface"]).pack(pady=10)

import subprocess
root.update_idletasks(); root.update(); root.update_idletasks()
subprocess.run(["import","-window","root","/tmp/md_poc.png"],check=True)
print("saved /tmp/md_poc.png")
