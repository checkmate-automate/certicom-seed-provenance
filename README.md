# Recycled seeds: provenance of Certicom's elliptic-curve parameters

Reproduction code, data and figures for the paper *Recycled seeds: provenance
of Certicom's elliptic-curve parameters* (A. Monks, 2026).

The paper confirms, with bit-exact witnesses, that Certicom's "verifiably
random" elliptic curves — the ANSI X9.62 (1998) binary examples, the SEC 2
(2000) curves, and the 1997 Certicom ECC Challenge — were **not seeded
independently**. Across 108 published 160-bit seed roles (102 distinct values)
the same base strings recur as exact copies, as small integer increments along
a shared SHA-1 chain, and as hand-edited siblings. Every relationship reported
is a deterministic witness (equal integers, equal SHA-1 inputs, or shared bit
runs far longer than chance allows), not a statistical score.

These provenance findings do not themselves demonstrate a cryptographic
weakness. A control on the ten *solved* challenges (where the private key is
public) finds **no seed-to-key relation among the tested candidate families**,
and the same inexpensive tests find none on the four unsolved challenges. That
disproves the particular families tested; a null result over a finite candidate
set is not a proof of independence. See the paper for the full argument.

All 108 seed roles derive from their published seed, and
`data/own_derivations.csv` records how each one does. For the five NIST
pseudorandom binary curves (`sect163r2`, `sect233r1`, `sect283r1`, `sect409r1`,
`sect571r1`) that is not a direct comparison: FIPS 186-2 and FIPS 186-4 give the
SEED and the SHA-1 output *b* in the **Gaussian normal basis** and print the
polynomial-basis coefficient separately, so the hash-derived value is a
normal-basis element and must be converted before it can equal the published
coefficient. `code/basis.py` builds the change-of-basis matrix from the top row
tabulated in FIPS 186-4 Appendix D.10 and converts; those rows are marked
`normal_basis` and carry both the derived normal-basis value and its
polynomial-basis encoding. The conversion is checked independently of any curve
value: each matrix closes under squaring, the basis sums to one, every basis
vector round trips, 100 random elements per field satisfy the squaring
isomorphism, and the m=163 matrix reproduces the four published normal/
polynomial coordinate pairs in FIPS 186-4 D.1.3.1.1-2.

## Prior work

The recycling itself was conjectured and substantially worked out before this
paper. **garlonicon and vjudeu** (bitcointalk thread 5469657, 2023–2024)
proposed that Certicom's seeds were reused, worked the sect131r1 → sect131r2
transformation, assembled the challenge-seed corpus and set the cross-role
reuse side by side; this paper verifies those observations and extends them.
**S. Weis** (September 2023, "How were the NIST ECDSA curve parameters generated?", saweis.net/posts/nist-curve-seed-origins.html) examined the same seed families, tabulated the X9.62 binary-curve seeds and identified the `MinghuaQu` ASCII marker in them; his post prompted Valsorda's bounty.
**K. Hamadeh** (2026, `github.com/khalid-hamadeh/certicom-generators`, commit
02d2d84f) showed the matching recycling of *generator points*; this repository
is the seed-level counterpart. The ASCII marker `MinghuaQu` inside the seeds
was noted earlier by Brian Smith (gist `SECG-Curve-Seeds.txt`, before Feb 2020) and by the DiSSECT project (Sedláček et al., AFRICACRYPT 2022; dissect.crocs.fi.muni.cz). The marker itself is the name of Minghua Qu, a Certicom
researcher and co-author of GEC 2, whose worked-example scalars are the subject of the companion
note [*Recycled Secrets*](https://github.com/checkmate-automate/recycled-scalars). What is new here is the
bit-exact SHA-1-chain derivations (e.g. ECC2-97's seed = c2tnb359v1's seed + 2
on the same block chain), the 46-cell sect131 point-count census with the
ECC2-97 transfer test, and the key-recovery solvability control.

## What's here

```
code/      analysis scripts (Python; C++ for binary-field point counting); every script reads
           and writes data/ (binaries are built beside their sources)
data/      inputs (seed/target corpus) and generated outputs (edge lists, graph, censuses)
figures/   Figure 1 (exact graph) and Figure 2 (expanded graph), SVG + PNG, written by render_graph.py
audit/     the challenge-solvability control and public-challenge audit (paper §3.7); self-contained
evidence/  source register with URLs, retrieval dates and checksums
tests/     run_controls.sh — rebuilds every output and asserts it equals the shipped file,
           and self-tests the change of basis in code/basis.py
results/   manifest of retained outputs
```

## Map to the paper

| Paper section | Produced / checked by |
| --- | --- |
| §2 corpus, §3 overview | `code/build_graph.py` → `data/seeds.csv`, `data/targets.csv`, `data/all_pair_differences.csv` |
| §3.1–3.3 identities, increments, cross-role reuse | `code/build_graph.py` → `data/near_seed_edges.csv`, `data/cross_hash_edges.csv`, `data/shared_blocks.csv` |
| §3.4 end-edited siblings | `data/flank_edges.csv`, `data/edge_edit_matches.csv`; `code/certicom_cross_scan.py` |
| §3.5 sect131 grid, cardinality cross-check | `code/pari_count_check.py`; `code/sect131_counting/` (`certicom_neighbourhood.py` → `certicom_torsion5.py` → `certicom_replay.py` + C++ sieve/Schoof/BSGS; `certicom_exact_count.py` for the full-offset loop) |
| §3.2 / §3.5 ECC2-97 transfer | `code/ecc2_97_transfer/` |
| §3.6 negative results | `code/certicom_hash_search.py`, `code/certicom_provenance.py` (lattice helpers in `code/nist_helpers/`) |
| §3.7 solvability control | `audit/control_study/`, `audit/public_challenge_audit/` |
| Figures 1–2 | `code/render_graph.py` → `figures/` |

## Reproduce

Python 3 with the packages in `requirements.txt` (SymPy, NetworkX, lxml,
cypari2); PARI/GP development headers for cypari2, used by the independent
cardinality cross-check; a C++17 compiler with OpenSSL (and carry-less multiply
support) for the binary-field point counting; `openssl` on PATH; `rsvg-convert`
(librsvg) for the PNG figures. Tested with Python 3.13, g++ 13, OpenSSL 3.0,
SymPy 1.14, NetworkX 3.6.1, lxml 6.2.

NetworkX and lxml are both pinned because `data/provenance.graphml` is compared
byte for byte by `tests/run_controls.sh`: `nx.write_graphml` dispatches to lxml
when it is installed and to ElementTree, which indents differently, when it is
not, and NetworkX 3.7 serialises GraphML differently again.

`sh tests/run_controls.sh` rebuilds everything that takes under about ten
minutes and asserts each output equals the file shipped in `data/`, `audit/` or
`figures/`; it exits non-zero on the first mismatch. By hand:

```bash
cd code
python build_graph.py > ../data/results.txt     # provenance graph, edge lists, GraphML/DOT
python render_graph.py                           # figures/figure1_*.svg/png, figure2_*.svg/png
python certicom_provenance.py > ../data/certicom_provenance_results.txt
python certicom_hash_search.py > ../data/certicom_hash_search_results.txt
python certicom_cross_scan.py  > ../data/certicom_cross_scan_results.txt

# sect131 grid (paper §3.5): neighbourhood -> torsion sieve -> replay census
cd sect131_counting
g++ -O3 -march=native -std=c++17 certicom_sieve.cpp  -o certicom_sieve
g++ -O3 -march=native -std=c++17 certicom_schoof.cpp -o certicom_schoof
g++ -O3 -std=c++17 certicom_bsgs.cpp -lcrypto -o certicom_bsgs
python certicom_neighbourhood.py && (cd .. && python certicom_torsion5.py)
python certicom_replay.py        # data/certicom_replay.csv: 46 rows, 2 prime-subgroup cells
python certicom_exact_count.py   # data/certicom_exact_counts.csv (longer)

# ECC2-97 transfer (paper §3.2 / §3.5)
cd ../ecc2_97_transfer
g++ -O3 -march=native -std=c++17 certicom_schoof97.cpp -o certicom_schoof97
g++ -O3 -std=c++17 certicom_bsgs97.cpp -lcrypto -o certicom_bsgs97
python certicom_transfer_test.py && python certicom_transfer_verify.py

# challenge solvability control (paper §3.7)
cd ../../audit/public_challenge_audit
python make_candidates.py && python provenance_check.py
c++ -O3 audit.cpp -lcrypto -o audit && ./audit curves.tsv candidates.txt
cd ../control_study && python test.py
```

`code/pari_count_check.py` is the independent cardinality cross-check: it recomputes every
order in `certicom_exact_counts.csv`, `certicom_replay.csv` and `certicom_transfer_results.csv`
with PARI's `ellcard` (77 curves) and asserts agreement with the project's own Schoof/BSGS
pipeline; it runs inside `tests/run_controls.sh`. `code/certicom_full_count.py` does the same
through Sage (which itself calls PARI) for anyone who prefers that route; its output is not
shipped.

## Provenance of the inputs

- Standard-curve parameters: OpenSSL 3.5.5 `ecparam` extraction, plus the four
  X9.62 optimal-normal-basis examples and the SEC 2 v1 `sect163r2` seed.
- Challenge parameters: the official Certicom ECC Challenge Curves List.
- The ASCII marker `MinghuaQu` was previously noted by Brian Smith and the DiSSECT
  project; the generator-point recycling in the same families is K. Hamadeh's
  2026 work. This repository is the seed-level counterpart.

## Notes

- Point counters here are research code, validated against published orders, not
  audited libraries. Composite verdicts carry explicit divisors; eligible orders
  carry primality certificates (`data/certicom_transfer_prime_certificates.json`).
- The NIST-side material referenced in §3.6 (srand48 inversion, B-163) is in the
  companion repository [`b163-provenance`](https://github.com/checkmate-automate/b163-provenance); the two lattice helpers
  `certicom_provenance.py` imports are included under `code/nist_helpers/`.
- No private-key, backdoor, or weakness claim is made or supported.

## License

MIT for the code and text written for this repository — see `LICENSE` and `LICENSE_NOTE.md` for the third-party parameters and documents it uses.

## KEA test vector (`kea/`)

A separate result reached through the same provenance methods: the four 160-bit exponents in the NSA's 1998 SKIPJACK/KEA
test vector are the first twenty outputs of an unseeded full-state `rand()` (4.xBSD, SunOS 4, Ultrix, DEC C on OpenVMS all share it), dealt round-robin one 32-bit word per call.
`kea/lcg_identify.py` derives and asserts it (stage 1: per-value LCG solve; stage 2: the rand() chain); `kea/KEA-rand-note.pdf`
is the write-up; `kea/qseed/` tests the KEA DSS seed against the same stream (negative). No security impact.
