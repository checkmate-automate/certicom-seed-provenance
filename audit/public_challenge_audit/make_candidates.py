import csv, hashlib
from pathlib import Path
R=Path(__file__).resolve().parent
vals=set()
for r in csv.DictReader(open(R/'seeds.csv')):
 for v in (r['seed'],r['flank']):
  if not v:continue
  b=bytes.fromhex(v)
  vals.update(int.from_bytes(b,e) for e in ('big','little'))
  for f in (hashlib.sha1,hashlib.sha256):
   d=f(b).digest();vals.update(int.from_bytes(d,e) for e in ('big','little'))
for r in csv.DictReader(open(R/'targets.csv')):vals.add(int(r['value'],16))
(R/'candidates.txt').write_text(''.join(f'{v:x}\n' for v in sorted(vals)))
print(len(vals))
