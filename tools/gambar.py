import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
exec(open('gs.py').read())
T=textures('SPR01SPR')
import os
F=os.environ.get('FONT') or '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
if not os.path.exists(F): F='DejaVuSans-Bold.ttf'
S=8  # supersampling
def mask(text,w,h,stroke=0,track=1.0):
    f=ImageFont.truetype(F,h*S*2)
    # tinggi huruf kapital = h
    cap=f.getbbox('H'); sc=h*S/(cap[3]-cap[1])
    f=ImageFont.truetype(F,int(h*S*2*sc))
    cap=f.getbbox('H'); sp=int(track*S)
    tw=sum(f.getlength(c) for c in text)+sp*(len(text)-1)
    pad=6*S
    im=Image.new('L',(int(tw)+2*pad,(cap[3]-cap[1])+2*pad)); d=ImageDraw.Draw(im); x=pad
    for c in text:
        d.text((x,pad-cap[1]),c,font=f,fill=255,stroke_width=stroke,stroke_fill=255); x+=f.getlength(c)+sp
    nw=min(w*S, int(tw))
    im=im.resize((int(im.width*nw/tw),im.height),Image.LANCZOS)
    return im
def place(canvas,m,color,cx=None,x=None,cy=0,grad=None,blur=0):
    W,H=canvas.size
    big=Image.new('L',(W*S,H*S)); 
    px=int((cx*S-m.width/2) if cx is not None else x*S-6*S*0.8)
    big.paste(m,(px,int(cy*S-m.height/2)))
    a=big.resize((W,H),Image.LANCZOS)
    if blur: a=a.filter(ImageFilter.GaussianBlur(blur))
    if grad:
        col=np.zeros((H,W,3))
        t=np.clip((np.arange(H)-(cy-8))/16,0,1)[:,None]
        col[:]=((1-t)*np.array(grad[0])+t*np.array(grad[1]))[:,None,:] if False else (((1-t)*np.array(grad[0])+t*np.array(grad[1])))[:,None,:]
        layer=Image.fromarray(np.dstack([col,np.array(a)]).astype(np.uint8),'RGBA')
    else:
        layer=Image.new('RGBA',(W,H),color+(0,)); layer.putalpha(a)
    canvas.alpha_composite(layer)
def load(k):
    r,off,pix=T[2*k]; c=T[2*k+1]; cs=pal(c[2],c[0][3]); W,H=r[4]*2,r[5]*2
    m=map8(W,H)
    idx=np.array([pix[i] for i in m],np.uint8).reshape(H,W)[::-1]
    return off,pix,cs,m,idx
def rgba(cs,idx): return Image.fromarray(np.array(cs,np.uint8)[idx],'RGBA')
def pm(a):
    a=a.astype(float); al=a[...,3:]/255
    return np.concatenate([a[...,:3]*al,a[...,3:]*1.5],-1)
def finish(k,areas,draw):
    off,pix,cs,m,idx=load(k)
    canvas=rgba(cs,idx).copy()
    changed=np.zeros(idx.shape,bool)
    for x0,y0,x1,y1 in areas:
        changed[y0:y1,x0:x1]=True
        canvas.paste((0,0,0,0),(x0,y0,x1,y1))
    draw(canvas)
    P=pm(np.array(cs,np.uint8)); C=pm(np.array(canvas))
    new=idx.copy()
    pts=C[changed]
    best=np.concatenate([((pts[i:i+4000,None,:]-P[None])**2).sum(-1).argmin(1) for i in range(0,len(pts),4000)])
    new[changed]=best
    flat=new[::-1].ravel(); out=bytearray(pix)
    for p,i in enumerate(m): out[i]=flat[p]
    return off,bytes(out),rgba(cs,new)
OUT=(11,70,122)
def judul(c,text,w,h,cy,cx=128):
    place(c,mask(text,w,h,stroke=int(1.7*S)),OUT,cx=cx,cy=cy)
    place(c,mask(text,w,h),(255,255,255),cx=cx,cy=cy,grad=((255,255,255),(150,205,240)) )
def glow(c,text,w,h,cx,cy):
    place(c,mask(text,w,h,stroke=int(.5*S)),(255,255,255),cx=cx,cy=cy,blur=.6)
def title(start):
    def f(c):
        judul(c,start,244,12,12)
        judul(c,'GAME BARU',130,11,32); judul(c,'MUAT GAME',136,11,48); judul(c,'PENGATURAN',112,11,64)
        glow(c,start,120,7,63,78)
        glow(c,'GAME BARU',68,6,192,78); glow(c,'MUAT GAME',70,6,192,90); glow(c,'PENGATURAN',56,6,192,102)
    return finish(43 if start.endswith('START') else 48,[(0,0,256,73),(0,73,256,84),(150,84,256,110)],f)
def mode(c):
    for j,(t,w) in enumerate([('CERITA',80),('DATA BEAST',134),('DATA MUSUH',138),('ADU WAKTU BOSS',192),('LIFT MAUT',118),('GALERI',94),(None,0),('MUDAH',70),('NORMAL',91),('SULIT',62)]):
        if t:
            m=mask(t,w,14,stroke=int(.25*S)); place(c,m,(255,255,255),x=5,cy=12+24*j)
a=title('TEKAN TOMBOL START')
b=title('Tekan Tombol Start')
cl=[(0,24*j,200 if j<6 else 130,24*(j+1)) for j in range(10) if j!=6]
x=finish(49,cl,mode)
S_=Image.new('RGB',(1040,768),(60,60,60))
for im,pos,sz in [(a[2],(0,0),(512,256)),(b[2],(0,264),(512,256)),(x[2],(524,0),(512,512))]:
    g=Image.new('RGBA',im.size,(0,110,0,255)); g.alpha_composite(im); S_.paste(g.resize(sz,0),pos)
S_.crop((0,0,1040,520)).save('menu_indonesia.png')
new=bytearray(open('SPR01SPR.BIN','rb').read())
for off,data,_ in (a,b,x): new[off:off+len(data)]=data
open('SPR01SPR_IDN.BIN','wb').write(new)
