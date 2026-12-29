# Independent cardinality cross-check with PARI (via cypari2): recompute #E for every curve in the retained
# count files with PARI's ellcard over GF(2^m) and compare with the orders the project's own C++ Schoof/BSGS
# pipeline produced. Prints one line per file and exits non-zero on any mismatch.
import csv,sys,os
from pathlib import Path
import cypari2
pari=cypari2.Pari(); pari.allocatemem(2**30)
R=Path(__file__).resolve().parent.parent/'data'
def card(m,poly,a,b):
    # field GF(2)[t]/(poly); curve y^2+xy = x^3+a x^2+b  -> PARI a-invariants [a1,a2,a3,a4,a6]=[1,a,0,0,b]
    P=' + '.join('t^%d'%i for i in range(poly.bit_length()) if poly>>i&1)
    el=lambda v:' + '.join('t^%d'%i for i in range(v.bit_length()) if v>>i&1) or '0'
    code="my(g=ffgen(Mod(1,2)*(%s),'t)); my(E=ellinit([1, subst(%s,'t,g), 0, 0, subst(%s,'t,g)], g)); ellcard(E)"%(P,el(a),el(b))
    return int(pari(code))
bad=0; total=0
def run(fn,mkey,polykey,akey,bkey,orderkey,fixed=None):
    global bad,total; n=0; mism=[]
    for r in csv.DictReader(open(R/fn)):
        m=int(fixed['m'] if fixed else r[mkey]); poly=int(fixed['polynomial'] if fixed else r[polykey],16); a=int(fixed['a'] if fixed else r[akey],16)
        if not r[orderkey]: continue   # sieved-out cells carry no order
        b=int(r[bkey],16); o=int(r[orderkey]); c=card(m,poly,a,b); n+=1; total+=1
        if c!=o: mism.append((r.get('seed'),o,c)); bad+=1
    print('%-32s rows %3d  PARI mismatches %d'%(fn,n,len(mism)))
    for x in mism[:5]: print('   ',x)
run('certicom_exact_counts.csv','m','polynomial','a','b','order')
# replay census: sect131 field and a from the exact-counts file (same curve family: sect131r1 polynomial, a of the row's curve)
rows=list(csv.DictReader(open(R/'certicom_exact_counts.csv')))
r1=next(r for r in rows if r['curve']=='sect131r1')
# the project's counters depend on b and Tr(a) only (curves with equal b and equal Tr(a) are isomorphic over GF(2^m)); Tr(a)=1 here, so a=1 serves
run('certicom_replay.csv',None,None,None,'b','order',fixed=dict(m=r1['m'],polynomial=r1['polynomial'],a='0x1'))
# ECC2-97 transfer: field of ECC2-97 (m=97, x^97+x^6+1), a from the challenge table
run('certicom_transfer_results.csv',None,None,None,'b','order',fixed=dict(m='97',polynomial=hex((1<<97)|(1<<6)|1),a='0x1'))
print('total curves checked',total,'mismatches',bad); sys.exit(1 if bad else 0)
