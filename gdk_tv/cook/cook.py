
import os,sys,math,subprocess,wave,numpy as np,importlib.util
from PIL import Image,ImageDraw,ImageFont,ImageChops
spec=importlib.util.spec_from_file_location("G","/home/user/gdk/render.py");G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
B="/home/user/gdk/"; NW,NH,FPS,DUR=1080,1920,30,48; RW,RH=720,1280; K=RW/NW
FD=G.FD
def font(w,s): return ImageFont.truetype(FD+w+".ttf",int(s),layout_engine=ImageFont.Layout.RAQM)
ORANGE=(255,140,40);SKY=(60,170,255);VIOLET=(170,110,255);ROSE=(255,90,140);GOLD=(255,200,64);TEAL=(40,220,190);WH=(255,255,255)
PAL=[ORANGE,SKY,VIOLET,ROSE,GOLD,TEAL,WH]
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
    return (1+0.07*math.exp(-y*9)*math.sin(y*30),1.0)
_tc={}
def tsprite(txt,size,fill=WH,stroke=8):
    k=(txt,size,fill,stroke)
    if k in _tc: return _tc[k]
    f=font("Black",size); l=int(f.getlength(txt,direction="rtl",language="fa"))
    W=l+size+200; H=int(size*3)
    m=Image.new("L",(W,H),0); ImageDraw.Draw(m).text((W//2,H//2),txt,font=f,fill=255,anchor="mm",direction="rtl",language="fa",stroke_width=stroke)
    bb=m.getbbox(); M=18; w=bb[2]-bb[0]+2*M; h=bb[3]-bb[1]+2*M
    im=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); px=W//2-bb[0]+M; py=H//2-bb[1]+M
    d.text((px+3,py+6),txt,font=f,fill=(0,0,0,130),anchor="mm",direction="rtl",language="fa",stroke_width=stroke,stroke_fill=(0,0,0,130))
    d.text((px,py),txt,font=f,fill=fill,anchor="mm",direction="rtl",language="fa",stroke_width=stroke,stroke_fill=(18,8,24))
    _tc[k]=im; return im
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
        A((0.3,0.05,0.5,0.25),200,340); A((0.5,0.05,0.7,0.25),200,340)
    elif kind=="wheat":
        L((0.5,0.95),(0.5,0.3))
        for i in range(4):
            y=0.34+0.15*i; E((0.27,y-0.06,0.47,y+0.06)); E((0.53,y-0.06,0.73,y+0.06))
        E((0.44,0.06,0.56,0.3))
    elif kind=="drop":
        L((0.5,0.08),(0.27,0.6)); L((0.5,0.08),(0.73,0.6)); A((0.27,0.36,0.73,0.86),0,180); A((0.36,0.52,0.52,0.7),100,170)
    elif kind=="yeast":
        E((0.14,0.42,0.52,0.8)); E((0.5,0.14,0.86,0.5)); E((0.54,0.58,0.8,0.84)); DOT(0.3,0.22,0.05); DOT(0.2,0.26,0.03)
    elif kind=="salt":
        d.rounded_rectangle((0.27*s,0.34*s,0.73*s,0.92*s),radius=int(0.08*s),outline=c,width=w)
        A((0.27,0.08,0.73,0.6),180,360)
        for x in (0.4,0.5,0.6): DOT(x,0.3,0.03)
    elif kind=="clock":
        E((0.1,0.1,0.9,0.9)); L((0.5,0.28),(0.5,0.5),(0.68,0.6))
    elif kind=="people":
        E((0.26,0.14,0.5,0.38)); A((0.12,0.46,0.64,1.0),180,360); E((0.58,0.2,0.78,0.4)); A((0.6,0.5,0.96,0.95),200,350)
    elif kind=="bookmark":
        L((0.25,0.1),(0.75,0.1),(0.75,0.92),(0.5,0.7),(0.25,0.92),(0.25,0.1))
    elif kind=="send":
        L((0.1,0.46),(0.9,0.14),(0.64,0.88),(0.48,0.58),(0.1,0.46)); L((0.48,0.58),(0.9,0.14))
    return im.resize((size,size),Image.LANCZOS)
def badge(kind,diam,acc,fillalpha=70):
    Q=2; s=diam*Q; im=Image.new("RGBA",(s,s),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.ellipse((0,0,s-1,s-1),fill=(12,14,30,235)); d.ellipse((0,0,s-1,s-1),fill=acc+(fillalpha,))
    d.ellipse((0,0,s-1,s-1),outline=acc+(255,),width=int(0.035*s)); im=im.resize((diam,diam),Image.LANCZOS)
    ic=lic(kind,int(diam*0.56),WH); im.alpha_composite(ic,((diam-ic.width)//2,(diam-ic.height)//2)); return im
def rrect(w,h,fill,border=None,bw=6,r=44):
    im=Image.new("RGBA",(w,h),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w-1,h-1),radius=r,fill=fill,outline=(border+(255,)) if border else None,width=bw); return im
def stack(items,gap,w,h,fill,border,bw=7,r=44):
    im=rrect(w,h,fill,border,bw,r); tot=sum(i.height for i in items)+gap*(len(items)-1); y=(h-tot)//2
    for it in items: im.alpha_composite(it,((w-it.width)//2,y)); y+=it.height+gap
    return im
def pill(parts,h,padx,gap,fill,border=None,bw=5,w=None):
    gw=sum(p.width for p in parts)+gap*(len(parts)-1); W=w or gw+2*padx
    im=rrect(W,h,fill,border,bw,h//2); x=(W-gw)//2
    for p in parts: im.alpha_composite(p,(x,(h-p.height)//2)); x+=p.width+gap
    return im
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
def wm(base): base.paste(WMR,((RW-WM.width)//2,int(1745*K-WM.height/2)),WMA)
YY=(np.linspace(0,1,RH,dtype=np.float32)[:,None]*np.ones((1,RW),np.float32)); XX=(np.linspace(0,1,RW,dtype=np.float32)[None,:]*np.ones((RH,1),np.float32))
def grad(t,cols):
    c0,c1,c2=[np.array(c,np.float32) for c in cols]
    v=np.clip(YY*0.85+0.15*np.sin(XX*3+t*0.9)+0.1*np.sin(YY*4-t*0.7),0,1)[...,None]
    w1=np.clip(v*2,0,1); w2=np.clip(v*2-1,0,1)
    return Image.fromarray(np.clip((c0*(1-w1)+c1*w1)*(1-w2)+c2*w2,0,255).astype(np.uint8))
gr=np.clip((np.arange(NH)-NH*0.5)/(NH*0.5),0,1)**1.5; SHADE=Image.fromarray((np.tile(gr[:,None],(1,NW))*215).astype(np.uint8)).resize((RW,RH),Image.BILINEAR)
BLK=Image.new("RGB",(RW,RH),(0,0,0)); WHT=Image.new("RGB",(RW,RH),(255,255,255))
def comp(b,ov): return Image.alpha_composite(b.convert("RGBA"),ov).convert("RGB")
def newov(): ov=Image.new("RGBA",(RW,RH),(0,0,0,0)); return ov,ImageDraw.Draw(ov)
def rays(od,cx,cy,t,al=30):
    n=16; R=2200*K
    for j in range(0,n,2):
        a0=t*0.35+j*2*math.pi/n; a1=a0+2*math.pi/n
        od.polygon([(cx*K,cy*K),(cx*K+R*math.cos(a0),cy*K+R*math.sin(a0)),(cx*K+R*math.cos(a1),cy*K+R*math.sin(a1))],fill=(255,255,255,al))
def ring(od,cx,cy,t,t0,col,maxr=900):
    u=t-t0
    if 0<=u<1.1:
        r=maxr*K*(1-(1-u/1.1)**2); a=int(220*(1-u/1.1)); od.ellipse((cx*K-r,cy*K-r,cx*K+r,cy*K+r),outline=col+(a,),width=max(2,int(12*K)))
def burst(d,t,t0,cx,cy,n=34,seed=0,life=1.4):
    u=t-t0
    if u<0 or u>life: return
    rng=np.random.default_rng(seed)
    for j in range(n):
        a=rng.uniform(0,6.283); v=rng.uniform(450,1100); col=PAL[j%len(PAL)]; sz=rng.uniform(10,22)
        x=cx+v*math.cos(a)*u*(1-0.35*u); y=cy+v*math.sin(a)*u*(1-0.35*u)+700*u*u; r=sz*(1-u/life)*K
        if r<0.6: continue
        X,Y=x*K,y*K
        if j%2: d.ellipse((X-r,Y-r,X+r,Y+r),fill=col)
        else: d.polygon([(X,Y-r*1.3),(X+r,Y),(X,Y+r*1.3),(X-r,Y)],fill=col)
def reader(path,skip=0):
    p=subprocess.Popen([G._ffmpeg(),"-v","quiet","-threads","1","-i",path,"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
    for _ in range(skip): p.stdout.read(RW*RH*3)
    def nxt():
        b=p.stdout.read(RW*RH*3)
        return None if len(b)<RW*RH*3 else Image.frombuffer("RGB",(RW,RH),b,"raw","RGB",0,1)
    return nxt
def zoom(im,z):
    if z<=1.001: return im.copy()
    w,h=int(RW/z),int(RH/z); x=(RW-w)//2; y=(RH-h)//2
    return im.crop((x,y,x+w,y+h)).resize((RW,RH),Image.BILINEAR)
S1,S2,S3,S4,S5=0,4,16,28,40; CX=NW/2
ING=[("آرد گندم","۵۰۰ گرم","wheat",ORANGE),("آب ولرم","۳۵۰ میلی‌لیتر","drop",SKY),("مخمر","۱ قاشق چای‌خوری","yeast",VIOLET),("نمک","۱ قاشق چای‌خوری","salt",ROSE)]
ICARD=[stack([badge(k,200,ac),tsprite(nm,66),tsprite(am,48,ac,7)],26,440,520,(14,16,34,238),ac,8) for nm,am,k,ac in ING]
STEPS=[("۱","خمیر را خوب ورز بدهید",ORANGE),("۲","در تنور داغ بپزید",TEAL)]
def numc(n,ac,dm=130):
    im=Image.new("RGBA",(dm,dm),(0,0,0,0)); d=ImageDraw.Draw(im); d.ellipse((0,0,dm-1,dm-1),fill=ac+(255,)); t=tsprite(n,84,WH,5); im.alpha_composite(t,((dm-t.width)//2,(dm-t.height)//2)); return im
SBAN=[pill([tsprite(tx,66),numc(n,ac)],190,64,36,(14,16,34,238),ac,7) for n,tx,ac in STEPS]
BADGE=badge("loaf",520,GOLD,60)
CAP1=tsprite("عطر نان تازه،",96); CAP2=tsprite("توی خونه‌ی خودت",104,GOLD,9)
CGAP=26; CTOT=CAP1.height+CAP2.height+CGAP; CPW=max(CAP1.width,CAP2.width)+130; CPH=CTOT+110; CF=min(1.0,940/CPW)
CAPN=rrect(CPW,CPH,(14,16,34,215),ORANGE,6,50); CDY=[-CTOT/2+CAP1.height/2,-CTOT/2+CAP1.height+CGAP+CAP2.height/2]
CHIPS=[pill([lic("clock",90,WH),tsprite("۳ ساعت",62)],140,40,22,(14,16,34,225),SKY,6,w=400),pill([lic("people",90,WH),tsprite("۴ نفر",62)],140,40,22,(14,16,34,225),ROSE,6,w=400)]
TIPN=stack([tsprite("نکته: نان را روی توری خنک کنید",56)],0,940,190,(14,16,34,230),GOLD,7)
BTN=[pill([lic("bookmark",84,(30,16,6)),tsprite("ذخیره کن",64,(30,16,6),0)],150,60,26,GOLD+(255,),None,0,w=560),pill([lic("send",84,WH),tsprite("بفرست برای دوستت",60,WH,0)],150,60,26,(40,120,240,255),None,0,w=700)]
final=Image.open(B+"final.jpg").convert("RGB"); fw,fh=final.size; sc=max(RW/fw,RH/fh)*1.1; FIN=final.resize((int(fw*sc)+2,int(fh*sc)+2),Image.LANCZOS)
def cover_crop(z):
    w,h=int(RW/z),int(RH/z); x=(FIN.width-w)//2; y=(FIN.height-h)//2; return FIN.crop((x,y,x+w,y+h)).resize((RW,RH),Image.BILINEAR)
RD={}; last={"A":None,"B":None}
def getfr(key,path,skip):
    if key not in RD: RD[key]=reader(path,skip)
    fr=RD[key]()
    if fr is None: fr=last[key]
    last[key]=fr; return fr
SL=[0.7,1.3,4.45,5.05,16.1,28.4,34.4,40.2,41.0]
def beatz(t): return 1+0.035*math.exp(-(t%0.5)*7)
def frame(i):
    t=i/FPS
    if t<S2:
        u=t; b=grad(t,[(25,10,95),(150,20,130),(255,110,40)]); ov,od=newov(); rays(od,CX,700,t); ring(od,CX,700,t,0.2,GOLD); ring(od,CX,700,t,0.7,WH,700); ring(od,CX,1130,t,1.3,ORANGE,800); b=comp(b,ov); d=ImageDraw.Draw(b)
        burst(d,t,0.7,CX,1130,seed=1); burst(d,t,1.3,CX,1330,seed=2)
        s,a=pop(u,0.2,0.6); paste_c(b,BADGE,CX,700+10*math.sin(u*4),s,a,rot=(1-clamp((u-0.2)/0.7))**2*360)
        s,a=slam(u,0.7); paste_c(b,tsprite("نان سنتی",190),CX,1130,s,a,maxw=980)
        s,a=slam(u,1.3); paste_c(b,tsprite("ایرانی",250,GOLD,10),CX,1340,s,a,maxw=980)
        s,a=pop(u,2.1); paste_c(b,tsprite("طرز تهیه کامل",84,(60,235,205),8),CX,1560+(1-s)*40,s,a,maxw=980)
        return b,S1
    if t<S3:
        u=t-S2; fr=getfr("A",B+"clipA.mp4",max(0,i-S2*FPS) if "A" not in RD else 0)
        b=zoom(fr,beatz(t)*(1+0.012*u)*(1+0.2*max(0,1-u/0.4)**2)); b.paste(BLK,(0,0),SHADE); d=ImageDraw.Draw(b)
        burst(d,t,4.45,CX,1380,n=24,seed=3); burst(d,t,5.05,CX,1380,n=24,seed=4)
        s,a=pop(u,0.3); paste_c(b,CAPN,CX,1380,s,a)
        s,a=slam(u,0.45); paste_c(b,CAP1,CX,1380+CDY[0]*CF,s*CF,a)
        s,a=slam(u,1.05); paste_c(b,CAP2,CX,1380+CDY[1]*CF,s*CF,a)
        for k,t0 in enumerate([3.2,4.2]):
            s,a=pop(u,t0,0.5); paste_c(b,CHIPS[k],CX+(-1 if k==0 else 1)*215,1625,s,a)
        return b,S2
    if t<S4:
        u=t-S3; b=grad(t,[(6,34,66),(10,96,130),(80,30,130)]); ov,od=newov()
        for j in range(6):
            x=CX+470*math.cos(t*0.4+j*1.05); y=960+620*math.sin(t*0.3+j*1.7); rr=(150+40*math.sin(t+j))*K
            od.ellipse((x*K-rr,y*K-rr,x*K+rr,y*K+rr),fill=PAL[j%6]+(34,))
        rays(od,CX,960,t,14); b=comp(b,ov); d=ImageDraw.Draw(b)
        burst(d,t,16.1,CX,300,n=30,seed=5)
        s,a=slam(u,0.1); paste_c(b,tsprite("مواد لازم",160,GOLD,9),CX,300,s,a)
        for k in range(4):
            t0=0.8+1.6*k; x=u-t0
            if x<0: continue
            s,a=pop(u,t0,0.55); tx=300+(k%2)*480; ty=800+(k//2)*540; side=-1 if k%2==0 else 1
            off=side*(1-clamp(x/0.55))**2*700; bob=7*math.sin(max(0,x)*3+k)
            ov,od=newov(); ring(od,tx,ty,t,S3+t0,ING[k][3],420); b=comp(b,ov); d=ImageDraw.Draw(b); burst(d,t,S3+t0,tx,ty,n=16,seed=10+k,life=1.0)
            paste_c(b,ICARD[k],tx+off,ty+bob,s,a,rot=side*(1-clamp(x/0.55))*-25)
        return b,S3
    if t<S5:
        u=t-S4; fr=getfr("B",B+"clipB.mp4",max(0,i-S4*FPS) if "B" not in RD else 0)
        b=zoom(fr,beatz(t)*(1+0.012*u)*(1+0.2*max(0,1-u/0.4)**2)); b.paste(BLK,(0,0),SHADE); d=ImageDraw.Draw(b)
        for k in range(2):
            t0=0.4+6*k
            burst(d,t,S4+t0,CX,1470,n=22,seed=20+k)
            if t0<=u<t0+5.6:
                s,a=slam(u,t0)
                if u>t0+5.0: a*=clamp((t0+5.6-u)/0.6)
                paste_c(b,SBAN[k],CX,1470,s,a)
        return b,S4
    u=t-S5; b=cover_crop(1+0.01*u); b.paste(BLK,(0,0),SHADE); ov,od=newov(); od.rectangle((0,0,RW,RH),fill=(0,0,0,70)); rays(od,CX,600,t,16); b=comp(b,ov); d=ImageDraw.Draw(b)
    burst(d,t,40.2,CX,380,n=30,seed=30); burst(d,t,44.4,CX,1540,n=30,seed=31)
    s,a=slam(u,0.2); paste_c(b,tsprite("نان داغ آماده‌ست!",120,GOLD,9),CX,380,s,a,maxw=980)
    s,a=pop(u,1.0); paste_c(b,TIPN,CX,1020,s,a)
    for k,t0 in enumerate([2.6,3.2]):
        s,a=pop(u,t0,0.5); pul=1+0.04*math.sin(max(0,u-t0)*6); paste_c(b,BTN[k],CX,1230+k*170,s*pul,a)
    s,a=slam(u,4.4); paste_c(b,tsprite("@gdk_tv",110,WH,8),CX,1540,s,a)
    return b,S5
SR=48000
def midi(m): return 440*2**((m-69)/12)
def vio(f,d):
    n=int(d*SR); t=np.arange(n)/SR; vib=1+0.006*np.sin(2*np.pi*5.8*t)*np.clip((t-0.12)/0.2,0,1); o=np.zeros(n)
    for det in (-0.0017,0.0017):
        ph=2*np.pi*np.cumsum(f*(1+det)*vib)/SR; o+=sum(np.sin(k*ph)/k**1.05 for k in range(1,11))
    return o*np.minimum(t/0.05,1)*np.clip((d-t)/0.09,0,1)*0.3
def sax(f,d):
    n=int(d*SR); t=np.arange(n)/SR; vib=1+0.004*np.sin(2*np.pi*5*t)*np.clip((t-0.2)/0.2,0,1); ph=2*np.pi*np.cumsum(f*vib)/SR
    o=sum(np.sin(k*ph)/k for k in (1,3,5,7))+0.4*np.sin(2*ph)
    return o*np.minimum(t/0.06,1)*np.clip((d-t)/0.1,0,1)*0.3
def pluck(f,d=0.3):
    n=int(d*SR); t=np.arange(n)/SR; ph=2*np.pi*f*t; return (np.sin(ph)+0.3*np.sin(2*ph))*np.exp(-t*10)*np.minimum(t/0.004,1)
def add(L,t,x):
    i=int(t*SR); x=x[:max(0,len(L)-i)]; L[i:i+len(x)]+=x
def build_audio():
    L=np.zeros(int(DUR*SR)+6*SR); e=0.25; rng=np.random.default_rng(7)
    P=[[(74,1),(76,1),(79,1),(76,1),(74,1),(71,1),(74,2)],[(72,1),(74,1),(76,1),(74,1),(72,1),(69,1),(71,2)],[(74,1),(76,1),(79,1),(81,1),(79,1),(76,1),(74,2)],[(72,1),(71,1),(69,1),(71,1),(67,4)]]
    CH=[(55,59,62),(48,52,55),(55,59,62),(50,54,57)]; BS=[43,48,43,50]
    for ph_i in range(6):
        t0=ph_i*8.0
        for bar in range(4):
            tb=t0+bar*2.0; pos=0
            for m,dur in P[bar]:
                mm=m+(12 if ph_i==4 else 0)
                if ph_i==5 and bar==3 and m==67: dur=6
                add(L,tb+pos*e,vio(midi(mm),dur*e*0.98)*0.9)
                if ph_i>=2: add(L,tb+pos*e,sax(midi(mm-4),dur*e*0.98)*0.1)
                pos+=dur
            ch=CH[bar]
            for j in range(8):
                add(L,tb+j*e,pluck(midi(ch[[0,1,2,1,0,1,2,1][j]]+12),0.3)*0.05)
                if j%2==1:
                    nn=int(0.05*SR); add(L,tb+j*e,np.diff(rng.normal(size=nn+1))*np.exp(-np.arange(nn)/(0.012*SR))*0.03)
            for q in (0,1.0): add(L,tb+q,pluck(midi(BS[bar]),0.45)*0.09)
            for q in (0.5,1.5):
                nn=int(0.06*SR); add(L,tb+q,rng.normal(size=nn)*np.exp(-np.arange(nn)/(0.015*SR))*0.025)
    ev=[0.2,0.7,1.3,2.1,4.3,4.45,5.05,7.2,8.2,16.1,16.8,18.4,20.0,21.6,28.4,34.4,40.2,41.0,42.6,43.2,44.4]
    for p in ev:
        n=int(0.14*SR); tt=np.arange(n)/SR; f=620*np.exp(-tt*8)+380; add(L,p,np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*26)*0.07)
    for w in [3.85,15.85,27.85,39.85]: add(L,w,G._sfx_whoosh(0.9,rng)*0.06)
    L=L[:int(DUR*SR)]
    ir=rng.normal(size=int(1.0*SR))*np.exp(-np.arange(int(1.0*SR))/(0.22*SR)); ir/=np.abs(ir).sum()*0.5
    N=len(L)+len(ir); nf=1<<(N-1).bit_length(); Wt=np.fft.irfft(np.fft.rfft(L,nf)*np.fft.rfft(ir,nf),nf)[:len(L)]
    L=L*0.85+Wt*0.55
    x=np.arange(len(L))/SR; L=L*np.minimum(x/0.2,1)*np.clip((DUR-x)/1.5,0,1)
    L=L/np.abs(L).max()*0.6; R=np.roll(L,int(0.012*SR))
    a=(np.stack([L,R],1)*32767).astype(np.int16)
    with wave.open(B+"audio.wav","wb") as wf: wf.setnchannels(2);wf.setsampwidth(2);wf.setframerate(SR);wf.writeframes(a.tobytes())
def seg(a,b_):
    enc=subprocess.Popen([G._ffmpeg(),"-y","-v","quiet","-f","rawvideo","-pix_fmt","rgb24","-s",f"{RW}x{RH}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-threads","1","-pix_fmt","yuv420p",B+f"seg_{a:04d}.mp4"],stdin=subprocess.PIPE)
    for i in range(a,b_):
        t=i/FPS; b,ss=frame(i); u=t-ss
        amp=sum(7*math.exp(-(t-s)*14) for s in SL if 0<=t-s<0.4)
        if amp>0.6: b=ImageChops.offset(b,int(amp*math.sin(t*90)),int(amp*math.cos(t*80)))
        if ss>0 and u<0.18: b=Image.blend(b,WHT,0.7*(1-u/0.18))
        wm(b)
        if t<0.25: b=Image.blend(BLK,b,t/0.25)
        if t>DUR-0.5: b=Image.blend(BLK,b,max(0.0,(DUR-t)/0.5))
        enc.stdin.write(b.tobytes())
    enc.stdin.close(); enc.wait()
if sys.argv[1]=="audio": build_audio()
else: seg(int(sys.argv[2]),int(sys.argv[3]))
print("ok",sys.argv[1:],flush=True)
