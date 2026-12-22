import struct
def parse(n):
    d=open(n+'.BIN','rb').read()
    u=lambda o:struct.unpack_from('<I',d,o)[0]
    R=[]
    for o in range(0,len(d)-64,16):
        if u(o+8)==0x50 and u(o+12)==0 and u(o+24)==0x51 and u(o+40)==0x52:
            bb=u(o+4); R.append((o,bb&0x3fff,(bb>>16)&63,(bb>>24)&63,u(o+32),u(o+36),u(o+64)&0x7fff))
    return d,u,R
