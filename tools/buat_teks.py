# Membuat LANG_IDN.BIN dari LANG_ENG.BIN + berkas terjemahan
import re
exec(open('lang.py').read())
for f in ('teks_sistem.py','teks_permainan.py','teks_ensiklopedia.py'):
    exec(open(f,encoding='utf-8').read())
tr={S[i][2]:v for i,v in T.items()}
new=bytearray(d); lewat=[]
for o,c,s in S:
    if s in tr:
        b=tr[s].encode('latin-1')
        if len(b)>c-1: lewat.append(s); continue
        new[o:o+c]=b.ljust(c,b'\0')
assert len(new)==len(d)
open('LANG_IDN.BIN','wb').write(new)
print('Teks selesai. Kepanjangan (tetap Inggris):',sorted(set(lewat)))
