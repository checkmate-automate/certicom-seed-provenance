# The KEA test-vector random values are the first twenty outputs of an unseeded BSD rand()

Ashok Monks · Dec 29, 2026 · @Ash

## Abstract

The four “random” 160-bit values in the Key Exchange Algorithm (KEA) test vector of the NSA’s *SKIPJACK and KEA Algorithm Specifications* (Version 2.0, 29 May 1998) — the private exponents xa and xb and the ephemeral exponents ra and rb — are the first twenty outputs of the Berkeley Unix `rand()` generator, x ← 1103515245·x + 12345 (mod 2³¹) with the full 31-bit state returned, started from its default state 1 and never seeded. The twenty outputs were dealt round-robin to the four values, one 32-bit word each per round, least-significant word first: call 1 is ra’s first word, call 2 rb’s, call 3 xa’s, call 4 xb’s, call 5 ra’s second word, and so on to call 20. No parameter is free: the generator is a textbook constant, the seed is the default, and the dealing order is read off the data.

The result has no security consequence: test-vector keys are public by construction and KEA is withdrawn. Its interest is historical and methodological. It is a second instance of the pattern reported by Anthropic in October 2026 for the NIST elliptic-curve seeds — NSA-supplied “random” material produced by the C library’s own generator and stored as 31-bit words in 32-bit slots — found by the same route, here all the way to the seed. It was reached in two stages: a first solve recovered a generator with unfamiliar constants and three unexplained seeds; an audit of those seeds showed they were consecutive `rand()` states and the “generator” was `rand()` composed four times, which the interleaving explains. `rand()` does not reproduce the NIST B-163 seed or the FIPS 186 Appendix 5 example values under any stride, seed or packing tried.

## Background: the Skipjack/KEA specification and its test vector

SKIPJACK is the 80-bit block cipher of the Clipper and Capstone programme, kept classified and shipped only in tamper-resistant hardware (the MYK-78 Clipper chip, the MYK-80 Capstone chip and the Fortezza card) until the NSA declassified it on 29 May 1998. The same document specifies KEA, the programme’s key agreement: Diffie–Hellman over a 1024-bit prime p with a 160-bit prime q dividing p−1, the parameters “generated as per the DSS specification” (FIPS 186 Appendix 2), with SKIPJACK used to reduce the shared value to an 80-bit key. There is no elliptic-curve component anywhere in it.

Annex III.B of the specification (p. 19) gives a worked KEA exchange: p, q, g, then for each party a private key x, a public key Y = g^x mod p, an ephemeral exponent r and its public value R = g^r mod p, and the derived key. The four 160-bit exponents are the subject of this note:

| value | role | hex (most significant word first) |
| --- | --- | --- |
| ra | A’s ephemeral exponent | 6201dd56 237c228a 3f54bc7e 794bdf32 41c67ea6 |
| xa | A’s private key | 62319ac4 7de14518 0abd322c 59e2b600 2781e494 |
| xb | B’s private key | 63decdad 4487eb71 31dff4f5 1cfbae39 446b9b3d |
| rb | B’s ephemeral exponent | 52bfa1d7 2f1cf0fb 0ff6d5df 15fb7483 167eb0e7 |

The values are the integers as printed, not a dump of some other representation: Ya = g^xa mod p and Ra = g^ra mod p both reproduce the published public values exactly. All four are below q. The specification gives no SEED or counter for p and q and says nothing about how the exponents were produced. The values are reproduced verbatim on Cryptome, in university course material and in library test suites (Catacomb), always as inputs for checking a KEA implementation; no prior analysis of their origin has been found.

## Observation: the empty top bits

Read as five big-endian 32-bit words each, all twenty words of the four values have their top bit clear. The first word of each is below 2³¹ with probability 0.84 given only that the value is below q; the remaining sixteen clear bits have probability 2⁻¹⁶ ≈ 1.5×10⁻⁵ under uniform sampling. This is the signature Anthropic identified in four of the NIST binary-curve seeds (there with probability 1/5810): a generator that returns 31-bit values, stored one per 32-bit word.

A second structure is visible in the low bits. Within each value the low four bits of successive words advance by exactly 4 (mod 16) — sixteen transitions of sixteen — and the low two bits are constant within a value (10, 00, 01, 11 for ra, xa, xb, rb). The low bits of a linear congruential generator with a power-of-two modulus follow the same recurrence reduced to those bits, so this is the mark of such a generator whose output is the full state: x ← a·x + c (mod 2ᵏ) with a ≡ 1 (mod 4) and c ≡ 0 (mod 4) keeps the low two bits fixed and steps the low four by a constant.

| value | low 4 bits of the five words | low 2 bits |
| --- | --- | --- |
| ra | 6, 10, 14, 2, 6 | 10 |
| xa | 4, 8, 12, 0, 4 | 00 |
| xb | 13, 1, 5, 9, 13 | 01 |
| rb | 7, 11, 15, 3, 7 | 11 |

The four values occupy the four residue classes mod 4. That is what makes the identification exact: each value alone constrains the multiplier only modulo 2²⁹, and the four classes together remove the ambiguity.

## Identification of the generator, in two stages

**Stage 1: a generator per value.** Write a value’s words in generation order w₁ … w₅ (least significant word first; the reversed reading gives the inverse generator, below). If wᵢ₊₁ = a·wᵢ + c (mod 2³¹), then

```latex
a \equiv (w_3 - w_2)\,(w_2 - w_1)^{-1} \pmod{2^{31}}, \qquad c \equiv w_2 - a\,w_1 \pmod{2^{31}}
```

when w₂ − w₁ is odd. It is even for every value here (the low two bits are constant), so the quotient is defined only modulo 2³¹⁻ᵥ where 2ᵥ divides w₂ − w₁; the remaining 2ᵥ candidates are enumerated and each is checked against w₄ and w₅. Each value admits exactly four (a, c) pairs, differing in bits 29–30 of a. Exactly one pair is common to all four values:

| value | (a, c) pairs consistent with its five words, mod 2³¹ |
| --- | --- |
| ra | (0E067F11, 16651C2C) (2E067F11, 56651C2C) (4E067F11, 16651C2C) **(6E067F11, 56651C2C)** |
| xa | (0E067F11, 56651C2C) (2E067F11, 56651C2C) (4E067F11, 56651C2C) **(6E067F11, 56651C2C)** |
| xb | (0E067F11, 36651C2C) (2E067F11, 16651C2C) (4E067F11, 76651C2C) **(6E067F11, 56651C2C)** |
| rb | (0E067F11, 76651C2C) (2E067F11, 16651C2C) (4E067F11, 36651C2C) **(6E067F11, 56651C2C)** |

The generator is therefore

```latex
x_{n+1} = \mathrm{6E067F11}_{16}\cdot x_n + \mathrm{56651C2C}_{16} \pmod{2^{31}}
```

with the state itself as output. That solve is correct but incomplete: it treats each value as its own stream and leaves a 31-bit seed per value unexplained (xb: 1; ra: 0x31024EDA; rb: 0x689E2F0B; xa: 0x6B3191E8). The seed 1 is the default state of C’s `rand()`, which suggested checking whether `rand()` itself relates the other seeds.

**Stage 2: the seeds are `rand()` states.** Under x ← 1103515245·x + 12345 (mod 2³¹) — the Berkeley Unix `rand()`: 4.3BSD's [rand.c](https://retro11.de/ouxr/43bsd/usr/src/lib/libc/compat-4.1/rand.c.html) (inherited from 4.1BSD, 1980) keeps `static long randx = 1` and returns `(randx = randx * 1103515245 + 12345) & 0x7fffffff`, the full state — the four stage-1 seeds are consecutive: 0x31024EDA → 0x689E2F0B → 0x6B3191E8 → 1, and the next state after 1 is 0x41C67EA6 = 1103527590, the well-known first output of an unseeded `rand()`, which is ra’s first word. The stage-1 constants are this generator composed four times: 1103515245⁴ ≡ 0x6E067F11 and 12345·(1 + a + a² + a³) ≡ 0x56651C2C (mod 2³¹). So one stream, started at the default state, dealt its outputs round-robin to the four values, and each value saw every fourth output.
- Compaq/HP C Run-Time Library Reference Manual for OpenVMS Systems, `rand` entry (`next = next * 1103515245 + 12345; return (next & RAND_MAX)`, range 0 to 2³¹−1): https://h41379.www4.hpe.com/commercial/c/docs/5763p042.html . Pointed out by a reader (u/slashgrin) as showing the generator is not BSD-specific.

| rand() call | output | lands in |
| --- | --- | --- |
| 1 | 41C67EA6 | ra, word 1 |
| 2 | 167EB0E7 | rb, word 1 |
| 3 | 2781E494 | xa, word 1 |
| 4 | 446B9B3D | xb, word 1 |
| 5 | 794BDF32 | ra, word 2 |
| 6 | 15FB7483 | rb, word 2 |
| 7 | 59E2B600 | xa, word 2 |
| 8 | 1CFBAE39 | xb, word 2 |
| 9–16 | 3F54BC7E, 0FF6D5DF, 0ABD322C, 31DFF4F5, 237C228A, 2F1CF0FB, 7DE14518, 4487EB71 | words 3 and 4, same order |
| 17 | 6201DD56 | ra, word 5 |
| 18 | 52BFA1D7 | rb, word 5 |
| 19 | 62319AC4 | xa, word 5 |
| 20 | 63DECDAD | xb, word 5 |

Word k of a value is its k-th least significant 32-bit word. The round-robin order ra, rb, xa, xb within each round is the order the program filled the four buffers; the stage-1 “seeds” 0x31024EDA, 0x689E2F0B and 0x6B3191E8 are simply the three states that precede 1 in the `rand()` orbit and were never seeds of anything. The earlier reading of 0x31024EDA as a January 1996 timestamp was a coincidence, of the kind a 1990s date window (about one 31-bit value in eight) invites.

## Verification and controls

The identification is self-certifying in the sense Anthropic used for the curve seeds: a published generator with no free constant, started from its documented default, reproduces all 640 bits of the four values from nothing. Four checks are recorded.

1. **Regeneration from nothing.** Twenty calls to x ← 1103515245·x + 12345 (mod 2³¹) from x = 1, dealt round-robin to ra, rb, xa, xb, give all four values byte for byte. No constant was fitted to the data.
2. **The two stages agree.** The stage-1 constants solved independently from each value equal 1103515245⁴ mod 2³¹ and 12345·(1 + a + a² + a³) mod 2³¹; the stage-1 seeds are the three predecessors of 1. Nothing in stage 2 was assumed from stage 1 beyond the hint that one seed was 1.
3. **The public keys as a check on the reading.** Ya = g^xa mod p and Ra = g^ra mod p hold for the values as printed, so the word layout analysed is the integer the specification actually uses.
4. **The known-generator sweeps that missed it.** Earlier controlled sweeps of `rand()`-family generators against these values (planted controls found) were negative because they modelled each value as five consecutive outputs; every fourth output was outside the model. The interleaving is the step that was missing, not the generator.

On the source text: Colin Plumb reported in June 1998 that the KEA key-formation vector did not verify against the online transcription, and John Young’s [KEA errata page](https://web.archive.org/web/20101126204530/http://jya.com/kea-errata.htm) (16 December 1998, credited to Lewis McCarthy) lists some twenty transcription errors in the HTML copy, two of them in xa and xb. The corrected digits are the ones used here, and the values agree with the printed public keys, so the analysis stands on the specification’s own numbers.

## The seed

There is one seed, and it is the default: the program never called `srand()`. The first twenty `rand()` outputs of a fresh process became the test vector. What the stage-1 analysis had treated as four seeds were four points on one orbit:

| rand() state | hex | position in the stream |
| --- | --- | --- |
| 822234842 | 31024EDA | three steps before the default state (never reached by the program) |
| 1755197195 | 689E2F0B | two steps before |
| 1798410728 | 6B3191E8 | one step before |
| 1 | 00000001 | the default state; call 1 produces 41C67EA6 |

The round-robin dealing, not multiple seedings, is why the four values fall in four residue classes mod 4: every fourth output of an LCG with a ≡ 1 (mod 4) and c ≡ 0 (mod 4) over 2³¹ keeps the low two bits of its starting point, and the four starting points 41C67EA6, 167EB0E7, 2781E494, 446B9B3D end in 10, 11, 00, 01. The dealing order ra, rb, xa, xb is the order the program generated the four quantities, interleaved; whether that was one loop over four buffers or four calls to a routine that draws a word at a time cannot be told from the data.

The earlier negative searches over the three “unexplained seeds” (chaining, spec words, time transforms, small-seed ancestry) were searches for structure that was not there in the form assumed; they are superseded, not contradicted. The one that would have found it — asking whether the seeds were consecutive outputs of a known generator — was the audit question of what a solver would have tried first.

## What the generator does not produce: B-163 and the FIPS 186 example values

The NIST B-163 seed (85E25BFE 5C86226C DB12016F 7553F9D0 E693A268) is the one NIST curve seed Anthropic’s result left unexplained, and the FIPS 186 Appendix 5 example SEED (D5014E4B …) and XKEY (BD029BBE …) are NSA-supplied DSA example values of 1994 with no stated origin. None of the three is `rand()` output. Directly: `rand()` returns values below 2³¹, and each of the three has words with the top bit set, so the words would have to be a 31-bit output packed with an extra bit. Under both readings of that (low 31 bits, top 31 bits), in both word orders, no two consecutive words of any of the three are `rand()` states at any stride up to 2¹⁶ of each other, and none of the fifteen words appears in the first 2²⁴ outputs from the default state. The same holds for the stage-1 composite generator under every packing that has explained other NSA values (masked 32-bit words, top byte and top 16 bits by lattice at nine offsets, low byte and low 16 bits as streams, contiguous 31-bit words, each forward, byte-reversed and bit-reversed). The method’s lesson applies, not its generator: these three values, if they came from a library generator at all, came from one with 32-bit or wider output.

The interleaving lesson was then applied to the three values with planted controls, and is also negative. For the LCG family (drand48/Java, ANSI C mod 2³² and mod 2³¹, MSVC, Borland, VAX 69069, Numerical Recipes ranqd1, Knuth MMIX, Cray RANF), every k-th output is itself an LCG with constants (Aᵏ, C·(1+A+…+Aᵏ⁻¹)), so the truncated-LCG lattice was run at strides 1–32 over 8-bit, 16-bit and 32-bit packings at every output window, in forward, byte-reversed and bit-reversed form: no solution. For MT19937 (1998 and 2002 initialisations) and glibc `random()`, which have no stride shortcut, seeds of every second from 1995 to 1999 and 0 to 2²⁰ were run and the first forty outputs searched for the five words at strides 1–8, either word order, either byte order: no hit.

The KEA specification’s own p and q were also checked against the same `rand()` stream, since DSS generation needs a 160-bit SEED and q = (SHA-1(S) ⊕ SHA-1(S+1)) | 2¹⁵⁹ | 1 is testable without the counter. No five outputs of the unseeded stream within the first 2²⁰, at strides 1–8 in either word order, nor any byte packing, nor five consecutive outputs after `srand(t)` for every second from 1993 to mid-1998, gives q (planted controls found). The parameters were made some other way, or with a seeded run, or by a different program.

What the three do share with each other is noted for completeness: their 32-bit-word top bits (bit 31) read 1 0 1 0 1 in all three, and no word of the fifteen has both of its top two bits clear (bit 30 reads 0 1 1 1 1 in B-163 and XKEY, 1 1 0 1 1 in SEED). The odds of three independent values agreeing at those five positions are about 1 in 1,000, but the agreement across all 160 bit positions is exactly at chance (41 of 160; pairwise Hamming distances 73–83), and the pattern was noticed after the fact. It is recorded as a coincidence to watch, not a finding.

## Significance and limits

**Security: none.** The exponents in a published test vector are public by definition; no fielded key is affected, and KEA has been withdrawn from use for two decades. Nothing here bears on the strength of SKIPJACK, KEA or DSA.

**History of practice.** The NSA’s own worked example for its 1998 declassification was produced by a C program that drew its “random” exponents from the library’s `rand()` and never seeded it. Combined with Anthropic’s finding that the NIST curve seeds of 1997–98 came from `lrand48` seeded by the clock, two independent NSA artefacts of the period now show the same working habit: the C library’s generators, 31-bit outputs stored in 32-bit words, no hashing or whitening, and here not even a seed. That is evidence about how these numbers were made in general, which is the substance of the provenance question. It also makes the once-common assumption that such material came from classified hardware randomness less likely for example values: the Capstone chip did carry a noise-source RNG, and it was not used for this.

**For the open NIST questions.** `rand()` is now a tested and excluded source for B-163 and the FIPS 186 example values. The transferable finding is the interleaving: a value need not be consecutive outputs of its generator, because a program generating several quantities at once deals one stream among them. Sweeps that model a target as consecutive outputs — including the ones run here against B-163 — miss that case, and a stride parameter costs little to add.

**Limits.** The program itself is not recovered, only its generator, seed and dealing order; the `rand()` variant is the one that returns the full 31-bit state from default state 1. That is not a single lineage: 4.1–4.3BSD and descendants (SunOS 4, 4.4BSD, NeXTSTEP), Ultrix, and DEC C on OpenVMS (documented as `next = next * 1103515245 + 12345; return next & RAND_MAX` with RAND_MAX = 2³¹−1, bit-identical output) all produce it. Excluded are glibc's rand(), which is the additive random() by default; the C standard's sample code, which returns (next/65536) % 32768; and SVR4 and its descendants (Solaris 2, HP-UX, AIX), which return (x >> 16) & 0x7fff. So the vector names a rand() family rather than an operating system, and suggests either a BSD- or VMS-era machine still in use in 1996–98 or a program written earlier. A web search cannot prove priority, and the claim made is “no prior report found”.

## Prior work

Anthropic’s Frontier Red Team (16 October 2026) showed that the NIST P-192 to P-521 seeds, five ANSI X9.62 prime-curve seeds and the B-233, B-283, B-409 and B-571 seeds are outputs of lrand48 seeded with Unix timestamps, after noticing that four binary-curve seeds had a zero top bit in all twenty 32-bit words; the result claimed Filippo Valsorda’s 2023 bounty, which he verified independently. The present note applies the same top-bit observation to a different artefact and recovers a different generator; it is not an extension of their code and overlaps it only in method.

The KEA test-vector values have circulated since 1998 — Cryptome’s and Matt Curtin’s transcriptions of the specification, [Colin Plumb’s June 1998 implementation report](https://diswww.mit.edu/bloom-picayune/crypto/2854) on the cryptography list, the [December 1998 errata notice](https://diswww.mit.edu/bloom-picayune/crypto/3820), course material and library test suites — always as inputs for checking KEA implementations. The sequence 1103527590, 377401575, 662824084, … is itself famous as the output of an unseeded `rand()`, and 1103527590 = 0x41C67EA6 is the last word of ra in plain sight on page 19. A search for the four values, for the stage-1 constants and for any analysis of randomness in the KEA or SKIPJACK test vectors found no prior report connecting them. Peter Gutmann’s description of the Fortezza card’s RNG describes the fielded hardware, not the software that produced this vector.

## Reproduction

The following Python regenerates the four values from nothing and asserts them against the specification; it needs only the standard library. The two-stage derivation (per-value solve, then the `rand()` chain) is in `kea/lcg_identify.py` in the author’s seed-provenance repository.

```python
M = 1 << 31
V = {'ra': 0x6201dd56237c228a3f54bc7e794bdf3241c67ea6,
     'rb': 0x52bfa1d72f1cf0fb0ff6d5df15fb7483167eb0e7,
     'xa': 0x62319ac47de145180abd322c59e2b6002781e494,
     'xb': 0x63decdad4487eb7131dff4f51cfbae39446b9b3d}

x = 1                                   # rand() never seeded
words = {k: [] for k in V}
for call in range(20):
    x = (1103515245 * x + 12345) % M     # ANSI C rand(), full state returned
    words[['ra', 'rb', 'xa', 'xb'][call % 4]].append(x)

for k, v in V.items():
    assert sum(words[k][i] << (32 * i) for i in range(5)) == v, k
print('all four KEA exponents regenerated from rand() with default seed 1')

# the stage-1 composite generator is rand() four times
a = 1103515245
assert pow(a, 4, M) == 0x6E067F11
assert 12345 * (1 + a + a*a + a**3) % M == 0x56651C2C
```

Expected output: the one line above, with no assertion failure.

## References

- National Security Agency, *SKIPJACK and KEA Algorithm Specifications*, Version 2.0, 29 May 1998. Annex III.B (p. 19) carries the KEA test vector. Transcription: [Cryptome](https://cryptome.org/jya/skipjack-spec.htm).
- Anthropic Frontier Red Team, [“Claude reveals ECDSA curve origins”](https://www.anthropic.com/research/ecdsa-curve-origins), 16 October 2026.
- F. Valsorda, [“Announcing the $12k NIST Elliptic Curves Seeds Bounty”](https://words.filippo.io/seeds-bounty/), 5 October 2023; “The NIST Elliptic Curves Seeds Bounty Has Been Claimed”, 16 October 2026.
- NIST, *Capstone Chip Technology*, 30 April 1993 (the chip’s functions, including “a general purpose, random number generator which uses a pure noise source”); archived at [cypherpunks.venona.com](https://cypherpunks.venona.com/date/1995/09/msg01636.html).
- P. Gutmann, on the Fortezza RNG design, cryptography list, 21 February 2008; archived at [diswww.mit.edu](https://diswww.mit.edu/bloom-picayune/crypto/115544).
- C. Plumb, KEA key-formation implementation notes, cryptography list, 1998; archived at [diswww.mit.edu](https://diswww.mit.edu/bloom-picayune/crypto/2854).
- NIST, FIPS 186, *Digital Signature Standard*, 1994, Appendix 2 (parameter generation) and Appendix 5 (example values).
- NIST SP 800-17, *Modes of Operation Validation System (MOVS)*, 1998, Appendix B (SKIPJACK known-answer tests); [nvlpubs.nist.gov](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-17.pdf).
