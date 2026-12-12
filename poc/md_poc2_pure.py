
import tkinter as tk
import tkinter.ttk as ttk

# ---------- MD3 tokens ----------
C = {
 "primary":"#6750A4","on_primary":"#FFFFFF","primary_container":"#EADDFF",
 "on_primary_container":"#21005D","surface":"#FEF7FF","on_surface":"#1D1B20",
 "on_surface_variant":"#49454F","surface_variant":"#E7E0EC","surface_container":"#F3EDF7",
 "outline":"#79747E","outline_variant":"#CAC4D0","error":"#B3261E","shadow":"#24173A",
}
def hx(h): return tuple(int(h[i:i+2],16) for i in (1,3,5))
def lerp(a,b,t): return tuple(int(x+(y-x)*t) for x,y in zip(a,b))
def tohex(r): return "#%02x%02x%02x" % r
FAM="DejaVu Sans"

def round_rect(c, x1,y1,x2,y2, r, fill=None, outline=None, width=1):
    r = min(r, (x2-x1)/2, (y2-y1)/2)
    if fill:
        c.create_arc(x1,y1,x1+2*r,y1+2*r, start=90,extent=90, style="pieslice", fill=fill, outline="")
        c.create_arc(x2-2*r,y1,x2,y1+2*r, start=0,extent=90, style="pieslice", fill=fill, outline="")
        c.create_arc(x2-2*r,y2-2*r,x2,y2, start=270,extent=90, style="pieslice", fill=fill, outline="")
        c.create_arc(x1,y2-2*r,x1+2*r,y2, start=180,extent=90, style="pieslice", fill=fill, outline="")
        c.create_rectangle(x1+r,y1,x2-r,y2, fill=fill, outline="")
        c.create_rectangle(x1,y1+r,x2,y2-r, fill=fill, outline="")
    if outline:
        c.create_arc(x1,y1,x1+2*r,y1+2*r, start=90,extent=90, style="arc", outline=outline, width=width)
        c.create_arc(x2-2*r,y1,x2,y1+2*r, start=0,extent=90, style="arc", outline=outline, width=width)
        c.create_arc(x2-2*r,y2-2*r,x2,y2, start=270,extent=90, style="arc", outline=outline, width=width)
        c.create_arc(x1,y2-2*r,x1+2*r,y2, start=180,extent=90, style="arc", outline=outline, width=width)
        c.create_line(x1+r,y1,x2-r,y1, fill=outline, width=width)
        c.create_line(x1+r,y2,x2-r,y2, fill=outline, width=width)
        c.create_line(x1,y1+r,x1,y2-r, fill=outline, width=width)
        c.create_line(x2,y1+r,x2,y2-r, fill=outline, width=width)

def soft_shadow(c, x1,y1,x2,y2, r, spread=10, dy=3, peak=0.16):
    bg=hx(C["surface"]); sh=hx(C["shadow"])
    for i in range(spread,0,-1):
        t = peak * ((i-0.5)/spread) ** 1.4
        col = tohex(lerp(bg, sh, t))
        round_rect(c, x1-i, y1+dy-i, x2+i, y2+i, r+i, fill=col)

def txt(c,x,y,s,size=14,color=C["on_surface"],weight="normal",anchor="center"):
    c.create_text(x,y,anchor=anchor,text=s,font=(FAM,-size,"bold" if weight=="bold" else "normal"),fill=color)
def label(c,x,y,s): txt(c,x,y,s,size=11,color=C["on_surface_variant"],weight="bold",anchor="nw")

Wd,Hd=760,1010
root=tk.Tk(); root.title("Material 3 for tkinter - pure Canvas (no 3rd-party)"); root.geometry("760x1240")
root.configure(bg=C["surface"])
c=tk.Canvas(root,width=Wd,height=1010,bg=C["surface"],highlightthickness=0); c.pack()

txt(c,40,52,"Material Design 3 for tkinter",size=26,weight="bold",anchor="nw")
txt(c,40,92,"Pure stdlib Canvas - no Pillow, no third-party. Rounded corners via arc, shadow via layered lerp.",size=13,color=C["on_surface_variant"],anchor="nw")

# ---- Buttons ----
label(c,40,132,"BUTTONS")
def button(x,y,w,h,word,fill,fg,outline=None,layer=False):
    if layer and fill:
        fill=tohex(lerp(hx(fill),hx(C["primary"]),0.18))
    round_rect(c,x,y,x+w,y+h,h/2,fill=fill,outline=outline,width=2)
    txt(c,x+w/2,y+h/2,word,size=14,color=fg)
by=152
button(40,by,118,40,"Filled",C["primary"],C["on_primary"])
button(180,by,118,40,"Tonal",C["primary_container"],C["on_primary_container"])
button(320,by,118,40,"Outlined",None,C["primary"],outline=C["outline"])
button(460,by,118,40,"Text",None,C["primary"])
button(40,by+56,118,40,"Pressed",C["primary"],C["on_primary"],layer=True)
round_rect(c,180,by+56,298,by+96,20,fill=C["surface_variant"]); txt(c,239,by+76,"Disabled",size=14,color="#938F99")

# ---- Card ----
label(c,40,300,"CARD  (elevation 1 - layered soft shadow)")
soft_shadow(c,54,336,734,468,12); round_rect(c,54,336,734,468,12,fill=C["surface_container"])
txt(c,78,368,"Card title",size=18,weight="bold",anchor="nw")
txt(c,78,404,"Supporting text on surface-container, with a soft\nelevation shadow drawn by layered rounded rects.",size=13,color=C["on_surface_variant"],anchor="nw")

# ---- Inputs ----
label(c,40,500,"INPUTS")
txt(c,40,506,"Label",size=11,color=C["primary"],weight="bold",anchor="nw")
round_rect(c,40,522,340,578,4,outline=C["outline"],width=1); txt(c,60,550,"Outlined text field",size=13,color=C["on_surface_variant"],anchor="nw")
round_rect(c,420,522,720,578,4,outline=C["primary"],width=2); txt(c,440,550,"Focused field",size=13,anchor="nw")

# ---- Switch / Check / Radio ----
label(c,40,612,"SWITCH / CHECK / RADIO")
sy=634
def switch(x,y,sel):
    if sel: round_rect(c,x,y,x+52,y+32,16,fill=C["primary"]); c.create_oval(x+52-24,y+4,x+52-4,y+28,fill=C["on_primary"])
    else:   round_rect(c,x,y,x+52,y+32,16,fill=C["surface_variant"],outline=C["outline"],width=2); c.create_oval(x+10,y+10,x+24,y+24,fill=C["outline"])
switch(40,sy,True); txt(c,110,sy+16,"On",anchor="nw")
switch(190,sy,False); txt(c,260,sy+16,"Off",anchor="nw")
def checkbox(x,y,checked):
    if checked: round_rect(c,x,y,x+28,y+28,2,fill=C["primary"]); c.create_line(x+7,y+14,x+12,y+20,fill=C["on_primary"],width=3); c.create_line(x+12,y+20,x+21,y+8,fill=C["on_primary"],width=3)
    else: round_rect(c,x,y,x+28,y+28,2,outline=C["outline"],width=2)
checkbox(360,sy,True); txt(c,400,sy+14,"Checked",anchor="nw")
checkbox(500,sy,False); txt(c,540,sy+14,"Unchecked",anchor="nw")
def radio(x,y,sel):
    c.create_oval(x,y,x+24,y+24,outline=(C["primary"] if sel else C["outline"]),width=2)
    if sel: c.create_oval(x+7,y+7,x+17,y+17,fill=C["primary"])
radio(640,sy+2,True); txt(c,672,sy+14,"On",anchor="nw")

# ---- Progress ----
label(c,40,700,"LINEAR PROGRESS")
round_rect(c,40,724,440,728,2,fill=C["surface_variant"]); round_rect(c,40,724,280,728,2,fill=C["primary"])
txt(c,460,726,"60%  (track + indicator)",size=12,color=C["on_surface_variant"],anchor="nw")

# ---- FAB ----
label(c,40,770,"FAB  (elevation 3)")
soft_shadow(c,54,806,110,862,28,spread=12,dy=4,peak=0.22); c.create_oval(54,806,110,862,fill=C["primary"])
txt(c,82,834,"+",size=30,weight="bold",color=C["on_primary"])
label(c,200,770,"TABS")
tw=150
for i,name in enumerate(["Overview","Details","More"]):
    tx=200+i*(tw+8)
    if i==0: round_rect(c,tx,806,tx+tw,850,8,fill=C["primary_container"]); c.create_line(tx,847,tx+tw,847,fill=C["primary"],width=3)
    txt(c,tx+tw/2,828,name,size=14,color=(C["on_primary_container"] if i==0 else C["on_surface_variant"]))

# ---- real ttk re-skin (clam) ----
tf=tk.Tk() if False else None
frame=ttk.Frame(root); frame.pack(fill="x",side="bottom",pady=(6,14))
st=ttk.Style(); st.theme_use("clam")
st.configure("TButton",background=C["primary"],foreground=C["on_primary"],borderwidth=0,padding=(12,8),font=(FAM,9,"bold"))
st.map("TButton",background=[("active",C["primary"]),("pressed",C["on_primary_container"])])
st.configure("TProgressbar",troughcolor=C["surface_variant"],background=C["primary"],lightcolor=C["primary"],darkcolor=C["primary"],borderwidth=0)
st.configure("TCombobox",fieldbackground=C["surface"],background=C["surface"],foreground=C["on_surface"],arrowcolor=C["primary"],bordercolor=C["outline"],padding=6)
st.configure("TNotebook",background=C["surface"],borderwidth=0)
st.configure("TNotebook.Tab",background=C["surface_variant"],foreground=C["on_surface"],padding=(14,6))
st.map("TNotebook.Tab",background=[("selected",C["primary_container"])])
ttk.Label(frame,text="Real ttk widgets re-skinned (clam) - rectangular, no rounded corners:",foreground=C["on_surface_variant"],background=C["surface"],font=(FAM,9)).pack(anchor="w",padx=14)
row=ttk.Frame(frame); row.pack(fill="x",padx=14,pady=(4,0))
ttk.Button(row,text="Filled",style="TButton").pack(side="left",padx=(0,10))
ttk.Progressbar(row,length=180,style="TProgressbar",value=60).pack(side="left",padx=10)
ttk.Combobox(row,width=18,style="TCombobox",values=["Option A","Option B"]).pack(side="left")
nb=ttk.Notebook(frame,style="TNotebook"); nb.pack(fill="x",padx=14,pady=(8,0))
for t in ["Tab 1","Tab 2"]:
    f=ttk.Frame(nb); nb.add(f,text=t); ttk.Label(f,text="content",background=C["surface"],foreground=C["on_surface"]).pack(pady=10)

import subprocess
root.update_idletasks(); root.update(); root.update_idletasks()
subprocess.run(["import","-window","root","/tmp/md_poc2.png"],check=True)
print("saved /tmp/md_poc2.png  (deps: tkinter only)")
