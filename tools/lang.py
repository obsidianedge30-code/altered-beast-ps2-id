import re
d=open('LANG_ENG.BIN','rb').read()
S=[]
for m in re.finditer(rb'[^\x00]+(?=\x00)',d):
    s=m.start(); e=m.end()
    while e<len(d) and d[e]==0: e+=1
    S.append((s,e-s,m.group().decode('latin-1')))
