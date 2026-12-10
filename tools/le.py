import struct,sys
d=open(sys.argv[1],'rb').read()
le=0x2a50; h=d[le:le+0xC4]
u=lambda o:struct.unpack_from('<I',h,o)[0]
pagesize=u(0x28); objtab=u(0x40)+le; nobj=u(0x44); pagemap=u(0x48)+le; datapages=u(0x80)
eip_obj=u(0x18); eip=u(0x1c); npages=u(0x14); lastpage=u(0x2c)
print('pagesize',pagesize,'nobj',nobj,'datapages',hex(datapages),'entry obj',eip_obj,hex(eip))
objs=[]
for i in range(nobj):
    vs,base,fl,pmi,pmc,_=struct.unpack_from('<6I',d,objtab+i*24)
    print(i+1,'vsize',hex(vs),'base',hex(base),'flags',hex(fl),'pages',pmi,pmc)
    objs.append((vs,base,fl,pmi,pmc))
# build flat image per object (assume pages sequential)
img={}
for i,(vs,base,fl,pmi,pmc) in enumerate(objs):
    buf=bytearray(vs)
    for p in range(pmc):
        pg=pmi+p  # 1-based
        off=datapages+(pg-1)*pagesize
        size=pagesize if pg!=npages else lastpage
        chunk=d[off:off+size]
        buf[p*pagesize:p*pagesize+len(chunk)]=chunk[:max(0,min(len(chunk),vs-p*pagesize))]
    open(f'obj{i+1}.bin','wb').write(buf)
