#!/usr/bin/env python3
"""Bangun ulang pasang_indonesia.ps1 dari PAT01.AFS milik Anda sendiri.
   Pakai: python tools/build.py path/ke/PAT01.AFS      (butuh: pip install pillow numpy)"""
import os,sys,shutil,subprocess,glob
if len(sys.argv)!=2: sys.exit(__doc__)
akar=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
kerja=os.path.join(akar,'build'); os.makedirs(kerja,exist_ok=True)
with open(sys.argv[1],'rb') as f:
    for nama,off,size in [('LANG_ENG',83003392,44032),('SUBTITLE_USA',83394560,10752),('SPR01SPR',119130112,1670336),('GAMEU',278898688,177728)]:
        f.seek(off); b=f.read(size); assert len(b)==size,'PAT01.AFS tidak cocok'
        open(os.path.join(kerja,nama+'.BIN'),'wb').write(b)
for p in glob.glob(os.path.join(akar,'tools','*'))+glob.glob(os.path.join(akar,'terjemahan','*')):
    if os.path.isfile(p): shutil.copy(p,kerja)
for s in ['buat.py','buat_teks.py','gambar.py','gambar2.py','buat_patch.py']:
    subprocess.run([sys.executable,s],cwd=kerja,check=True)
shutil.copy(os.path.join(kerja,'pasang_indonesia.ps1'),akar)
print('Selesai: pasang_indonesia.ps1')
