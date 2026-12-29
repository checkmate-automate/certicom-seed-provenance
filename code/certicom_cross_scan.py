from pathlib import Path; import sys; sys.path.insert(0,str(Path(__file__).resolve().parent/'sect131_counting'))
import csv,subprocess,itertools,difflib,hashlib
from certicom_neighbourhood import curve,S,M,R
CORE='8ce563f89a0ed9414f5aa28ad0d96d6795f9c6'

def longest(a,b):
 q=difflib.SequenceMatcher(None,a,b,autojunk=False).find_longest_match();return a[q.a:q.a+q.size]

def main():
 constants=[];failed=[];names=[r.split(':')[0].strip() for r in subprocess.check_output(['openssl','ecparam','-list_curves'],text=True).splitlines() if ':' in r and r.startswith('  ')]
 for name in names:
  try:c=curve(name)
  except Exception as e:failed.append((name,str(e)));continue
  for k in ['Prime','Polynomial','A','B','Order','Cofactor','gx','gy','Seed']:
   if c[k] is not None:constants.append((name,k,f'{c[k]:040x}' if k=='Seed' else f'{c[k]:x}'))
 for name,seed in S.items():constants.append((name,'Seed',seed))
 unique={(k,v) for n,k,v in constants};print('curve names',len(names),'parsed',len(names)-len(failed),'failed',failed,'constants',len(constants),'distinct typed constants',len(unique))
 # Compare the core against every standard parameter including seeds, orders and coefficients.
 hits=[];best=[]
 for n,k,v in constants:
  s=longest(CORE,v)
  if len(s)>=12:best.append((n,k,s))
  if CORE in v:hits.append((n,k,v))
 print('core exact',hits,'core partial >=48 bits',best)
 # Flanks vs nonseed parameters, plus any 60-bit contiguous match, excluding own family seed overlaps.
 flanks={n:s.replace(M,'') for n,s in S.items()};matches=[];maxlen=0;top=[]
 for n,s in flanks.items():
  for cn,k,v in constants:
   if k=='Seed':continue
   m=longest(s,v);maxlen=max(maxlen,len(m))
   if len(m)>=15:matches.append((n,cn,k,m))
   top.append((len(m),n,cn,k,m))
 print('flank vs nonseed >=60 bits',matches,'max',maxlen*4,'top',sorted(set(top),reverse=True)[:10])
 # All seed pair correlations, deduplicated by actual seed.
 dd={v:k for k,v in S.items()};rows=[]
 for (a,n),(b,m) in itertools.combinations(dd.items(),2):
  fa,fb=a.replace(M,''),b.replace(M,'');l=longest(fa,fb);d=(int(fa,16)^int(fb,16)).bit_count()
  if len(l)>=15 or d<=10:rows.append((n,m,d,l,len(l)*4))
 print('seed pairs',rows)
 with open(R/'certicom_cross_scan_constants.csv','w') as f:w=csv.writer(f);w.writerow(['curve','parameter','hex']);w.writerows(constants)
if __name__=='__main__':main()
