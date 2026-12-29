from pathlib import Path
R=Path(__file__).resolve().parent.parent/'data'
import csv,re,subprocess,hashlib,itertools
import sys; sys.path.insert(0,str(R.parent/'code'/'nist_helpers'))
from nist_slice_scan import recover

def params(name):
 s=subprocess.check_output(['openssl','ecparam','-name',name,'-param_enc','explicit','-text','-noout'],text=True)
 def block(k):return bytes.fromhex(re.sub('[^0-9a-f]','',re.search(r'^'+k+r':[^\n]*\n((?:    [0-9a-f:]+\n)+)',s,re.M)[1]))
 p=int.from_bytes(block('Prime'));n=int.from_bytes(block('Order'));g=block(r'Generator \(uncompressed\)');w=(p.bit_length()+7)//8;b=int(re.search(r'^B:\s+(\d+)',s,re.M)[1]);return p,n,b,(int.from_bytes(g[1:w+1]),int.from_bytes(g[w+1:]))
def add(P,Q,p):
 if P is None:return Q
 if Q is None:return P
 x,y=P;u,v=Q
 if x==u and (y+v)%p==0:return None
 m=(3*x*x*pow(2*y,-1,p) if x==u else (v-y)*pow(u-x,-1,p))%p
 z=(m*m-x-u)%p;return z,(m*(x-z)-y)%p
def mul(k,P,p):
 R=None
 while k:
  if k&1:R=add(R,P,p)
  P=add(P,P,p);k>>=1
 return R

def main():
 rows=[];core='8ce563f89a0ed9414f5aa28ad0d96d6795f9c6';print('HALF POINTS')
 for w in (160,192,224,256):
  name=f'secp{w}k1';p,n,b,G=params(name);H=mul((n+1)//2,G,p);x,y=H;assert (y*y-x*x*x-b)%p==0 and add(H,H,p)==G and mul(n,G,p) is None
  h=f'{x:x}';base=x&~15;valid=[i for i in range(16) if pow((pow(base+i,3,p)+b)%p,(p-1)//2,p)==1]; print(name,h,x.bit_length(),'y parity',y%2,'valid low nibbles',valid,'starts giving first lift',list(range((max([i for i in valid if i<x%16],default=-1))+1,x%16+1)))
  rows.append((name,h,x.bit_length(),y%2,valid))
 windows={bytes.fromhex(core)}
 for _,h,*_ in rows:
  h=h.zfill(len(h)+(len(h)%2))
  for k in (38,40):
   for i in range(len(h)-k+1):windows.add(bytes.fromhex(h[i:i+k]))
 for right in (0,4,8):
  for leftval in range(1<<(8-right)):
   for rightval in range(1<<right):windows.add(((leftval<<(152+right))|(int(core,16)<<right)|rightval).to_bytes(20,'big'))
 hits=[];tests=0
 for v in windows:
  for seq in (v,v[::-1]):
   tests+=1
   for st in recover(list(seq),8,40):hits.append((v.hex(),st))
 print('LCG top-byte tests',tests,'hits',hits)
 whits=[];wt=0
 for v in windows:
  if len(v)!=20:continue
  for endian in ('big','little'):
   a=[int.from_bytes(v[i:i+4],endian) for i in range(0,20,4)]
   for shift,width in ((17,31),(16,32)):
    for vals in (a,a[::-1]):
     wt+=1
     for st in recover(vals,width,shift):whits.append((v.hex(),endian,width,st))
 print('LCG word tests',wt,'hits',whits)
 marker='MinghuaQu'.encode().hex();data={r['seed']:r['name'] for r in csv.DictReader(open(R/'nist_seed_sweep.csv')) if marker in r['seed']}; parts=[]
 for h,name in data.items():
  i=h.index(marker);a=h[:i];b=h[i+len(marker):];parts.append((name,h,i,a,b,a+b))
 print('CERTICOM distinct',len(parts))
 for name,h,i,a,b,c in parts:print(name,'offset',i*4,'left',a,'right',b,'joined',c)
 print('PAIRWISE')
 for A,B in itertools.combinations(parts,2):
  d=int(A[5],16)^int(B[5],16);diff=int(B[5],16)-int(A[5],16);full=int(A[1],16)^int(B[1],16)
  if d.bit_count()<=12 or full.bit_count()<=12:print(A[0],B[0],'flank hamming',d.bit_count(),'flank delta',diff,'full hamming',full.bit_count())
 flank_hits=[];ft=0
 for name,h,i,a,b,c in parts:
  for lbl,hh in [('joined',c),('left',a),('right',b)]:
   if len(hh)%2 or len(hh)<20:continue
   for v in (bytes.fromhex(hh),bytes.fromhex(hh)[::-1]):
    ft+=1
    for st in recover(list(v),8,40):flank_hits.append((name,lbl,st))
 print('flank LCG tests',ft,'hits',flank_hits)
 with open(R/'certicom_seed_structure.csv','w') as f:
  cw=csv.writer(f);cw.writerow(['name','seed','marker_bit_offset','prefix','suffix','joined_flanks']);cw.writerows((a,b,i*4,d,e,g) for a,b,i,d,e,g in parts)
if __name__=='__main__':main()
