exec(open('subs.py').read())
import hashlib,base64
tr=open('subtitle.txt').read().split('\n')
if tr[-1]=='': tr.pop()
assert len(tr)==len(slots),(len(tr),len(slots))
new=bytearray(d);bad=[]
for k,((s,size,en,_),t) in enumerate(zip(slots,tr)):
    t=t.replace('\\n','\n')
    if en.startswith('\n') : t='\n'+t
    if en.endswith('\n'): t+='\n'
    b=t.encode('ascii')
    if len(b)>size-1: bad.append((k,len(b),size-1)); continue
    new[s:s+size]=b.ljust(size,b'\0')
print('kepanjangan:',bad)
print('lebar maks', max(len(x) for t in tr for x in t.split('\\n')))
open('SUBTITLE_IDN.BIN','wb').write(new)
