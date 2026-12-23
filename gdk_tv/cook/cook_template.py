
import os,sys,math,subprocess,wave,json,numpy as np,importlib.util
from PIL import Image,ImageDraw,ImageFont,ImageChops
spec=importlib.util.spec_from_file_location("G","/home/user/gdk/render.py");G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
B="/home/user/gdk/f/"; NW,NH,FPS,DUR=1080,1920,30,88; RW,RH=720,1280; K=RW/NW
FD=G.FD
FAP="/usr/local/lib/python3.13/site-packages/fontawesomefree/static/fontawesomefree/webfonts/"
CP={"clock":0xf017,"users":0xf0c0,"bookmark":0xf02e,"plane":0xf1d8,"fire":0xf06d,"drop":0xf043,"wheat":0xe2cd,"bowl":0xe4c6,"bread":0xf7ec,"utensils":0xf2e7,"check":0xf00c,"hourglass":0xf252,"hand":0xf256,"brush":0xf55d,"insta":0xf16d}
def font(w,s):
    p=FD+w+".ttf"
    if not os.path.exists(p): p=FD+"Black.ttf"
    return ImageFont.truetype(p,int(s),layout_engine=ImageFont.Layout.RAQM)
GOLD=(236,190,84);GREEN=(52,196,120);BLUE=(64,150,255);RED=(240,68,82);VIOLET=(150,104,255);TEAL=(36,196,186);ORANGE=(255,150,48);PINK=(255,96,158);AMBER=(255,176,48);WH=(255,255,255);DK=(20,14,6)
def light(c): return tuple(int(v*0.5+127) for v in c)
def clamp(x): return max(0.0,min(1.0,x))
def ease(x): x=clamp(x); return 1-(1-x)**3
def pop(t,t0,dur=0.6):
    if t<t0: return (0.0,0.0)
    x=ease((t-t0)/dur); return (0.9+0.1*x,x)
def prog(t,t0,dur=0.6): return ease((t-t0)/dur) if t>=t0 else 0.0
def slam(u,t0):
    x=u-t0
    if x<0: return (0.0,0.0)
    return (1+0.35*(1-ease(x/0.3)),min(1.0,x/0.15))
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
    if M>=8: d.text((px+2,py+4),txt,font=f,fill=(0,0,0,110),anchor="mm",direction=DIR,language=LANG,stroke_width=stroke,stroke_fill=(0,0,0,110))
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
_fc={}
def fa(name,size,col):
    k=(name,size,col)
    if k in _fc: return _fc[k]
    S=size*3; f=ImageFont.truetype(FAP+("fa-brands-400.ttf" if name=="insta" else "fa-solid-900.ttf"),int(S*0.8))
    im=Image.new("RGBA",(S,S),(0,0,0,0)); ImageDraw.Draw(im).text((S/2,S/2),chr(CP[name]),font=f,fill=col+(255,),anchor="mm")
    bb=im.getbbox(); im=im.crop(bb); sc=size/max(im.size); im=im.resize((max(1,int(im.width*sc)),max(1,int(im.height*sc))),Image.LANCZOS)
    out=Image.new("RGBA",(size,size),(0,0,0,0)); out.alpha_composite(im,((size-im.width)//2,(size-im.height)//2)); _fc[k]=out; return out
def colorize(im,c0,c1):
    w,h=im.size; t=(np.linspace(0,1,w)[None,:]+np.linspace(0,1,h)[:,None])/2
    arr=(np.array(c0)[None,None,:]*(1-t[...,None])+np.array(c1)[None,None,:]*t[...,None]).astype(np.uint8)
    out=Image.fromarray(arr).convert("RGBA"); out.putalpha(im.split()[3]); return out
def panel(w,h,acc=GOLD,r=40,bw=5):
    S=2; W,H=w*S,h*S
    outer=Image.new("L",(W,H),0); ImageDraw.Draw(outer).rounded_rectangle((0,0,W-1,H-1),radius=r*S,fill=255)
    inner=Image.new("L",(W,H),0); ImageDraw.Draw(inner).rounded_rectangle((bw*S,bw*S,W-1-bw*S,H-1-bw*S),radius=(r-bw)*S,fill=255)
    bc=tuple(int(acc[j]*0.30+16*0.70) for j in range(3))
    base=Image.new("RGBA",(W,H),bc+(0,)); base.putalpha(outer.point(lambda v:v*218//255))
    ys=np.linspace(0,1,H)[:,None]*np.ones((1,W)); ha=(np.clip(1-ys/0.5,0,1)*48).astype(np.uint8)
    hl=Image.new("RGBA",(W,H),(255,255,255,0)); hl.putalpha(ImageChops.multiply(Image.fromarray(ha),inner)); base.alpha_composite(hl)
    t=(np.linspace(0,1,W)[None,:]+np.linspace(0,1,H)[:,None])/2; c0=np.array(light(acc)); c1=np.array(acc)*0.62
    arr=(c0[None,None,:]*(1-t[...,None])+c1[None,None,:]*t[...,None]).astype(np.uint8)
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
def card(content,w,h,acc=GOLD,r=40,bw=5):
    im=panel(w,h,acc,r,bw); im.alpha_composite(content,((w-content.width)//2,(h-content.height)//2)); return im
def badge(icon,diam,acc=GOLD,icol=WH):
    Q=2; s=diam*Q; im=Image.new("RGBA",(s,s),(0,0,0,0)); d=ImageDraw.Draw(im)
    bc=tuple(int(acc[j]*0.45+16*0.55) for j in range(3)); d.ellipse((0,0,s-1,s-1),fill=bc+(245,)); d.ellipse((0,0,s-1,s-1),outline=light(acc)+(255,),width=int(0.045*s)); im=im.resize((diam,diam),Image.LANCZOS)
    ic=fa(icon,int(diam*0.5),icol); im.alpha_composite(ic,((diam-ic.width)//2,(diam-ic.height)//2)); return im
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
    if z<=1.001: return im.copy()
    w,h=int(RW/z),int(RH/z); x=(RW-w)//2; y=(RH-h)//2
    return im.crop((x,y,x+w,y+h)).resize((RW,RH),Image.BILINEAR)

def gtext(txt,size,c0=(255,255,255),c1=(200,206,224),stroke=9,w="Black",M=26,sc=(26,28,42)):
    DIR,LANG=("ltr","en") if txt.isascii() else ("rtl","fa")
    f=font(w,size); l=int(f.getlength(txt,direction=DIR,language=LANG)); W=l+size*2+200; H=int(size*3)
    def mask(sw):
        m=Image.new("L",(W,H),0); ImageDraw.Draw(m).text((W//2,H//2),txt,font=f,fill=255,anchor="mm",direction=DIR,language=LANG,stroke_width=sw); return m
    ms=mask(stroke); mf=mask(0); bb=ms.getbbox(); pad=M+20
    box=(bb[0]-pad,bb[1]-pad,bb[2]+pad,bb[3]+pad); ms=ms.crop(box); mf=mf.crop(box); w_,h_=ms.size
    out=Image.new("RGBA",(w_,h_),(0,0,0,0))
    from PIL import ImageFilter
    sh=Image.new("RGBA",(w_,h_),(0,0,0,0)); sh.putalpha(ImageChops.offset(ms,0,7).filter(ImageFilter.GaussianBlur(7)).point(lambda v:int(v*0.75))); out.alpha_composite(sh)
    gl=Image.new("RGBA",(w_,h_),c1+(0,)); gl.putalpha(ms.filter(ImageFilter.GaussianBlur(14)).point(lambda v:int(v*0.35))); out.alpha_composite(gl)
    st=Image.new("RGBA",(w_,h_),sc+(255,)); st.putalpha(ms); out.alpha_composite(st)
    ys=np.linspace(0,1,h_)[:,None]; arr=(np.array(c0)[None,None,:]*(1-ys[...,None])+np.array(c1)[None,None,:]*ys[...,None])*np.ones((1,w_,1)); fl=Image.fromarray(arr.astype(np.uint8)).convert("RGBA"); fl.putalpha(mf); out.alpha_composite(fl)
    hi=np.clip(1-np.linspace(0,1,h_)/0.45,0,1)[:,None]*np.ones((1,w_))*70; hl=Image.new("RGBA",(w_,h_),(255,255,255,0)); hl.putalpha(ImageChops.multiply(Image.fromarray(hi.astype(np.uint8)),mf)); out.alpha_composite(hl)
    return out
def sphere3d(glyph,diam,col):
    S=diam*3; yy,xx=np.mgrid[-1:1:S*1j,-1:1:S*1j]; R=0.86; r2=(xx**2+yy**2)/R**2; r=np.sqrt(r2); a=np.clip((1-r)*S*R/2,0,1)
    nz=np.sqrt(np.clip(1-r2,0,1)); nx=xx/R; ny=yy/R; L=np.array([-0.45,-0.55,0.70]); L/=np.linalg.norm(L)
    dif=np.clip(nx*L[0]+ny*L[1]+nz*L[2],0,1); spec=dif**40*0.9; amb=0.30+0.80*dif
    c=np.array(col,float)[None,None,:]*amb[...,None]+255*spec[...,None]+np.array(col,float)[None,None,:]*0.25*(1-nz)[...,None]
    rgba=np.dstack([np.clip(c,0,255),a*255]).astype(np.uint8); im=Image.fromarray(rgba,"RGBA")
    base=Image.new("RGBA",(S,S),(0,0,0,0)); shd=Image.new("L",(S,S),0); ImageDraw.Draw(shd).ellipse((S*0.2,S*0.86,S*0.8,S*0.97),fill=140)
    from PIL import ImageFilter
    shd=shd.filter(ImageFilter.GaussianBlur(S*0.02)); sd=Image.new("RGBA",(S,S),(0,0,0,255)); sd.putalpha(shd); base.alpha_composite(sd); base.alpha_composite(im)
    gloss=Image.new("L",(S,S),0); ImageDraw.Draw(gloss).ellipse((S*0.25,S*0.10,S*0.70,S*0.40),fill=70); gloss=gloss.filter(ImageFilter.GaussianBlur(S*0.015)); gm=ImageChops.multiply(gloss,im.split()[3]); gw=Image.new("RGBA",(S,S),(255,255,255,255)); gw.putalpha(gm); base.alpha_composite(gw)
    g=fa(glyph,int(S*0.40),WH); gs=Image.new("RGBA",g.size,(0,0,0,255)); gs.putalpha(g.split()[3].filter(ImageFilter.GaussianBlur(S*0.012)).point(lambda v:int(v*0.6)))
    px=(S-g.width)//2; py=(S-g.height)//2-int(S*0.02); base.alpha_composite(gs,(px+int(S*0.012),py+int(S*0.025))); base.alpha_composite(g,(px,py))
    return base.resize((diam,diam),Image.LANCZOS)
_rs=np.random.default_rng(5)
def _smoke(w,h,tint):
    n=_rs.random((h//80+2,w//80+2,3)); n=n*np.array(tint)[None,None,:]; im=Image.fromarray((n*255).astype(np.uint8)).resize((w,h),Image.BICUBIC)
    from PIL import ImageFilter
    return im.filter(ImageFilter.GaussianBlur(25)).point(lambda v:int(v*0.30))
SMK1=_smoke(1440,RH,(0.20,0.10,0.34)); SMK2=_smoke(1440,RH,(0.30,0.20,0.05)); SMK3=_smoke(1440,RH,(0.05,0.14,0.30))
_BD=Image.new("L",(260,RH*2),0); _a=np.abs(np.linspace(-1,1,260)); _BD=Image.fromarray((np.clip(1-_a,0,1)**2*70).astype(np.uint8)[None,:].repeat(RH*2,0)).rotate(18,expand=True,resample=Image.BILINEAR)
_SP=[(_rs.random()*RW,_rs.random()*RH,_rs.random()*6.28,0.4+_rs.random()*0.8) for _ in range(34)]
def fxbg(t):
    b=bg(t)
    for im,sp,ph in ((SMK1,0.35,0.0),(SMK2,-0.27,2.0),(SMK3,0.2,4.0)):
        ox=int(360+330*math.sin(t*sp+ph)); b=ImageChops.add(b,im.crop((ox,0,ox+RW,RH)))
    cx=int(((t*0.18)%1.0)*(RW+700)-350); band=Image.new("RGB",_BD.size,(255,225,150)); m=Image.new("L",(RW,RH),0); m.paste(_BD,(cx-_BD.width//2,-(_BD.height-RH)//2)); b=Image.composite(ImageChops.add(b,Image.new("RGB",(RW,RH),(46,38,20))),b,m)
    ov,od=newov()
    for x,y,ph,sp in _SP:
        yy=(y-t*28*sp)%RH; xx=x+10*math.sin(t*0.8+ph); al=int(150*(0.5+0.5*math.sin(t*2+ph))); r=1.3+1.5*sp
        od.ellipse((xx-r,yy-r,xx+r,yy+r),fill=(255,230,170,al))
    return comp(b,ov)

S0,S1,S2,S3,S4=0,5,14,27,78.8; STEP=7.4; CX=NW/2
# ---------- assets
ING=[("نخود خیس‌خورده","۴۰۰ گرم","nakhod",AMBER),("پیاز","۱ عدد","piaz",BLUE),("سیر","۴ حبه","sir",GREEN),("جعفری و گشنیز","۱ پیمانه","sabzi",TEAL),("نمک، زیره و زردچوبه","طبق دستور","zireh",ORANGE),("آرد و بیکینگ‌پودر","۲ قاشق غذاخوری","flour",VIOLET)]
import os
_N=int(os.environ.get("ING_N","0"))
if _N: ING=(ING*3)[:_N]
def mk_icards(ING):
    n=len(ING); mode=0 if n<=6 else (1 if n<=8 else 2); cs=[]
    for nm,am,k,ac in ING:
        if mode==0: c=vstack([circ(B+f"ph_{k}.jpg",230,light(ac)),fit(tsprite(nm,56,WH,0,"Black",8),420),tsprite(am,42,light(ac),0,"Bold",8)],12)
        elif mode==1: c=vstack([circ(B+f"ph_{k}.jpg",140,light(ac),6),fit(tsprite(nm,46,WH,0,"Black",2),420),fit(tsprite(am,34,light(ac),0,"Bold",2),420)],8)
        else: c=hstack([vstack([fit(tsprite(nm,44,WH,0,"Black",4),270),fit(tsprite(am,34,light(ac),0,"Bold",4),270)],6),circ(B+f"ph_{k}.jpg",140,light(ac),6)],22)
        cs.append((c,ac))
    h=430 if mode==0 else max(c.height for c,_ in cs)+[0,64,60][mode]
    return [card(c,470,h,ac,38 if mode else 40) for c,ac in cs],h+20
ICARD,PITCH=mk_icards(ING)
PILL_TOP=card(tsprite("آموزش کامل ساندویچ فلافل",62,WH,0,"Black",8),800,130,GOLD,65)
H1=gtext("فلافل خیابونی تهران",132,(255,255,255),(205,212,232),10); H2=gtext("توی خونه‌ی خودت درست کن",104,(255,238,170),(242,172,52),10,sc=(56,30,6))
H3=card(tsprite("ترد از بیرون، نرم از داخل",50,WH,0,"Bold",8),800,120,TEAL,60)
INTRO=card(vstack([tsprite("مواد لازم",92,light(GOLD),0,"Black",8),tsprite("نخود، پیاز، سیر، سبزی",62,WH,0,"Bold",6),tsprite("ادویه، آرد و روغن سرخ‌کردنی",62,WH,0,"Bold",6)],16),900,390,GOLD,44)
def infocard(ic,lab,val,acc): return card(vstack([tsprite(lab,44,light(acc),0,"Medium",6),tsprite(val,58,WH,0,"Black",6)],8),490,170,acc,46)
INFO=[infocard("users","۴ ساندویچ فلافل","مناسب برای ۴ نفر",BLUE),infocard("clock","زمان تهیه","۱ ساعت + خیساندن",ORANGE)]
def numc(n,acc,dm=120):
    im=Image.new("RGBA",(dm,dm),(0,0,0,0)); d=ImageDraw.Draw(im); d.ellipse((0,0,dm-1,dm-1),fill=acc+(255,)); d.ellipse((0,0,dm-1,dm-1),outline=light(acc)+(255,),width=5)
    t=tsprite(n,72,WH,0,"Black",4); im.alpha_composite(t,((dm-t.width)//2,(dm-t.height)//2)); return im
STEPS=[("خیساندن نخود","check",GREEN,["۴۰۰ گرم نخود خام را از شب قبل","۸ ساعت در آب فراوان خیس کنید","نخود را نپزید؛ خام و خیس‌خورده لازم است","بعد آبش را کامل بگیرید"]),
("چرخ کردن","check",BLUE,["نخود، ۱ عدد پیاز، ۴ حبه سیر و","۱ پیمانه جعفری و گشنیز را در غذاساز بریزید","و دانه‌دانه چرخ کنید","نه آن‌قدر که مثل پوره شود"]),
("ادویه و استراحت","check",ORANGE,["۱ قاشق چای‌خوری نمک و زیره،","نصف قاشق زردچوبه و بیکینگ‌پودر","و ۲ قاشق غذاخوری آرد را اضافه کنید","۳۰ دقیقه در یخچال استراحت بدهید"]),
("شکل‌دادن","check",VIOLET,["دستتان را خیس کنید و از مخلوط","گلوله‌هایی به اندازه‌ی گردو بردارید","و کمی آن‌ها را پهن کنید","اگر شُل بود، کمی آرد اضافه کنید"]),
("سرخ کردن","check",RED,["روغن را روی حرارت متوسط داغ کنید","تا به دمای ۱۸۰ درجه برسد","فلافل‌ها را چندتا چندتا بریزید","و ۴ تا ۵ دقیقه بپزید تا طلایی شود"]),
("آماده کردن نان","check",TEAL,["نان را باز کنید و کمی سس بمالید","چند عدد فلافل داخلش بگذارید","گوجه، خیارشور و کاهو اضافه کنید","و کمی سس رویش بریزید"]),
("پیچیدن و سرو","check",PINK,["ساندویچ را در کاغذ یا فویل بپیچید","تا گرم بماند و شکلش حفظ شود","و همان لحظه داغ سرو کنید","با دوغ یا نوشابه بخورید"])]
def mk_step(i):
    title,ic,acc,lines=STEPS[i]
    head=hstack([tsprite(title,80,light(acc),0,"Black",8),numc(["۱","۲","۳","۴","۵","۶","۷"][i],acc)],26)
    ls=[fit(tsprite(l,46,WH,0,"Bold",5),900) for l in lines]
    H=50+head.height+22+sum(x.height for x in ls)+8*(len(ls)-1)+46; Wd=990
    im=panel(Wd,H,acc,40,5); y=50; im.alpha_composite(head,((Wd-head.width)//2,y)); y+=head.height+22
    for x in ls: im.alpha_composite(x,((Wd-x.width)//2,y)); y+=x.height+8
    return im,badge(ic,124,acc)
PAN=[mk_step(i) for i in range(7)]
CTA1=card(hstack([vstack([tsprite("ذخیره کن",76,WH,0,"Black",8),tsprite("برای وقتی که خواستی بپزی",42,light(RED),0,"Medium",6)],8),sphere3d("bookmark",160,RED)],30),920,210,RED,46)
CTA2=card(hstack([vstack([tsprite("بفرست برای دوستت",76,WH,0,"Black",8),tsprite("که عاشق فلافله",42,light(BLUE),0,"Medium",6)],8),sphere3d("plane",160,BLUE)],30),920,210,BLUE,46)
INS=colorize(fa("insta",100,WH),(255,190,60),(205,60,190)); HANDLE=card(hstack([tsprite("gdk_tv",84,WH,0,"Black",8),INS],22),640,150,VIOLET,75)
FOLLOW=gtext("برای دستورات بعدی ما رو فالو داشته باش",50,(255,255,255),(205,210,226),7,"Bold")
ENDT=gtext("فلافل داغ و ترد آماده‌ست!",88,(255,255,255),(208,212,226),10); TIP=card(tsprite("نکته: روی دستمال کاغذی روغن‌گیری کنید",52,WH,0,"Bold",8),900,130,GREEN,45)
CHECK=sphere3d("check",250,GREEN)
def sc_hook(t,i):
    u=t; b=bg(t); ov,od=newov(); cx,cy=CX*K,760*K; r=(280+6)*K
    for j in range(28):
        a0=u*30+j*360/28; od.arc((cx-r*1.22,cy-r*1.22,cx+r*1.22,cy+r*1.22),a0,a0+7,fill=GOLD+(160,),width=max(2,int(4*K)))
    b=comp(b,ov); fr=getfr("hook",B+"clip_end.mp4",max(0,i)); s,a=pop(u,0.15,0.8); D=int(560*K*s)
    if D>4:
        patch=fr.crop((0,560,720,1280)).resize((D,D),Image.BILINEAR); mk=Image.new("L",(D,D),0); ImageDraw.Draw(mk).ellipse((0,0,D-1,D-1),fill=255)
        b.paste(patch,(int(cx-D/2),int(cy-D/2)),mk); ImageDraw.Draw(b).ellipse((cx-D/2,cy-D/2,cx+D/2,cy+D/2),outline=GOLD,width=max(2,int(10*K)))
    p=prog(u,0.1,0.7); paste_c(b,PILL_TOP,CX,235-(1-p)*60,1,p)
    s,a=slam(u,1.0); paste_c(b,H1,CX,1215,s,a,maxw=1000)
    s,a=slam(u,1.6); paste_c(b,H2,CX,1395,s,a,maxw=1000)
    p=prog(u,2.4,0.7); paste_c(b,H3,CX,1590+(1-p)*50,1,p)
    return b
def sc_intro(t,i):
    u=t-S1; fr=getfr("intro",B+"clip_intro.mp4",max(0,i-int(math.ceil(S1*FPS)))); b=zoomv(fr,1+0.05*u/9); b.paste(BLK,(0,0),SHADE)
    p=prog(u,0.5,0.8); paste_c(b,INTRO,CX,1250+(1-p)*260,1,p)
    p=prog(u,1.6,0.8); paste_c(b,INFO[0],CX+255,1590+(1-p)*120,1,p)
    p=prog(u,2.0,0.8); paste_c(b,INFO[1],CX-255,1590+(1-p)*120,1,p)
    return b
def sc_ing(t,i):
    u=t-S2; b=fxbg(t)
    s,a=slam(u,0.2); paste_c(b,tsprite("مواد لازم",130,light(GOLD),0,"Black",10),CX,185,s,a)
    p=prog(u,0.5,0.7); paste_c(b,tsprite("برای ۴ ساندویچ فلافل",46,(190,190,198),0,"Medium",6),CX,300,1,p)
    for k in range(len(ING)):
        t0=0.8+0.6*k; x=u-t0
        if x<0: continue
        p=prog(u,t0,0.9); side=1 if k%2==0 else -1; tx=(CX if (len(ING)%2 and k==len(ING)-1) else CX+side*250); ty=1050-((len(ING)+1)//2)*PITCH/2+PITCH/2+(k//2)*PITCH
        br=1
        paste_c(b,ICARD[k],tx+side*(1-p)*90,ty,1.0,p)
    return b
def sc_step(t,i,k):
    u=t-S3-k*STEP; sf=int(math.ceil((S3+k*STEP)*FPS)); fr=getfr(f"s{k+1}",B+f"clip_s{k+1}.mp4",max(0,i-sf))
    b=zoomv(fr,1+0.05*min(u,STEP)/STEP); b.paste(BLK,(0,0),SHADE); d=ImageDraw.Draw(b); acc=STEPS[k][2]
    for j in range(7):
        X=(CX+(j-3)*58)*K; R=(13 if j==k else 9)*K; Y=170*K
        if j<=k: d.ellipse((X-R,Y-R,X+R,Y+R),fill=acc)
        else: d.ellipse((X-R,Y-R,X+R,Y+R),outline=(150,150,160),width=max(2,int(3*K)))
    pan,bd=PAN[k]; ph=pan.height; p=prog(u,0.25,0.8)
    paste_c(b,pan,CX,1385+(1-p)*130,0.96+0.04*p,p); pass
    return b
def sc_end(t,i):
    u=t-S4; fr=getfr("end",B+"clip_end.mp4",max(0,i-int(math.ceil(S4*FPS)))); b=zoomv(fr,1+0.04*min(u,9.2)/9.2); b.paste(BLK,(0,0),SHADE); ov,od=newov(); od.rectangle((0,0,RW,RH),fill=(0,0,0,120)); b=comp(b,ov)
    p=prog(u,0.2,0.7); paste_c(b,CHECK,CX,270,0.9+0.1*p,p)
    s,a=slam(u,0.5); paste_c(b,ENDT,CX,500,s,a,maxw=1000)
    p=prog(u,1.2,0.8); paste_c(b,TIP,CX,690+(1-p)*40,1,p)
    p=prog(u,2.2,0.8); paste_c(b,CTA1,CX,900+(1-p)*260,1,p)
    p=prog(u,2.8,0.8); paste_c(b,CTA2,CX,1150+(1-p)*260,1,p)
    p=prog(u,4.2,0.7); paste_c(b,FOLLOW,CX,1380,1,p,maxw=980)
    p=prog(u,4.8,0.8); paste_c(b,HANDLE,CX,1530,1.0,p)
    return b
def sid_at(t):
    if t<S1: return (0,0,S0)
    if t<S2: return (1,0,S1)
    if t<S3: return (2,0,S2)
    if t<S4:
        k=min(6,int((t-S3)//STEP)); return (3,k,S3+k*STEP)
    return (4,0,S4)
def render(t,i,sid,k):
    return [sc_hook,sc_intro,sc_ing,lambda t,i:sc_step(t,i,k),sc_end][sid](t,i)
def reveal(old,new,u,dur=0.5):
    p=u/dur; p=p*p*(3-2*p); x=int(p*(RW+40)); out=old.copy()
    if x>0: out.paste(new.crop((0,0,min(x,RW),RH)),(0,0))
    d=ImageDraw.Draw(out); d.rectangle((max(0,x-6),0,min(RW,x+24),RH),fill=(240,205,120)) if x<RW+24 else None
    return out
SR=48000
def add(L,t,x):
    i=int(t*SR); x=x[:max(0,len(L)-i)]; L[i:i+len(x)]+=x
def build_audio():
    r=wave.open(B+"m.wav"); n=r.getnframes(); a=np.frombuffer(r.readframes(n),np.int16).reshape(-1,2).astype(np.float32)/32768
    N=int(DUR*SR); L=a[:N].copy(); rng=np.random.default_rng(3)
    ev=[0.15,1.0,1.6,2.4,5.5,6.6,7.0,14.5,15.1,15.7,16.3,16.9,17.5]+[S3+k*STEP+0.4 for k in range(7)]+[S4+0.2,S4+0.5,S4+2.2,S4+2.8,S4+4.8]
    for p in ev:
        nn=int(0.12*SR); tt=np.arange(nn)/SR; f=700*np.exp(-tt*9)+420; x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*30)*0.04; add(L[:,0],p,x); add(L[:,1],p,x)
    for w in [S1,S2,S3,S4]+[S3+k*STEP for k in range(1,7)]:
        x=G._sfx_whoosh(0.7,rng)*0.05; add(L[:,0],w-0.05,x); add(L[:,1],w-0.05,x)
    x=np.arange(N)/SR; env=np.minimum(x/0.6,1)*np.clip((DUR-x)/3.0,0,1); L=L*env[:,None]
    L=L/np.abs(L).max()*0.7; a2=(L*32767).astype(np.int16)
    with wave.open(B+"audio.wav","wb") as wf: wf.setnchannels(2);wf.setsampwidth(2);wf.setframerate(SR);wf.writeframes(a2.tobytes())
def frame_full(i):
    t=i/FPS; sid,k,ss=sid_at(t); b=render(t,i,sid,k); u=t-ss
    if i>0 and sid>0 and u<0.5:
        psid,pk,_=sid_at(ss-0.001); old=render(t,i,psid,pk); b=reveal(old,b,u)
    return b
def seg(a,b_):
    enc=subprocess.Popen([G._ffmpeg(),"-y","-v","quiet","-f","rawvideo","-pix_fmt","rgb24","-s",f"{RW}x{RH}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-threads","1","-pix_fmt","yuv420p",B+f"seg_{a:04d}.mp4"],stdin=subprocess.PIPE)
    for i in range(a,min(b_,DUR*FPS)):
        t=i/FPS; b=frame_full(i); wm(b)
        if t<0.3: b=Image.blend(BLK,b,t/0.3)
        if t>DUR-0.6: b=Image.blend(BLK,b,max(0.0,(DUR-t)/0.6))
        enc.stdin.write(b.tobytes())
    enc.stdin.close(); enc.wait()
if sys.argv[1]=="still":
    for tt in sys.argv[2:]:
        i=int(float(tt)*FPS); ss0=frame_full(i); wm(ss0); ss0.save(B+f"still_{tt}.png")
elif sys.argv[1]=="audio": build_audio()
else: seg(int(sys.argv[2]),int(sys.argv[3]))
print("ok",sys.argv[1:],flush=True)
