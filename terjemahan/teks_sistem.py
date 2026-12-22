P=r'(PlayStation\x0F7a2)'
T={}
def t(i,s): T[i]=s.replace('{P}',P).replace('\\n','\n')
for line in r'''0|Tidak ada memory card (8MB) {P}\ndi MEMORY CARD slot 1.
1|Untuk menyimpan data game, masukkan\nmemory card (8MB) {P}\ndengan ruang kosong minimal 115KB.
2|Mulai game tanpa menyimpan?
3|Tak bisa mengakses memory card (8MB)\n{P} di MEMORY CARD slot 1.
4|Memuat... 
5|Jangan cabut memory card (8MB) \n{P}, kontroler,\natau reset/matikan konsol.
6|Gagal memuat.
7|Data Altered Beast tidak ada di memory card\n(8MB) {P} di MEMORY CARD\nslot 1.
8|Data game Altered Beast baru akan dibuat\ndi memory card (8MB) {P}\ndi MEMORY CARD slot 1.
9|Lanjutkan?
10|Gagal membuat data game.
11|Ruang memory card (8MB) tidak cukup\n{P} di MEMORY CARD slot 1.
12|Altered Beast perlu 115 KB ruang \nkosong untuk simpan.
13|Memory card (8MB) {P} di\nMEMORY CARD slot 1 belum diformat.\nFormat memory card (8MB) {P}?
14|Memformat...
15|Gagal memformat.
16|Format berhasil.
17|Data simpanan mana yang akan dimuat?
18|Tidak ada data simpanan di memory card (8MB) \n{P} di MEMORY CARD slot 1.
19|Batal memuat?
20|Simpan di data yang mana?
21|Menyimpan... 
22|Berhasil disimpan.
23|Data simpanan sudah ada. Timpa data\nsimpanan sebelumnya?
24|Simpan gagal
25|Batal simpan?
26|Data simpanan Altered Beast rusak.
27|Membuat data game Altered Beast...
28|Ya
29|Tidak
30|PERINGATAN!\nGame ini berisi adegan kekerasan ekstrem \ndan sadis. Harap bijak.
31|Timpa data game sebelumnya di memory\ncard (8MB) {P} di MEMORY CARD\nslot 1.
32|Mainkan game dengan\npengaturan TV ini?
33|Hubungkan kontroler analog  \n(DUALSHOCK\x0F7a2) atau kontroler analog \n(DUALSHOCK\x0F7a) ke port kontroler 1.
34|Gagal memuat. Periksa memory card (8MB)\n{P} di MEMORY CARD slot 1\nlalu coba lagi.
35|Gagal menyimpan. Periksa memory card (8MB)\n{P} di MEMORY CARD slot 1\nlalu coba lagi.
36|Gagal membuat data game. Periksa\nmemory card (8MB) {P} di\nMEMORY CARD slot 1 lalu coba lagi.
37|Gagal memformat. Periksa memory card\n(8MB) {P} di MEMORY CARD\nslot 1 lalu coba lagi.
38|Berhasil dimuat.
39|Menimpa data.
40|Berhasil ditimpa.
41|Awas! Ini akan menimpa data \n"Altered Beast" yang sudah ada.
43|Aksi 1
44|Aksi 2
45|Aksi 3
46|Standar
48|Unik
49|Baru
50|Data musuh yang dilihat bertambah.
52|Simpan data\nAnda?
53|No. Data
54|Lokasi Data
55|Wujud Beast <color=96DCFF>"WERETIGER"</c>\ntelah didapat.
58|Uk.
59|Berat'''.split('\n'):
    i,s=line.split('|',1); t(int(i),s)
