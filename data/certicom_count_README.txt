CERTICOM sect131 SEED LOOP: 20 December 2026

Question: enumerate F and F+1, insert ASCII MinghuaQu at every nibble
boundary 0..88 inclusive. F=985bd3adbada21b43a97e2. Derive b via
SHA-1 X9.62 binary-field procedure. Use a=1, since all trace-one a
are isomorphic for fixed b and cofactor 2 requires trace one.

Result: 46 rows, two published prime-subgroup curves and 44 rejections.
All 33 intermediate rows in ascending (F,k) order fail. All 11 later
positions fail too, so the data cannot establish the order of k.

Build on x86-64 with carryless multiplication support, C++17, OpenSSL
headers/libcrypto, Python 3 and SymPy. From the extracted directory:
  g++ -O3 -march=native -std=c++17 certicom_sieve.cpp -o certicom_sieve
  g++ -O3 -march=native -std=c++17 certicom_schoof.cpp -o certicom_schoof
  g++ -O3 -std=c++17 certicom_bsgs.cpp -lcrypto -o certicom_bsgs
  python certicom_replay.py

The replay driver assembles the same 46 seeds independently, sieves
with rational torsion, then applies Schoof mod 3..31 and order=2 mod 4,
CRT, and a complete BSGS search of the resulting Hasse-range progression.
Exactly one order annihilating the test point is required. The true order
must annihilate that point, so uniqueness establishes the order subject
to correctness of the implementation. Published orders independently
matched OpenSSL. Composite rows with full counts have explicit divisors;
other rows have an exact rational torsion rejection. The two published
subgroup orders pass SymPy primality checks; no new primality certificates.

This is research code, not an independently audited point-count library.
It is restricted to GF(2^131) with polynomial x^131+x^8+x^3+x^2+1.
The replay wrapper was syntax-checked; the staged equivalent experiments
were run. Historical algorithm provenance and source code remain unknown.
