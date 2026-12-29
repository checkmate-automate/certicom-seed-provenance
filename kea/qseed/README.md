# Is the KEA DSS seed in the same rand() stream?

The KEA p, q were "generated as per DSS", which needs a 160-bit SEED; q = (SHA-1(S) xor SHA-1(S+1)) | 2^159 | 1 is
testable without the counter (formula validated on FIPS 186 App 5: SEED d5014e4b... -> q c773218c...).

- `qseed.py` — S as five rand() outputs of the unseeded stream within the first 2^20 calls, strides 1,2,3,4,5,8,
  both word orders; and 20 byte packings (top byte, low byte, bits 16-23, bits 8-15) at strides 1,2,4, both orders.
  No hit (~1 min).
- `qtime.c` — S as five consecutive rand() outputs after srand(t), t every second 1993-01-01..1998-06-01,
  both word orders. `gcc -O2 qtime.c -o qtime -lcrypto`; ~3.5 min; no hit. Control: patch Q with a planted seed
  (see conversation script qtime_ctl) -> HIT at the planted t.
