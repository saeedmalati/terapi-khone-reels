
import os,sys,math,subprocess,wave,numpy as np,importlib.util
from PIL import Image,ImageDraw,ImageFont,ImageChops
spec=importlib.util.spec_from_file_location("G","/home/user/gdk/render.py");G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
B="/home/user/gdk/"; NW,NH,FPS,DUR=1080,1920,30,88; RW,RH=720,1280; K=RW/NW
FD=G.FD
def font(w,s):
    p=FD+w+".ttf"
    if not os.path.exists(p): p=FD+"Black.ttf"
    return ImageFont.truetype(p,int(s),layout_engine=ImageFont.Layout.RAQM)
GOLD=(232,190,92);GOLD2=(150,100,30);WH=(255,255,255);DK=(20,14,6)
def clamp(x): return max(0.0,min(1.0,x))
def eob(x):
    c1=1.70158;c3=c1+1;return 1+c3*(x-1)**3+c1*(x-1)**2
def pop(t,t0,dur=0.45):
    if t<t0: return (0.0,0.0)
    x=clamp((t-t0)/dur); return (max(0.0,eob(x)),min(1.0,x*3))
def slam(u,t0):
    x=u-t0
    if x<0: return (0.0,0.0)
    if x<0.2: return (1+1.1*(1-x/0.2)**2,min(1.0,x/0.07))
    y=x-0.2
    return (1+0.05*math.exp(-y*9)*math.sin(y*30),1.0)
_tc={}
def tsprite(txt,size,fill=WH,stroke=8,w="Black",M=18):
    k=(txt,size,fill,stroke,w,M)
    if k in _tc: return _tc[k]
    DIR,LANG=("ltr","en") if txt.isascii() else ("rtl","fa")
    f=font(w,size); l=int(f.getlength(txt,direction=DIR,language=LANG))
    W=l+size+200; H=int(size*3)
    m=Image.new("L",(W,H),0); ImageDraw.Draw(m).text((W//2,H//2),txt,font=f,fill=255,anchor="mm",direction=DIR,language=LANG,stroke_width=stroke)
    bb=m.getbbox(); wd=bb[2]-bb[0]+2*M; h=bb[3]-bb[1]+2*M
    im=Image.new("RGBA",(wd,h),(0,0,0,0)); d=ImageDraw.Draw(im); px=W//2-bb[0]+M; py=H//2-bb[1]+M
    if M>=8: d.text((px+2,py+4),txt,font=f,fill=(0,0,0,120),anchor="mm",direction=DIR,language=LANG,stroke_width=stroke,stroke_fill=(0,0,0,120))
    d.text((px,py),txt,font=f,fill=fill,anchor="mm",direction=DIR,language=LANG,stroke_width=stroke,stroke_fill=(10,8,12))
    _tc[k]=im; return im
def fit(im,maxw):
    if im.width<=maxw: return im
    s=maxw/im.width; return im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
def paste_c(base,sp,cx,cy,scale=1.0,alpha=1.0,rot=0.0,maxw=None):
    if scale<=0.01 or alpha<=0: return
    if maxw and sp.width*scale>maxw: scale=maxw/sp.width
    sc=scale*K; s=sp
    if abs(sc-1)>0.005: s=s.resize((max(1,int(s.width*sc)),max(1,int(s.height*sc))),Image.BILINEAR)
    if rot: s=s.rotate(rot,expand=True,resample=Image.BILINEAR)
    m=s.split()[3]
    if alpha<1: m=m.point(lambda v:int(v*alpha))
    base.paste(s.convert("RGB"),(int(round(cx*K-s.width/2)),int(round(cy*K-s.height/2))),m)
def lic(kind,size,col,wd=0.07):
    Q=3; s=size*Q; im=Image.new("RGBA",(s,s),(0,0,0,0)); d=ImageDraw.Draw(im); w=max(3,int(wd*s)); c=col+(255,)
    def L(*p):
        pts=[(x*s,y*s) for x,y in p]; d.line(pts,fill=c,width=w,joint="curve")
        for x,y in pts: d.ellipse((x-w/2,y-w/2,x+w/2,y+w/2),fill=c)
    def E(b): d.ellipse([v*s for v in b],outline=c,width=w)
    def A(b,a0,a1): d.arc([v*s for v in b],a0,a1,fill=c,width=w)
    def DOT(x,y,r): d.ellipse(((x-r)*s,(y-r)*s,(x+r)*s,(y+r)*s),fill=c)
    if kind=="loaf":
        d.rounded_rectangle((0.08*s,0.3*s,0.92*s,0.8*s),radius=int(0.24*s),outline=c,width=w)
        for x in (0.34,0.5,0.66): L((x-0.05,0.42),(x+0.05,0.62))
    elif kind=="wheat":
        L((0.5,0.95),(0.5,0.3))
        for i in range(4):
            y=0.34+0.15*i; E((0.27,y-0.06,0.47,y+0.06)); E((0.53,y-0.06,0.73,y+0.06))
        E((0.44,0.06,0.56,0.3))
    elif kind=="drop":
        L((0.5,0.08),(0.27,0.6)); L((0.5,0.08),(0.73,0.6)); A((0.27,0.36,0.73,0.86),0,180)
    elif kind=="clock":
        E((0.1,0.1,0.9,0.9)); L((0.5,0.28),(0.5,0.5),(0.68,0.6))
    elif kind=="people":
        E((0.26,0.14,0.5,0.38)); A((0.12,0.46,0.64,1.0),180,360); E((0.58,0.2,0.78,0.4)); A((0.6,0.5,0.96,0.95),200,350)
    elif kind=="bookmark":
        L((0.25,0.1),(0.75,0.1),(0.75,0.92),(0.5,0.7),(0.25,0.92),(0.25,0.1))
    elif kind=="send":
        L((0.1,0.46),(0.9,0.14),(0.64,0.88),(0.48,0.58),(0.1,0.46)); L((0.48,0.58),(0.9,0.14))
    elif kind=="hat":
        L((0.3,0.9),(0.7,0.9),(0.7,0.68),(0.3,0.68),(0.3,0.9)); A((0.14,0.3,0.46,0.7),100,285); A((0.3,0.08,0.7,0.5),180,360); A((0.54,0.3,0.86,0.7),255,360); A((0.54,0.3,0.86,0.7),0,80)
    elif kind=="pin":
        d.rounded_rectangle((0.22*s,0.4*s,0.78*s,0.6*s),radius=int(0.1*s),outline=c,width=w); L((0.05,0.5),(0.22,0.5)); L((0.78,0.5),(0.95,0.5))
        im=im.rotate(35,resample=Image.BICUBIC)
    elif kind=="whisk":
        L((0.5,0.95),(0.5,0.62)); E((0.3,0.05,0.7,0.62)); E((0.42,0.05,0.58,0.62)); L((0.5,0.05),(0.5,0.62))
    elif kind=="flame":
        L((0.5,0.06),(0.72,0.4),(0.8,0.62),(0.7,0.84),(0.5,0.94),(0.3,0.84),(0.2,0.62),(0.3,0.4),(0.5,0.06)); E((0.4,0.56,0.6,0.84))
    elif kind=="check":
        L((0.2,0.55),(0.42,0.75),(0.8,0.28))
    elif kind=="insta":
        d.rounded_rectangle((0.1*s,0.1*s,0.9*s,0.9*s),radius=int(0.26*s),outline=c,width=w); E((0.3,0.3,0.7,0.7)); DOT(0.745,0.255,0.045)
    return im.resize((size,size),Image.LANCZOS)
def colorize(im,c0,c1):
    w,h=im.size; t=(np.linspace(0,1,w)[None,:]+np.linspace(0,1,h)[:,None])/2
    arr=(np.array(c0)[None,None,:]*(1-t[...,None])+np.array(c1)[None,None,:]*t[...,None]).astype(np.uint8)
    out=Image.fromarray(arr).convert("RGBA"); out.putalpha(im.split()[3]); return out
def badge(kind,diam,fillc=(18,18,22),ring=GOLD,icol=WH):
    Q=2; s=diam*Q; im=Image.new("RGBA",(s,s),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.ellipse((0,0,s-1,s-1),fill=fillc+(240,)); d.ellipse((0,0,s-1,s-1),outline=ring+(255,),width=int(0.04*s)); im=im.resize((diam,diam),Image.LANCZOS)
    ic=lic(kind,int(diam*0.54),icol); im.alpha_composite(ic,((diam-ic.width)//2,(diam-ic.height)//2)); return im
def panel(w,h,r=40,bw=5,fill=(14,14,18,228),c0=(245,205,110),c1=GOLD2):
    S=2; W,H=w*S,h*S
    outer=Image.new("L",(W,H),0); ImageDraw.Draw(outer).rounded_rectangle((0,0,W-1,H-1),radius=r*S,fill=255)
    inner=Image.new("L",(W,H),0); ImageDraw.Draw(inner).rounded_rectangle((bw*S,bw*S,W-1-bw*S,H-1-bw*S),radius=(r-bw)*S,fill=255)
    base=Image.new("RGBA",(W,H),fill[:3]+(0,)); base.putalpha(outer.point(lambda v:v*fill[3]//255))
    t=(np.linspace(0,1,W)[None,:]+np.linspace(0,1,H)[:,None])/2
    arr=(np.array(c0)[None,None,:]*(1-t[...,None])+np.array(c1)[None,None,:]*t[...,None]).astype(np.uint8)
    ring=Image.fromarray(arr).convert("RGBA"); ring.putalpha(ImageChops.subtract(outer,inner)); base.alpha_composite(ring)
    return base.resize((w,h),Image.LANCZOS)
def hstack(parts,gap):
    W=sum(p.width for p in parts)+gap*(len(parts)-1); H=max(p.height for p in parts); im=Image.new("RGBA",(W,H),(0,0,0,0)); x=0
    for p in parts: im.alpha_composite(p,(x,(H-p.height)//2)); x+=p.width+gap
    return im
def vstack(parts,gap):
    H=sum(p.height for p in parts)+gap*(len(parts)-1); W=max(p.width for p in parts); im=Image.new("RGBA",(W,H),(0,0,0,0)); y=0
    for p in parts: im.alpha_composite(p,((W-p.width)//2,y)); y+=p.height+gap
    return im
def card(content,w,h,**kw):
    im=panel(w,h,**kw); im.alpha_composite(content,((w-content.width)//2,(h-content.height)//2)); return im
def circ(path,diam,ring=GOLD,rw=7):
    img=Image.open(path).convert("RGB"); S=2; D=diam*S; w,h=img.size; m=min(w,h); x0=(w-m)//2; y0=(h-m)//2
    im=img.crop((x0,y0,x0+m,y0+m)).resize((D,D),Image.LANCZOS).convert("RGBA"); mk=Image.new("L",(D,D),0); ImageDraw.Draw(mk).ellipse((0,0,D-1,D-1),fill=255); im.putalpha(mk)
    ImageDraw.Draw(im).ellipse((0,0,D-1,D-1),outline=ring+(255,),width=rw*S); return im.resize((diam,diam),Image.LANCZOS)
def mk_wm():
    S=4;w,h=330*S,104*S; fb=ImageFont.truetype(FD+"Black.ttf",60*S); ft=ImageFont.truetype(FD+"Black.ttf",38*S)
    img=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(img)
    d.rounded_rectangle((0,0,w-1,h-1),radius=34*S,fill=(10,10,10,255),outline=(220,20,20,255),width=5*S)
    bg=d.textbbox((0,0),"GDK",font=fb,anchor="ls"); gwid=bg[2]-bg[0]
    pw,ph=92*S,52*S; gap=20*S; tot=gwid+gap+pw; x0=(w-tot)//2; cy=h//2
    gx=x0-bg[0]; gy=cy-(bg[1]+bg[3])/2
    d.text((gx+3*S,gy+3*S),"GDK",font=fb,fill=(200,20,20,255),anchor="ls"); d.text((gx,gy),"GDK",font=fb,fill="white",anchor="ls")
    px=x0+gwid+gap; d.rounded_rectangle((px,cy-ph//2,px+pw,cy+ph//2),radius=14*S,fill=(225,20,20,255))
    tb=d.textbbox((0,0),"TV",font=ft,anchor="ls"); d.text((px+pw/2-(tb[0]+tb[2])/2,cy-(tb[1]+tb[3])/2),"TV",font=ft,fill="white",anchor="ls")
    sc=0.595*K; return img.resize((int(330*sc),int(104*sc)),Image.LANCZOS)
WM=mk_wm(); WMA=WM.split()[3].point(lambda v:int(v*0.30)); WMR=WM.convert("RGB")
def wm(base): base.paste(WMR,((RW-WM.width)//2,int(1800*K-WM.height/2)),WMA)
# background: black + drifting dot grid
TW,TH=RW+80,RH+80; _t=np.full((TH,TW,3),(9,9,11),np.uint8)
for yy in range(0,TH,40):
    for xx in range(0,TW,40): _t[yy:yy+3,xx:xx+3]=(44,44,52)
DOTS=Image.fromarray(_t)
def bg(t):
    ox=int(t*7)%40; oy=int(t*5)%40; return DOTS.crop((ox,oy,ox+RW,oy+RH))
gr=np.clip((np.arange(NH)-NH*0.45)/(NH*0.55),0,1)**1.4; SHADE=Image.fromarray((np.tile(gr[:,None],(1,NW))*225).astype(np.uint8)).resize((RW,RH),Image.BILINEAR)
BLK=Image.new("RGB",(RW,RH),(0,0,0))
def comp(b,ov): return Image.alpha_composite(b.convert("RGBA"),ov).convert("RGB")
def newov(): ov=Image.new("RGBA",(RW,RH),(0,0,0,0)); return ov,ImageDraw.Draw(ov)
def reader(path,skip=0):
    p=subprocess.Popen([G._ffmpeg(),"-v","quiet","-threads","1","-i",path,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    for _ in range(skip): p.stdout.read(RW*RH*3)
    def nxt():
        b=p.stdout.read(RW*RH*3)
        return None if len(b)<RW*RH*3 else Image.frombuffer("RGB",(RW,RH),b,"raw","RGB",0,1)
    return nxt
RD={}; last={}
def getfr(key,path,skip):
    if key not in RD: RD[key]=reader(path,skip)
    fr=RD[key]()
    if fr is None: fr=last.get(key)
    last[key]=fr; return fr
def zoomv(im,z):
    if z<=1.001: return im
    w,h=int(RW/z),int(RH/z); x=(RW-w)//2; y=(RH-h)//2
    return im.crop((x,y,x+w,y+h)).resize((RW,RH),Image.BILINEAR)
def wipe(b,u,dur=0.45):
    if u>=dur: return b
    x=int((u/dur)**0.85*(RW+140))-140; out=b.copy(); d=ImageDraw.Draw(out)
    d.rectangle((x+60,0,RW,RH),fill=(0,0,0)); d.rectangle((x,0,x+60,RH),fill=GOLD); return out
S0,S1,S2,S3,S4=0,5,14,27,78.8; STEP=7.4; CX=NW/2
# ---------- assets
CRED=["flour","water","yeast","sugar","salt","sesame"]
ING=[("آرد","۵۰۰ گرم","flour"),("آب ولرم","۳۵۰ میلی‌لیتر","water"),("مخمر","۱ قاشق چای‌خوری","yeast"),("شکر","۱ قاشق چای‌خوری","sugar"),("نمک","۱ قاشق چای‌خوری","salt"),("کنجد","۲ قاشق غذاخوری","sesame")]
ICARD=[card(vstack([circ(B+f"ph_{k}.jpg",230),tsprite(nm,54,WH,0,"Black",8),tsprite(am,42,GOLD,0,"Bold",8)],12),470,430) for nm,am,k in ING]
HOOKICONS=[badge(k,128) for k in ("hat","pin","whisk","wheat")]
PILL_TOP=card(hstack([tsprite("آموزش کامل نان بربری",62,WH,0,"Black",8),lic("hat",78,GOLD)],20),760,130,r=65)
H1=tsprite("نون تازه‌ی نانوایی",136,WH,0,"Black",10); H2=tsprite("تو خونه‌ی خودت؟",150,GOLD,0,"Black",10)
H3=card(tsprite("قدم‌به‌قدم، حتی اگه هیچ‌وقت نپختی",54,WH,0,"Bold",8),900,120,r=60)
CAPI=card(hstack([vstack([tsprite("عطر نان تازه،",90,WH,0,"Black",8),tsprite("توی خونه‌ی خودت",100,GOLD,0,"Black",8)],14),badge("hat",150)],40),960,270)
def infocard(ic,lab,val):
    return card(hstack([vstack([tsprite(lab,44,(190,190,198),0,"Medium",6),tsprite(val,58,WH,0,"Black",6)],8),badge(ic,120)],26),500,190,r=46)
INFO=[infocard("people","مناسب برای","۴ نفر"),infocard("clock","مدت زمان کل","حدود ۳ ساعت")]
def numc(n,dm=120):
    im=Image.new("RGBA",(dm,dm),(0,0,0,0)); ImageDraw.Draw(im).ellipse((0,0,dm-1,dm-1),fill=GOLD+(255,)); t=tsprite(n,72,DK,0,"Black",4); im.alpha_composite(t,((dm-t.width)//2,(dm-t.height)//2)); return im
STEPS=[("فعال‌سازی مخمر","۱۰ دقیقه صبر","clock",["۱ قاشق چای‌خوری مخمر و ۱ قاشق","چای‌خوری شکر را در ۱۰۰ میلی‌لیتر","آب ولرم حل کنید تا کف کند","آب داغ مخمر را می‌کُشد!"]),
("مخلوط کردن","۲۵۰ میلی‌لیتر آب","drop",["۵۰۰ گرم آرد و ۱ قاشق چای‌خوری نمک","را در تشت بریزید. مخمر فعال‌شده و","بقیه‌ی آب را کم‌کم اضافه کنید","و با دست مخلوط کنید"]),
("ورز دادن","۱۰ دقیقه ورز","clock",["خمیر را روی میز ۱۰ دقیقه ورز بدهید","تا نرم و کشدار شود","کمی چسبناک بودنش طبیعی است","آرد اضافه نکنید"]),
("استراحت خمیر","۱ ساعت، بیرون از یخچال","clock",["خمیر را زیر پارچه‌ی مرطوب","در دمای اتاق بگذارید تا دو برابر شود","به یخچال نبرید!"]),
("شکل‌دهی","ضخامت ۱ سانت","loaf",["خمیر را دو قسمت کنید و روی سینی روغنی","به‌شکل بیضی پهن کنید","۱۵ دقیقه صبر کنید، بعد با انگشت","شیار بزنید"]),
("رومال و کنجد","۱ قاشق آرد + ۱ لیوان آب","wheat",["آرد و آب را روی حرارت هم بزنید","تا غلیظ و شفاف شود","بعد از خنک شدن روی نان بمالید","و کنجد بپاشید"]),
("پخت","۲۵۰ درجه، ۱۰ تا ۱۲ دقیقه","flame",["فر را با سینی داخلش ۱۵ دقیقه","روی ۲۵۰ درجه گرم کنید","نان را روی سینی داغ بگذارید","تا طلایی شود"])]
def mk_step(i):
    title,chip,ic,lines=STEPS[i]
    head=hstack([tsprite(title,80,WH,0,"Black",8),numc(["۱","۲","۳","۴","۵","۶","۷"][i])],26)
    ls=[fit(tsprite(l,46,(236,236,242),0,"Bold",5),880) for l in lines]
    body=vstack([head]+ls,8) if False else None
    H=60+head.height+22+sum(x.height for x in ls)+8*(len(ls)-1)+50; Wd=980
    im=panel(Wd,H); y=60; im.alpha_composite(head,((Wd-head.width)//2,y)); y+=head.height+22
    for x in ls: im.alpha_composite(x,((Wd-x.width)//2,y)); y+=x.height+8
    ch=card(hstack([tsprite(chip,48,DK,0,"Black",6),lic(ic,56,DK)],14),0,0) if False else None
    cp=Image.new("RGBA",(10,10)); 
    chip_im=hstack([tsprite(chip,50,DK,0,"Black",6),lic(ic,58,DK)],14); cw=chip_im.width+80; chh=98
    cs=Image.new("RGBA",(cw,chh),(0,0,0,0)); ImageDraw.Draw(cs).rounded_rectangle((0,0,cw-1,chh-1),radius=chh//2,fill=GOLD+(255,)); cs.alpha_composite(chip_im,((cw-chip_im.width)//2,(chh-chip_im.height)//2))
    return im,cs
PAN=[mk_step(i) for i in range(7)]
CTA1=card(hstack([vstack([tsprite("ذخیره کن",76,WH,0,"Black",8),tsprite("برای وقتی که خواستی بپزی",42,(190,190,198),0,"Medium",6)],8),badge("bookmark",140,(18,18,22),GOLD,GOLD)],34),920,210)
CTA2=card(hstack([vstack([tsprite("بفرست برای دوستت",76,WH,0,"Black",8),tsprite("که عاشق نون خونگیه",42,(190,190,198),0,"Medium",6)],8),badge("send",140,(18,18,22),GOLD,GOLD)],34),920,210)
INS=colorize(lic("insta",100,WH),(255,190,60),(200,50,190)); HANDLE=card(hstack([tsprite("gdk_tv",84,WH,0,"Black",8),INS],22),620,150,r=75)
FOLLOW=tsprite("فالو کن تا دستور بعدی را از دست ندهی",50,(215,215,222),0,"Bold",8)
ENDT=tsprite("نان داغ و خوش‌عطر آماده‌ست!",86,GOLD,0,"Black",10); TIP=card(tsprite("نکته: نان را روی توری خنک کنید",52,WH,0,"Bold",8),900,130,r=45)
def frame(i):
    t=i/FPS
    if t<S1:
        u=t; b=bg(t); ov,od=newov(); cx,cy=CX*K,760*K; r=(280+6)*K
        for j in range(28):
            a0=u*30+j*360/28; od.arc((cx-r*1.22,cy-r*1.22,cx+r*1.22,cy+r*1.22),a0,a0+7,fill=GOLD+(150,),width=max(2,int(4*K)))
        b=comp(b,ov); fr=getfr("hook",B+"clip_end.mp4",max(0,i)); 
        s,a=pop(u,0.15,0.6)
        D=int(560*K*s)
        if D>4:
            patch=fr.crop((0,560,720,1280)).resize((D,D),Image.BILINEAR); mk=Image.new("L",(D,D),0); ImageDraw.Draw(mk).ellipse((0,0,D-1,D-1),fill=255)
            b.paste(patch,(int(cx-D/2),int(cy-D/2)),mk); ImageDraw.Draw(b).ellipse((cx-D/2,cy-D/2,cx+D/2,cy+D/2),outline=GOLD,width=max(2,int(10*K)))
        for k,ic in enumerate(HOOKICONS):
            s2,a2=pop(u,0.6+0.18*k,0.5); ang=math.radians(-90+k*90+u*18); paste_c(b,ic,CX+430*math.cos(ang),760+340*math.sin(ang),s2,a2)
        s,a=pop(u,0.1,0.5); paste_c(b,PILL_TOP,CX,235-(1-s)*60,s,a)
        s,a=slam(u,1.0); paste_c(b,H1,CX,1250,s,a,maxw=980)
        s,a=slam(u,1.6); paste_c(b,H2,CX,1420,s,a,maxw=980)
        s,a=pop(u,2.4,0.5); paste_c(b,H3,CX,1600+(1-s)*50,s,a)
        return b,S0
    if t<S2:
        u=t-S1; fr=getfr("intro",B+"clip_intro.mp4",max(0,i-int(S1*FPS))); b=zoomv(fr,1+0.05*u/9).copy(); b.paste(BLK,(0,0),SHADE)
        s,a=pop(u,0.5,0.55); paste_c(b,CAPI,CX,1330+(1-s)*260,s,a)
        s,a=pop(u,1.6,0.55); paste_c(b,INFO[0],CX+255,1580+(1-s)*120,s,a)
        s,a=pop(u,2.0,0.55); paste_c(b,INFO[1],CX-255,1580+(1-s)*120,s,a)
        return b,S1
    if t<S3:
        u=t-S2; b=bg(t); d=ImageDraw.Draw(b)
        s,a=slam(u,0.2); paste_c(b,tsprite("مواد لازم",130,GOLD,0,"Black",10),CX,185,s,a)
        s,a=pop(u,0.5); paste_c(b,tsprite("برای ۲ نان بربری",46,(190,190,198),0,"Medium",6),CX,300,s,a)
        for k in range(6):
            t0=0.8+0.55*k; x=u-t0
            if x<0: continue
            s,a=pop(u,t0,0.55); tx=CX+(250 if k%2==0 else -250); ty=575+(k//2)*450; side=1 if k%2==0 else -1
            off=side*(1-clamp(x/0.55))**2*650; bob=5*math.sin(max(0,x)*2.5+k)
            paste_c(b,ICARD[k],tx+off,ty+bob,s,a)
        return b,S2
    if t<S4:
        k=min(6,int((t-S3)//STEP)); u=t-S3-k*STEP; sf=int(math.ceil((S3+k*STEP)*FPS)); fr=getfr(f"s{k+1}",B+f"clip_s{k+1}.mp4",max(0,i-sf))
        b=zoomv(fr,1+0.05*u/STEP).copy(); b.paste(BLK,(0,0),SHADE); d=ImageDraw.Draw(b)
        for j in range(7):
            X=(CX+(j-3)*58)*K; R=(13 if j==k else 9)*K; Y=170*K
            if j<=k: d.ellipse((X-R,Y-R,X+R,Y+R),fill=GOLD)
            else: d.ellipse((X-R,Y-R,X+R,Y+R),outline=(150,150,160),width=max(2,int(3*K)))
        pan,chip=PAN[k]; ph=pan.height; cy=1500-ph/2+ph/2-30
        s,a=pop(u,0.25,0.5); paste_c(b,pan,CX,1385+(1-s)*320,s,a)
        s,a=pop(u,0.9,0.5); paste_c(b,chip,CX,1385-ph/2-6+(1-s)*30,s,a)
        if u>STEP-0.3: b=Image.blend(b,BLK,0.5*(u-(STEP-0.3))/0.3)
        return b,S3+k*STEP
    u=t-S4; fr=getfr("end",B+"clip_end.mp4",max(0,i-int(math.ceil(S4*FPS)))); b=zoomv(fr,1+0.04*u/9.2).copy(); b.paste(BLK,(0,0),SHADE); ov,od=newov(); od.rectangle((0,0,RW,RH),fill=(0,0,0,120)); b=comp(b,ov)
    s,a=pop(u,0.2,0.5); paste_c(b,badge("check",150),CX,250,s,a)
    s,a=slam(u,0.5); paste_c(b,ENDT,CX,430,s,a,maxw=980)
    s,a=pop(u,1.2,0.5); paste_c(b,TIP,CX,640,s,a)
    s,a=pop(u,2.2,0.55); paste_c(b,CTA1,CX,900+(1-s)*300,s,a)
    s,a=pop(u,2.8,0.55); paste_c(b,CTA2,CX,1150+(1-s)*300,s,a)
    s,a=pop(u,4.2,0.5); paste_c(b,FOLLOW,CX,1380,s,a,maxw=980)
    s,a=pop(u,4.8,0.55); pul=1+0.03*math.sin(max(0,u-4.8)*5); paste_c(b,HANDLE,CX,1530,s*pul,a)
    return b,S4
SR=48000
def add(L,t,x):
    i=int(t*SR); x=x[:max(0,len(L)-i)]; L[i:i+len(x)]+=x
def build_audio():
    r=wave.open(B+"m.wav"); n=r.getnframes(); a=np.frombuffer(r.readframes(n),np.int16).reshape(-1,2).astype(np.float32)/32768
    N=int(DUR*SR); L=a[:N].copy(); rng=np.random.default_rng(3)
    ev=[0.15,1.0,1.6,2.4,5.5,6.6,7.0,14.2,14.8+0.0,15.35,15.9,16.45,17.0,17.55]+[S3+k*STEP+0.3 for k in range(7)]+[S4+0.2,S4+0.5,S4+2.2,S4+2.8,S4+4.8]
    for p in ev:
        nn=int(0.12*SR); tt=np.arange(nn)/SR; f=700*np.exp(-tt*9)+420; x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*30)*0.045; add(L[:,0],p,x); add(L[:,1],p,x)
    for w in [S1-0.15,S2-0.15,S3-0.15,S4-0.15]+[S3+k*STEP-0.15 for k in range(1,7)]:
        x=G._sfx_whoosh(0.7,rng)*0.05; add(L[:,0],w,x); add(L[:,1],w,x)
    x=np.arange(N)/SR; env=np.minimum(x/0.6,1)*np.clip((DUR-x)/3.0,0,1); L=L*env[:,None]
    L=L/np.abs(L).max()*0.7; a2=(L*32767).astype(np.int16)
    with wave.open(B+"audio.wav","wb") as wf: wf.setnchannels(2);wf.setsampwidth(2);wf.setframerate(SR);wf.writeframes(a2.tobytes())
def seg(a,b_):
    enc=subprocess.Popen([G._ffmpeg(),"-y","-v","quiet","-f","rawvideo","-pix_fmt","rgb24","-s",f"{RW}x{RH}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-threads","1","-pix_fmt","yuv420p",B+f"seg_{a:04d}.mp4"],stdin=subprocess.PIPE)
    for i in range(a,min(b_,DUR*FPS)):
        t=i/FPS; b,ss=frame(i); u=t-ss
        if ss>0 and u<0.4 and i>0: b=wipe(b,u,0.4 if ss in (S1,S2,S3,S4) else 0.3)
        wm(b)
        if t<0.3: b=Image.blend(BLK,b,t/0.3)
        if t>DUR-0.6: b=Image.blend(BLK,b,max(0.0,(DUR-t)/0.6))
        enc.stdin.write(b.tobytes())
    enc.stdin.close(); enc.wait()
if sys.argv[1]=="still":
    for tt in sys.argv[2:]:
        i=int(float(tt)*FPS); ss0=frame(i)[0]; wm(ss0); ss0.save(B+f"still_{tt}.png")
elif sys.argv[1]=="audio": build_audio()
else: seg(int(sys.argv[2]),int(sys.argv[3]))
print("ok",sys.argv[1:],flush=True)
