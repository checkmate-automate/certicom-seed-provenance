import itertools,hashlib,time
core='8ce563f89a0ed9414f5aa28ad0d96d6795f9c6'
words=['MinghuaQu','Minghua Qu','Minghua','Qu','Ming-Hua Qu','Certicom','CERTICOM','certicom','Certicom Corp.','Certicom Corporation','SECG','SEC2','SEC 2','Standards for Efficient Cryptography','Koblitz','Neal Koblitz','Scott Vanstone','Scott A. Vanstone','Alfred Menezes','Alfred J. Menezes','Jerry Solinas','Jerome Solinas','Bob Reiter','ECC','elliptic curve','elliptic curves','generator','base point','basepoint','random','seed','nothing up my sleeve','secp160k1','secp192k1','secp224k1','secp256k1','Certicom rocks','Hello world','hello world','test','abc','']
words=set(x for w in words for x in (w,w.lower(),w.upper(),w.title(),w.replace(' ',''),w.replace(' ','_')))
words.update(a+s+b for a,b in itertools.product(['MinghuaQu','Minghua Qu','Certicom','SECG','SEC2','Koblitz','ECC'],['seed','generator','base point','random','elliptic curve','k1','160','192','224','256']) for s in ('',' ',':','-','_'))
inputs=set(w.encode() for w in words)
for w in words:
 for suff in ('\0','\n','\r\n','.', '!', ' '):inputs.add((w+suff).encode())
 for year in range(1994,2003):
  for sep in ('',' ','-','_'):inputs.add((w+sep+str(year)).encode());inputs.add((str(year)+sep+w).encode())
 for i in range(256):
  for sep in ('',' ',':','-','_'):inputs.add((w+sep+str(i)).encode());inputs.add((str(i)+sep+w).encode())
  for size in (2,4):
   for endian in ('big','little'):inputs.add(w.encode()+i.to_bytes(size,endian));inputs.add(i.to_bytes(size,endian)+w.encode())
for i in range(1000000):inputs.add(str(i).encode())
print('hash inputs',len(inputs),flush=True)
matches=[];algos=('sha1','sha256','ripemd160')
t=time.monotonic()
for v in inputs:
 for algo in algos:
  dig=hashlib.new(algo,v).digest()
  if core in dig.hex() or core in dig[::-1].hex():matches.append((algo,v,dig.hex()))
print('hash tests',len(inputs)*len(algos),'matches',matches,'seconds',time.monotonic()-t)
