# Membuat pasang_indonesia.ps1. Patch HANYA berisi byte yang berubah, bukan data asli game.
import base64,gzip,hashlib,struct
def entry(nama,a,b):
    x=open(a,'rb').read(); y=open(b,'rb').read(); assert len(x)==len(y)
    rec=bytearray(); i=0
    while i<len(x):
        if x[i]==y[i]: i+=1; continue
        j=i
        while j<len(x) and x[j]!=y[j]: j+=1
        rec+=struct.pack('<II',i,j-i)+y[i:j]; i=j
    data=base64.b64encode(gzip.compress(bytes(rec),9,mtime=0)).decode()
    return "    @{ Nama='%s'; B0=%d; B1=%d; B2=%d; B3=%d; Size=%d; Hash='%s'; Data='%s' }"%(nama,*x[:4],len(x),hashlib.sha256(x).hexdigest().upper(),data)
items=[entry(n,a+'.BIN',b+'.BIN') for n,a,b in [('SUBTITLE','SUBTITLE_USA','SUBTITLE_IDN'),('TEKS','LANG_ENG','LANG_IDN'),('MENU','SPR01SPR','SPR01SPR_IDN'),('HUD','GAMEU','GAMEU_IDN')]]
ps=open('template.ps1').read().replace('#DAFTAR#','$daftar = @(\n'+',\n'.join(items)+'\n)')
open('pasang_indonesia.ps1','w',newline='\r\n').write(ps)
