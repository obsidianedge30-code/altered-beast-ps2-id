exec(open('gambar.py').read().split('def load(k)')[0])
exec("def pm"+open('gambar.py').read().split('def pm')[1].split('def finish')[0])
def rgba(cs,idx): return Image.fromarray(np.array(cs,np.uint8)[idx],'RGBA')
T=textures('GAMEU')
new=bytearray(open('GAMEU.BIN','rb').read()); chunks=[]; views={}
def edit(k,areas,draw,fill=(0,0,0,0)):
    r,off,px=T[2*k]; c=T[2*k+1]; cs=pal(c[2],c[0][3]); w,h=r[4],r[5]
    four=len(cs)!=256
    W,H=(w*2,h*4) if four else (w*2,h*2)
    m=map4(w,h,r[2],W,H) if four else map8(W,H)
    assert None not in m and len(set(m))==W*H==len(px)*(2 if four else 1)
    get=(lambda p:nib(px,p)) if four else (lambda p:px[p])
    idx=np.array([get(p) for p in m],np.uint8).reshape(H,W)[::-1].copy()
    can=rgba(cs,idx).copy(); ch=np.zeros(idx.shape,bool)
    for x0,y0,x1,y1 in areas:
        ch[y0:y1,x0:x1]=True; can.paste(fill,(x0,y0,x1,y1),can.getchannel('A').crop((x0,y0,x1,y1)).point(lambda a:255 if a>100 else 0) if fill[3] else None)
    draw(can)
    P=pm(np.array(cs,np.uint8)); C=pm(np.array(can))[ch]
    idx[ch]=np.concatenate([((C[i:i+4000,None,:]-P[None])**2).sum(-1).argmin(1) for i in range(0,len(C),4000)])
    out=bytearray(px)
    for p,v in zip(m,idx[::-1].ravel()):
        v=int(v)
        if four: out[p//2]=(out[p//2]&(0x0f if p&1 else 0xf0))|(v<<(4*(p&1)))
        else: out[p]=v
    new[off:off+len(out)]=out; chunks.append((off,len(out))); views[k]=rgba(cs,idx)
def txt(c,t,w,h,cy,color=(255,255,255),x=None,cx=None,grad=None,stroke=.2):
    m=mask(t,w,h,stroke=int(stroke*S),track=.5); place(c,m,color,x=x,cx=cx,cy=cy,grad=grad)
def badge(word):
    k=0 if word=='TURUN' else 1
    cs=pal(T[2*k+1][2],0)
    def d(c):
        txt(c,word,37,11,28,color=(120,40,0),cx=25,stroke=.9)
        txt(c,word,37,11,28,color=(255,190,30),cx=25)
    hitam=max(cs,key=lambda q:(q[3]>200)*(1000-sum(q[:3])))
    edit(k,[(5,7,47,43)],d,fill=hitam)
badge('TURUN'); badge('NAIK')
def blok(c):
    for j in range(4):
        txt(c,'BLOK',36,9,6+18*j,x=8)
        if j<3: txt(c,'BLOK',36,9,6+18*j,x=72)
    txt(c,'AKHIR',49,13,63,x=77)
    txt(c,'PENJAGA',90,11,100,x=12); txt(c,'UNIK',58,11,118,x=13)
edit(2,[(6,0,46,13),(6,17,46,31),(6,35,46,49),(6,53,46,67),(70,0,110,13),(70,17,110,31),(70,35,110,49),(74,54,128,72),(8,92,106,108),(8,110,74,126)],blok)
def hasil(c):
    place(c,mask('REKOR BARU!',94,12,stroke=int(.3*S),track=.5),(255,190,0),x=2,cy=120,grad=((255,255,0),(255,150,20)))
    txt(c,'BOSS DIKALAHKAN!',174,13,136,x=2)
    for t,w,cy in [('WAKTU',34,165),('NILAI',34,181),('TARGET WAKTU',74,197),('BEAST',36,213),('REKOR WAKTU',61,229)]:
        txt(c,t,w,9,cy,x=1)
edit(6,[(0,112,200,128),(0,128,200,144),(0,160,100,240)],hasil)
open('GAMEU_IDN.BIN','wb').write(new)
S_=Image.new('RGB',(1280,780),(60,60,60))
def show(k,pos,z):
    g=Image.new('RGBA',views[k].size,(0,110,0,255)); g.alpha_composite(views[k]); S_.paste(g.resize((g.width*z,g.height*z),0),pos)
show(0,(0,0),4); show(1,(264,0),4); show(2,(0,268),4); show(6,(528,0),3)
S_.save('gambar_tahap4.png')
