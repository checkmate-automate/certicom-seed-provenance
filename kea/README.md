# KEA test-vector parameters (SKIPJACK and KEA Algorithm Specifications v2.0, 29 May 1998) — 28 Dec 2026

The KEA test vector (spec §III.B, p. 19) gives p, q, g "generated as per the DSS specification" (FIPS 186 Appendix 2) with
no SEED or counter. q = 97ad85fd 2b371ed0 69818ab3 c6ee8773 d9db029d. Two SEED models were tested; both negative.

- `phrase.c CMAX`: SEED = H(phrase ‖ counter), 36 phrases (`phrases.txt`: "Give Jerry a raise" and variants, names,
  programme names), counters 0..CMAX in 7 formats, H ∈ {SHA-1, SHA-0, MD5}; each SEED tested directly and via
  q' = (SHA-1(SEED) ⊕ SHA-1(SEED+1)) | 2^159 | 1 against the KEA q, the FIPS 186 App. 5 q and SEED, the B-163 seed (five
  orientations) and the five B-curve seeds. CMAX = 10^6: 756,000,864 candidates, no hit; planted control found.
- `phrase.c CMAX phrases2.txt`: the "Jerry/Bob need raises" family (2,000+ phrases: Jerry / Bob / Jerry and Bob / Jerry, Bob / Jerry & Bob … × need(s)/deserve(s)/should get/want(s) a raise / raises, "rule(s)", "rock(s)", "are the best", "were here", with and without "Give …", three cases, three terminal punctuations) × counters 0..CMAX. Two runs at CMAX = 10^5 were killed by the hosting environment at ~35 min with no hit logged; NOT completed here — run it to completion on your own machine (~1 h; it prints HIT lines as it goes and "done:" at the end).
- `keasess.c t0 t1 K [control]`: SEED = candidate k (1..K) of the NIST-curve prime pipeline (srand48(t), 20 bytes of
  lrand48()>>23) for every clock t in [t0,t1). Run 1 Jan 1993 – 29 May 1998, K = 30: no hit; planted control found.

Not covered: K > 30, the halved-clock reading, SEEDs longer than 160 bits, other phrase lists. A negative here says the
KEA SEED is not a small-counter hash of these phrases and not an early candidate of a NIST-curve-style session.

## The four random values of the KEA test vector (29 Dec 2026)

ra, xa, xb, rb (p. 19 of the spec; all < q) read as five big-endian 32-bit words each have **all twenty word top bits
zero**. The first word of each is < 2^31 with probability 0.84 given the value is < q; the other sixteen zero top bits have
chance 2^-16 ≈ 1.5×10^-5 under uniform sampling. That is the packing signature Anthropic found in the B-curve seeds
(31-bit generator outputs stored as 32-bit words), so the four values look like 31-bit RNG outputs, not uniform residues.
Tested and negative: lrand48/Java-Random states consistent with the five words of any value or with the concatenations
ra‖xa, xb‖rb, all four (strides 1–12 within values, 1–4 across); Park–Miller/Lehmer with ten multipliers; glibc random()
and 4.3BSD random() seeded with every second 1990–mid-1998 and every seed < 2^24 (`kea_values_random_sweep.c`, planted
control); the common 32-bit LCGs (1103515245, 69069, 214013, 134775813, 22695477, 1664525, 65539, 1812433253) with
masked, shifted and mod-2^31 outputs; FIPS 186 App. 3.1 G / SHA-1 relations between the values and G-chains from simple
XKEYs. Prior work on these particular test-vector values has not been searched; the pattern is recorded as an observation.

Second-tier generator census on the twenty words (29 Dec 2026), all negative with planted controls found:
- `mt.c`: MT19937 with the 1998 (69069) and 2002 (1812433253) initialisers, outputs ≫1 and &0x7fffffff, seeds every second
  1990–mid-1998 and 0..2^24, first 624 outputs.
- `lec.c`: L'Ecuyer 1988 combined MLCG (RANLIB ignlgi / ran2 core), every s1 state (2^31) solved for each value and for the
  ra→xa and xb→rb joins, outputs z and z+1.
- `nr3.c`: Numerical Recipes ran1, ran2 (exact integer iy), ran3 (mj), idum = −t for every second 1990–mid-1998 and 0..2^24.
- Strided (1–16) Park–Miller/Lehmer and strided (1–8) lrand48 over consecutive, fully interleaved and pairwise-interleaved
  orderings of the twenty words.
The 31-bit-word structure remains unexplained by any 1990s generator tried so far.
- Decisive check: Ya = g^xa mod p and Ra = g^ra mod p hold with the values read as printed, so the 32-bit-word layout is the
  integer itself, not a memory dump of 31-bit limbs — the structure is in the generated numbers.
- `rnd2.c`: random() in every BSD type (TYPE_0–4), glibc and 4.3BSD initialisers, 32-bit and 64-bit-long arithmetic, seeds
  every second 1996–mid-1998 and 0..2^20 — negative. Also negative: lrand48 with reversed word order and with variable
  gaps 1–4 between draws; Java Math.random()·2^31 (two next() calls per word); Python 1.5 whrandom int(random()·2^31).

## RESULT (29 Dec 2026): the KEA test-vector random values come from a 31-bit LCG; xb is seed 1
`lcg_identify.py` (self-checking). Each of ra, xa, xb, rb is five consecutive outputs of
    x ← 0x6E067F11·x + 0x56651C2C (mod 2^31), output = state, assembled least-significant 32-bit word first
(the same relation read most-significant-word-first is x ← 0x3ECE51F1·x + 0x597E8E94 mod 2^31). The multiplier and
increment are solved from each value's own words with no free parameters left (the four values lie in the four residue
classes mod 4, which pins (a, c) exactly); all four give the same pair. xb is exactly the first five outputs from seed 1.
The seeds implied for ra, xa, rb are 0x31024EDA, 0x6B3191E8, 0x689E2F0B (not small, not all Unix times; open).
The multiplier is not one of the published LCGs (searched: no occurrence of 0x6E067F11 / 0x3ECE51F1 / the increments).
This is the same packing habit as the B-curve seeds (31-bit outputs in 32-bit words) with a different generator.
Tested against B-163, the FIPS 186 App. 5 SEED and XKEY in every packing (both directions, top-byte and top-16 lattices,
low-byte/low-16 streams, 31-bit contiguous, masked words, three byte/bit orders): nothing — those three are not outputs of
this generator in any reading tried.
- Seeds of ra, xa, rb (29 Dec 2026): tested and negative — chaining (a seed is the state k ≤ 2^20 steps after another value's
  last output), equality/complement/negation with any 32-bit window of p, q, g, Ya, Yb, Ra, Rb, pad, key or the Skipjack vectors,
  the LCG constants, powers of two, small states (< 4096) and 1990–98 times along 2^23 steps of each orbit in both directions
  (all hits at chance rate), time transforms (bit-30 clear, shifts, complements). ra's seed is a well-formed Unix time
  (1996-01-21 14:34:02 UTC; chance 1/8 for a random 31-bit value); xb's seed 1 is the generator's default state. Open.


## Write-up

`KEA-rand-note.pdf` / `KEA-rand-note.md` — the full note (29 Dec 2026): the four KEA exponents are the first twenty outputs of an unseeded full-state `rand()` (the 4.xBSD / Ultrix / DEC C variant that returns the whole 31-bit state, not the `>>16` one), dealt round-robin. Reproduce with `python3 lcg_identify.py` (stage 1 and stage 2 checks) or the ten-line script in the note. The Claude Doc is the editable master.
