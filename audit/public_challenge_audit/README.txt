Certicom public challenge audit, 21 December 2026 (Melbourne date).
Source: https://www.certicom.com/content/certicom/en/curves-list.html
Status: https://certicom.com/en/the-certicom-ecc-challenge
Parameters manually transcribed and checked against the curve equation and published subgroup orders. Prior seed and target corpus included for reproducibility. The four challenges are public, explicitly published as discrete-logarithm problems. No live wallet or third-party system was targeted.
Tests: group membership, subgroup annihilation, OpenSSL group check, SymPy primality tests (not deterministic certificates), Hasse interval, anomalous check and embedding degrees up to 10000. Test 1360 nonzero corpus-derived integers and their negations per curve, reduced mod n (possible duplicates after reduction), plus bounded BSGS 0 <= d < 2^32 and negative equivalent. Synthetic scalar 1234567 verified by the BSGS routine for each challenge. For ECC2K-130, test all 131 Frobenius iterates of the base point and their negatives. Verify hash-derived prime coordinates; binary pre-cofactor x values reproduced, final binary point cofactor mapping not independently checked in this round. No private scalar recovered. Tests are restricted to specified hypotheses; not a general security proof.
Reproduce in this directory:
python make_candidates.py
python provenance_check.py
c++ -O3 audit.cpp -lcrypto -o audit
./audit curves.tsv candidates.txt
Dependencies: Python 3, SymPy, C++ and OpenSSL development libraries with GF2m support.
