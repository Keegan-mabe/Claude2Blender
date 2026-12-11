"""Final edit. python3 comp.py out_dir [f0 f1 | frames=a,b,c] [scale]"""
import sys,os,glob,math,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
H=os.path.dirname(os.path.abspath(__file__)); R=H+'/../renders/'; U=H+'/../ui/'
W,Ht=1080,1350; TOTAL=632
FONT='/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf'
clamp=lambda x,a=0,b=1:max(a,min(b,x)); seg=lambda f,a,b:clamp((f-a)/(b-a))
def io(x,p=3): return .5*(2*x)**p if x<.5 else 1-.5*(2-2*x)**p
def out(x,p=3): return 1-(1-x)**p
def mixv(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
_c={}
def have(d): 
    if d not in _c: _c[d]=sorted(int(os.path.basename(p)[:4]) for p in glob.glob(R+d+'/*.png'))
    return _c[d]
def fr(d,f):
    h=have(d)
    if not h: return Image.new('RGB',(W,Ht),(40,40,40))
    f=min(h,key=lambda x:abs(x-f)); return Image.open(f'{R}{d}/{f:04d}.png').convert('RGB')
_ui={}
def ui(n):
    if n not in _ui: _ui[n]=Image.open(U+n+'.png').convert('RGB')
    return _ui[n].copy()
FR=(14,470,927,1611)            # camera frame inside the Blender window (px, top-left origin)
FULL=(0,0,1568,1960); PANEL_A=(914,170,1568,987.5); PANEL_B=(914,930,1568,1747.5); PANEL_C=(914,1142.5,1568,1960)
def view(canvas,rect):
    """Virtual camera over the window; supersampled crop."""
    return canvas.transform((W,Ht),Image.EXTENT,rect,Image.BICUBIC) if rect[2]-rect[0]<W*1.02 else canvas.crop(tuple(round(v) for v in rect)).resize((W,Ht),Image.LANCZOS)
def zoomrect(a,b,t):
    """Exponential zoom so the move has constant perceived speed."""
    wa,wb=a[2]-a[0],b[2]-b[0]; w=wa*(wb/wa)**t; k=t if abs(wb-wa)<1 else (w-wa)/(wb-wa)
    x=a[0]+(b[0]-a[0])*k; y=a[1]+(b[1]-a[1])*k; return (x,y,x+w,y+w*Ht/W)
def window(name,film=None,press=None,amt=0,cap=0):
    """The captured window; film frame placed at native sharpness inside its camera frame."""
    c=ui(name)
    if film is not None: c.paste(film.resize((FR[2]-FR[0],FR[3]-FR[1]),Image.LANCZOS),FR[:2])
    if press and amt>0:   # Blender's own pressed-button blue over the real button
        px=np.asarray(c,np.int16); ov=Image.fromarray(np.clip(px-84+np.array([71,114,179],np.int16),0,255).astype(np.uint8)); m=Image.new('L',c.size,0); ImageDraw.Draw(m).rounded_rectangle(press,7,fill=int(255*amt)); c=Image.composite(ov,c,m)
    if cap>0:
        ft=ImageFont.truetype(FONT,132); d=Image.new('L',c.size,0); g=ImageDraw.Draw(d)
        for i,t in enumerate(('Nothing changes','until you say so.')):
            p=out(seg(cap,i*.18,.7+i*.18),4); L=Image.new('L',(880,150),0); ImageDraw.Draw(L).text((0,12+150*(1-p)),t,font=ft,fill=255); q=Image.new('L',c.size,0); q.paste(L,(62,1640+i*124)); d=ImageChops.lighter(d,q)
        c=Image.composite(Image.new('RGB',c.size,(240,232,218)),c,d)
    return c
def film_in_window(name,film,rect):
    """Keep full film resolution when the camera sits on the film frame."""
    v=view(window(name),rect); s=W/(rect[2]-rect[0]); x0,y0=(FR[0]-rect[0])*s,(FR[1]-rect[1])*s; x1,y1=(FR[2]-rect[0])*s,(FR[3]-rect[1])*s
    f=film.transform((W,Ht),Image.AFFINE,(W/(x1-x0),0,-x0*W/(x1-x0),0,Ht/(y1-y0),-y0*Ht/(y1-y0)),Image.BICUBIC) if x1-x0>W*.8 else None
    if f is None:
        f=Image.new('RGB',(W,Ht)); f.paste(film.resize((max(1,round(x1-x0)),max(1,round(y1-y0))),Image.LANCZOS),(round(x0),round(y0)))
    m=Image.new('L',(W,Ht),0); ImageDraw.Draw(m).rectangle((round(x0),round(y0),round(x1)-1,round(y1)-1),fill=255); return Image.composite(f,v,m)
yy,xx=np.mgrid[0:Ht,0:W].astype(np.float32); 
def lightwipe(a,b,t,ang):
    """A soft edge of light crossing the set, mixed in linear light."""
    c,s=math.cos(math.radians(ang)),math.sin(math.radians(ang)); q=(xx/W-.5)*c+(yy/Ht-.5)*s; q=(q-q.min())/(q.max()-q.min()); w=.42
    m=np.clip((t*(1+w)-q)/w,0,1); m=(m*m*(3-2*m))[...,None]
    A=(np.asarray(a,np.float32)/255)**2.2; B=(np.asarray(b,np.float32)/255)**2.2
    return Image.fromarray((np.clip(A*(1-m)+B*m,0,1)**(1/2.2)*255+.5).astype(np.uint8))
CREAM=(240,232,218); INK=(38,30,26)
LAB=[(92,112,'Celadon crackle',CREAM),(111,131,'Hammered pewter',CREAM),(144,155,'Terrazzo',CREAM),(155,175,'Emerald glass',CREAM),(175,204,'Brushed copper',CREAM),
     (206,228,'After rain',CREAM),(234,254,'Morning',INK),(260,282,'Studio color',CREAM),(288,319,'Late sun',CREAM)]
def labels(im,f):
    """One vertical line of type at the right edge; each name is pushed up by the next, like the finish itself."""
    for a,b,t,col in LAB:
        if not a<=f<=b or (b==204 and f==204): continue
        ft=ImageFont.truetype(FONT,76); w=int(ft.getlength(t))+8; L=Image.new('L',(w,84),0); ImageDraw.Draw(L).text((2,10),t,font=ft,fill=255); L=L.rotate(90,expand=True)
        i=1 if a==144 else out(seg(f,a-1,a+6),4); o=seg(f,b-4,b)**2 if b!=204 else 0; h=L.height; box=Image.new('L',(84,h),0); box.paste(L,(0,round(h*(1-i)-h*o)))
        m=Image.new('L',im.size,0); m.paste(box,(W-112,Ht-64-h)); im=Image.composite(Image.new('RGB',im.size,col),im,m)
    return im
def base(f):
    if f<204: return labels(fr('s1',f),f)
    if f<322:
        n=lambda: fr('s3_night',f); l=lambda: fr('s3_leaves',f); g=lambda: fr('s3_gradient',f); b=lambda: fr('s3_blinds',f)
        if f<227: im=n()
        elif f<237: im=lightwipe(n(),l(),io(seg(f,226,237),1.6),0)
        elif f<253: im=l()
        elif f<263: im=lightwipe(l(),g(),io(seg(f,252,263),1.6),160)
        elif f<281: im=g()
        elif f<291: im=lightwipe(g(),b(),io(seg(f,280,291),1.6),25)
        else: im=b()
        return labels(im,f)
    if f<345: return film_in_window('01_ready',fr('s3_blinds',f),zoomrect(FR,FULL,io(seg(f,321,343),2.8)))
    if f<353: return view(window('01_ready'),zoomrect(FULL,PANEL_A,io(seg(f,345,361),2.6)))
    if f<367:
        t=io(seg(f,345,361),2.6); r=zoomrect(FULL,PANEL_A,t); r=mixv(r,PANEL_B,io(seg(f,352,363),2.4))
        return view(window('03_staged',press=BTN_PREVIEW,amt=seg(f,363,365)),r)
    if f<383: return film_in_window('03_staged' if f<369 else '04_preview',fr('s4',f),zoomrect(PANEL_B,FR,io(seg(f,366,382),2.8)))
    if f<424: return fr('s4',f)
    if f<443: return film_in_window('04b_preview',fr('s4',f),zoomrect(FR,FULL,io(seg(f,423,442),2.8)))
    if f<500:
        n='05_original' if 452<=f<465 else '04b_preview'
        cap=seg(f,440,458); p=seg(f,492,494); z=seg(f,442,500)
        return view(window(n,cap=cap,press=BTN_APPLY,amt=p),zoomrect(FULL,(44,55,1568,1960),z))
    im=fr('s6',f-22); t=out(seg(f,572,590),3)
    if t>0:
        m=Image.new('L',im.size,0)
        for i,(s,sz) in enumerate((('Claude2Blender',52),('Free on GitHub',52))):
            tt=out(seg(f,572+i*5,588+i*5),4); L=Image.new('L',(320,60),0); ImageDraw.Draw(L).text((0,6+60*(1-tt)),s,font=ImageFont.truetype(FONT,sz),fill=255 if i==0 else 190); m.paste(L,(X_SIGN,Y_SIGN+i*56))
        im=Image.composite(Image.new('RGB',im.size,CREAM),im,m)
    return im
BTN_PREVIEW=(1150,1508,1311,1549); BTN_APPLY=(1231,1639,1486,1692)
X_SIGN,Y_SIGN=84,560
def finish(im,f):
    """Lens-like halation and fine grain; the interface gets less of both."""
    a=np.asarray(im,np.float32)/255; uiw=1-.8*(seg(f,322,340)-seg(f,367,382)+seg(f,424,440)-(f>=500))
    s=im.resize((W//4,Ht//4),Image.BILINEAR); h=np.clip((np.asarray(s,np.float32)/255-.72)/.28,0,1)
    h=Image.fromarray((h*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)).resize((W,Ht),Image.BICUBIC); h=np.asarray(h,np.float32)/255*np.array([1,.72,.5],np.float32)
    a=1-(1-a)*(1-h*.16*uiw); r=np.random.default_rng(f); g=r.normal(0,1,(Ht,W,1)).astype(np.float32); a=a+g*.011*uiw*(1-.5*a)
    return Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
def job(a):
    f,o=a; finish(base(f),f).save(f'{o}/{f:04d}.png',compress_level=2)
if __name__=='__main__':
    o=sys.argv[1]; os.makedirs(o,exist_ok=True)
    fs=[int(x) for x in sys.argv[2][7:].split(',')] if len(sys.argv)>2 and sys.argv[2].startswith('frames=') else list(range(int(sys.argv[2]),int(sys.argv[3])+1)) if len(sys.argv)>3 else list(range(TOTAL))
    from multiprocessing import Pool
    with Pool(8) as p: p.map(job,[(f,o) for f in fs],chunksize=4)
