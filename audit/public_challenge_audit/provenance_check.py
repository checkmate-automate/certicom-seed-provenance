import csv,hashlib,math
from pathlib import Path
from sympy import isprime
R=Path(__file__).resolve().parent
corpus=R
seeds={r['id']:r for r in csv.DictReader(open(corpus/'seeds.csv'))}
curves={}
for line in (R/'curves.tsv').read_text().splitlines():
 if line.startswith('#'):continue
 name,kind,*fields=line.split('|');f,a,b,n,h,px,py,qx,qy=map(lambda x:int(x,16),fields);q=f if kind=='prime' else 1<<(f.bit_length()-1);m=q.bit_length() if kind=='prime' else f.bit_length()-1
 t=q+1-h*n
 assert isprime(n) and t*t<=4*q and n>4*math.isqrt(q)
 # With nP=0 and n prime, existence of a nonzero P forces n | #E. The Hasse interval has at most one multiple of n.
 r=q%n;degree=None
 for k in range(1,10001):
  if r==1:degree=k;break
  r=r*q%n
 print(name,'subgroup bits',n.bit_length(),'prime test',isprime(n),'Hasse unique multiple',True,'anomalous',h*n==q,'embedding degree',degree or '>10000')
 curves[name]=(kind,m,px,qx)
 for role,x in [('P',px),('Q',qx)]:
  row=seeds[name+':'+role];s=int(row['seed'],16);blocks=(m+159)//160;raw=b''.join(hashlib.sha1(((s+i)%(1<<160)).to_bytes(20,'big')).digest() for i in range(blocks));z=int.from_bytes(raw,'big')&((1<<(m-(kind=='prime')))-1)
  if kind=='prime':assert z==x;print('  ',role,'SHA-1 -> published x exact')
  else:print('  ',role,'SHA-1 -> pre-cofactor x',hex(z))
for role in ['P','Q']:
 a,b=(seeds[f'ECCp-{i}:{role}'] for i in (131,239));s,t=(int(x['seed'],16) for x in (a,b));f,g=(int(x['flank'],16) for x in (a,b));ha,hb=(int.from_bytes(hashlib.sha1(x.to_bytes(20,'big')).digest(),'big') for x in (s,t));print('ECCp-131/239',role,'seed hex',a['seed'],b['seed'],'raw Hamming',(s^t).bit_count(),'flank Hamming',(f^g).bit_count(),'first digest Hamming',(ha^hb).bit_count(),'shared input blocks',len(set([s])&set([t,t+1])))
