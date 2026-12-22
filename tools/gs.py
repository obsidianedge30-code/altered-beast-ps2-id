import struct
from PIL import Image, ImageDraw
exec(open('p.py').read())
B32=[[0,1,4,5,16,17,20,21],[2,3,6,7,18,19,22,23],[8,9,12,13,24,25,28,29],[10,11,14,15,26,27,30,31]]
C32=[0,1,4,5,8,9,12,13,2,3,6,7,10,11,14,15]
a=[0,1,4,5,8,9,12,13];b=[2,3,6,7,10,11,14,15];c=[8,9,12,13,0,1,4,5];e=[10,11,14,15,2,3,6,7]
W8=[a*2+b*2+c*2+e*2, c*2+e*2+a*2+b*2]
N8=([0]*8+[2]*8)*2+([1]*8+[3]*8)*2
def a32(x,y,w):
    pg=(y//32)*(w//64 or 1)+x//64
    return (pg*2048+B32[(y%32)//8][(x%64)//8]*64+((y%8)//2)*16+C32[(y%2)*8+x%8])*4
def a8(x,y,w):
    pg=(y//64)*(w//128 or 1)+x//128
    col=(y%16)//4; i=(y%4)*16+x%16
    return pg*8192+B32[(y%64)//16][(x%128)//16]*256+col*64+W8[col&1][i]*4+N8[i]
def map8(W,H):
    # posisi byte di data upload (CT32 linear) untuk tiap piksel PSMT8
    inv={}
    for y in range(H//2):
        for x in range(W//2):
            g=a32(x,y,W//2)
            for k in range(4): inv[g+k]=(y*(W//2)+x)*4+k
    return [inv[a8(x,y,W)] for y in range(H) for x in range(W)]
def textures(n):
    d,u,R=parse(n); off=u(0); out=[]
    for r in R:
        o,dbp,dbw,psm,w,h,q=r
        size=q*16
        out.append((r,off,d[off:off+size])); off+=size
    assert off==len(d),(off,len(d))
    return out
def pal(raw,psm):
    if psm==2:
        cs=[((v&31)<<3,(v>>5&31)<<3,(v>>10&31)<<3,255 if v>>15 else 0) for v in struct.unpack('<%dH'%(len(raw)//2),raw)]
    else: cs=[(raw[i],raw[i+1],raw[i+2],min(255,raw[i+3]*2)) for i in range(0,len(raw),4)]
    if len(cs)==256:
        cs=[cs[(i&~0x18)|((i&8)<<1)|((i&16)>>1)] for i in range(256)]
    return cs
def w4():
    rep=lambda l:l*4
    return [rep(a)+rep(b)+rep(c)+rep(e), rep(c)+rep(e)+rep(a)+rep(b)]
W4=w4()
q=lambda s:sum(([v]*8 for v in s),[])
N4=q([0,2,4,6])*2+q([1,3,5,7])*2
B4=[[0,2,8,10],[1,3,9,11],[4,6,12,14],[5,7,13,15],[16,18,24,26],[17,19,25,27],[20,22,28,30],[21,23,29,31]]
def a4(x,y,W):
    pg=(y//128)*(W//128 or 1)+x//128
    col=(y%16)//4; i=(y%4)*32+x%32
    return pg*16384+B4[(y%128)//16][(x%128)//32]*512+col*128+W4[col&1][i]*8+N4[i]
def map4(w,h,dbw,W,H):
    inv={}
    for y in range(h):
        for x in range(w):
            g=a32(x,y,dbw*64)*2
            for k in range(8): inv[g+k]=(y*w+x)*8+k
    return [inv.get(a4(x,y,W)) for y in range(H) for x in range(W)]
def img(idx,W,H,cs):
    im=Image.new('RGBA',(W,H)); im.putdata([cs[i] for i in idx])
    bg=Image.new('RGBA',(W,H),(0,110,0,255)); bg.alpha_composite(im); return bg
nib=lambda px,n: (px[n//2]>>(4*(n&1)))&15
