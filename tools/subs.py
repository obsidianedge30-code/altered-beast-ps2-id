import struct,json
d=open('SUBTITLE_USA.BIN','rb').read()
u=lambda o:struct.unpack_from('<I',d,o)[0]
sc=[]
for o in range(0,len(d)-15,4):
    i,n,a,b=struct.unpack_from('<4I',d,o)
    if 0<n<200 and a%32==0 and b==a+((n*4+31)&~31) and b<len(d):
        p=[u(a+4*k) for k in range(n)]
        if p==sorted(p) and p[-1]<a: sc.append((o,i,n,a,p))
slots=[]
for o,i,n,a,p in sc:
    for k,s in enumerate(p):
        e=p[k+1] if k+1<n else a
        slots.append((s,e-s,d[s:d.index(0,s)].decode('cp1252'),i))
