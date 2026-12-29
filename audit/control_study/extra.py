import csv, hashlib, math
from test import R,seeds,raw,chain,read
cs={r[0]:r[1:] for r in list(read('controls.tsv'))+list(read('unsolved.tsv'))}
with open(R/'documentation_check.csv','w') as f:
 w=csv.writer(f);w.writerow(['curve','role','actual_point_seed_chain','literal_seedE_chain'])
 for r in raw.values():
  name,m,seedE,b,seedP,xP,seedQ,xQ,*_=r;m=int(m)
  if not name.startswith('ECCp') or m<=160:continue
  for role,s,x in [('P',seedP,xP),('Q',seedQ,xQ)]:
   a=chain(int(s,16),m,True)==int(x,16);b=chain(int(s,16),m,True,int(seedE,16))==int(x,16);w.writerow([name,role,a,b]);print('doc',name,role,a,b)
with open(R/'linked_counter_paths.csv','w') as f:
 w=csv.writer(f);w.writerow(['source','target','offset','valid_nonzero_point'])
 for a,b in [('ECC2-79:P','ECC2K-95:P'),('ECC2-238:Q','ECC2-97:Q'),('ECC2-353:P','ECC2-109:P'),('ECC2-353:Q','ECC2-109:Q')]:
  name=b.split(':')[0];E,n,h,P,Q,d=cs[name];s,t=[int(seeds[x]['seed'],16) for x in (a,b)];valid=[]
  for i in range(t-s+1):
   U=E.lift(chain(s+i,E.m,not E.bin));ok=U is not None and E.scale(h,U) is not None;w.writerow([a,b,i,ok]);
   if ok:valid.append(i)
  print('path',a,b,'delta',t-s,'valid offsets',valid)
# The published intermediate points of the four unsolved binary roles.
with open(R/'raw_point_verification.csv','w') as f:
 w=csv.writer(f);w.writerow(['curve','role','exact_cofactor_point','raw_y_even','raw_y_smaller_integer'])
 for name,uv in {'ECC2-131':('0781B4EEEA7DBDE2FE9BE142DAE37BDF96','00AF1A352DD10974DB899C6685BDBB7CB6'),'ECC2K-130':('07CC4AAFC35046760A6EF92D38BFB9F5E1','0394249E7F29B33ADE47ABEE9527EEE974')}.items():
  E,n,h,P,Q,d=cs[name]
  for role,ys,T in zip(('P','Q'),uv,(P,Q)):
   U=chain(int(seeds[name+':'+role]['seed'],16),E.m,False),int(ys,16);assert E.on(U);ok=E.scale(h,U)==T;assert ok;w.writerow([name,role,ok,U[1]%2==0,U[1]<E.neg(U)[1]]);print('raw',name,role,ok)
# Evaluate just the new seed-combination formulas, not another brute force search.
with open(R/'additional_target_tests.csv','w') as f:
 w=csv.writer(f);w.writerow(['curve','new_formula_candidates_including_negatives','matches'])
 for name,E,n,h,P,Q,d in read('unsolved.tsv'):
  s1,s2=[int(seeds[name+':'+r]['seed'],16) for r in ('P','Q')];v=set()
  for fun in (lambda x:x,lambda x:int.from_bytes(hashlib.sha1(x.to_bytes(20,'big')).digest(),'big'),lambda x:int.from_bytes(hashlib.sha256(x.to_bytes(20,'big')).digest(),'big')):
   x,y=fun(s1),fun(s2);v.update(z%n for z in (x+y,x-y,y-x,x^y,x*y));v.add(y*pow(x,-1,n)%n);v.add(x*pow(y,-1,n)%n)
  v|={(-a)%n for a in v};v.discard(0);hits=[a for a in v if E.scale(a,P)==Q];w.writerow([name,len(v),len(hits)]);print('target',name,len(v),len(hits),flush=True)
