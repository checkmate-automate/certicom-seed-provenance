#!/bin/sh
# Rebuilds every output that takes under ~10 minutes and asserts it equals the shipped file. Exits non-zero on first failure.
set -eu; cd "$(dirname "$0")/.."; ROOT=$(pwd)
fail(){ echo "FAIL: $1"; exit 1; }
same(){ cmp -s "$1" "$2" || fail "$3 differs from shipped ($1)"; echo "  ok: $3"; }
T=$(mktemp -d)
echo "== normal-to-polynomial change of basis (basis.py): FIPS 186-4 D.10 matrices"
(cd code && python3 basis.py) | tail -n 1 | grep -q '^BASIS CHECKS PASSED$' || fail "basis.py self-test"
echo "  ok: five matrices close under squaring, basis vectors round trip, published coordinate controls"
echo "== provenance graph (build_graph.py)"
for f in near_seed_edges cross_hash_edges shared_blocks flank_edges edge_edit_matches components all_pair_differences seeds targets own_derivations; do cp data/$f.csv $T/; done
cp data/results.txt data/provenance.graphml data/provenance.dot $T/
(cd code && python3 build_graph.py > ../data/results.txt)
for f in near_seed_edges cross_hash_edges shared_blocks flank_edges edge_edit_matches components all_pair_differences seeds targets own_derivations; do same $T/$f.csv data/$f.csv "$f.csv"; done
python3 - <<'PY' || fail "own_derivations.csv: expected 108 roles, no unexplained failures, and five normal-basis conversions that match the published coefficient"
import csv,sys
r=list(csv.DictReader(open('data/own_derivations.csv')))
nb=[x for x in r if x['method']=='normal_basis']
sys.exit(0 if len(r)==108 and not [x for x in r if x['method']=='not_reproduced']
         and {x['parameter'] for x in nb}=={'sect163r2:b','sect233r1:b','sect283r1:b','sect409r1:b','sect571r1:b'}
         and all(x['converted']==x['published'] for x in nb) else 1)
PY
echo "  ok: 108 roles derive, 0 unexplained, 5 via the normal basis (sect163r2/233r1/283r1/409r1/571r1)"
same $T/results.txt data/results.txt results.txt; same $T/provenance.graphml data/provenance.graphml provenance.graphml
n=$(grep -c '' data/near_seed_edges.csv); [ "$n" = "16" ] || fail "near_seed_edges.csv has $n lines, expected 16"
grep -q '^c2tnb359v1:E,ECC2-97:E,2,1' data/near_seed_edges.csv || fail "ECC2-97 = c2tnb359v1 + 2 edge missing"
echo "== figures (render_graph.py)"
cp figures/figure1_exact_provenance.svg figures/figure2_expanded_provenance.svg $T/
(cd code && python3 render_graph.py > /dev/null)
same $T/figure1_exact_provenance.svg figures/figure1_exact_provenance.svg figure1.svg; same $T/figure2_expanded_provenance.svg figures/figure2_expanded_provenance.svg figure2.svg
echo "== seed structure and lattice/LCG negatives (certicom_provenance.py)"
cp data/certicom_seed_structure.csv data/certicom_provenance_results.txt $T/
(cd code && python3 certicom_provenance.py > ../data/certicom_provenance_results.txt)
same $T/certicom_seed_structure.csv data/certicom_seed_structure.csv certicom_seed_structure.csv
same $T/certicom_provenance_results.txt data/certicom_provenance_results.txt certicom_provenance_results.txt
echo "== cross-constant scan (certicom_cross_scan.py)"
cp data/certicom_cross_scan_results.txt $T/; (cd code && python3 certicom_cross_scan.py > ../data/certicom_cross_scan_results.txt)
same $T/certicom_cross_scan_results.txt data/certicom_cross_scan_results.txt certicom_cross_scan_results.txt
echo "== hash search (certicom_hash_search.py): no matches"
out=$(cd code && python3 certicom_hash_search.py); printf '%s\n' "$out" | grep -q 'matches \[\]' || fail "hash search reported a match"
echo "== sect131 neighbourhood, torsion sieve, replay census"
(cd code/sect131_counting && g++ -O3 -march=native -std=c++17 certicom_sieve.cpp -o certicom_sieve && g++ -O3 -march=native -std=c++17 certicom_schoof.cpp -o certicom_schoof && g++ -O3 -std=c++17 certicom_bsgs.cpp -lcrypto -o certicom_bsgs)
cp data/certicom_neighbourhood.csv data/certicom_neighbourhood_sieved.csv data/certicom_replay.csv $T/
(cd code/sect131_counting && python3 certicom_neighbourhood.py > /dev/null && cd .. && python3 certicom_torsion5.py > /dev/null && cd sect131_counting && python3 certicom_replay.py > /dev/null)
same $T/certicom_neighbourhood.csv data/certicom_neighbourhood.csv certicom_neighbourhood.csv
same $T/certicom_neighbourhood_sieved.csv data/certicom_neighbourhood_sieved.csv certicom_neighbourhood_sieved.csv
same $T/certicom_replay.csv data/certicom_replay.csv certicom_replay.csv
python3 - <<'PY' || fail "replay census: expected 46 rows with exactly the two published prime-subgroup cells"
import csv,sys; r=list(csv.DictReader(open('data/certicom_replay.csv'))); ok=[(x['delta'],x['marker_offset']) for x in r if x['prime_subgroup']=='True']
sys.exit(0 if len(r)==46 and ok==[('0','0'),('1','44')] else 1)
PY
echo "  ok: 46 cells, prime subgroups only at (F,0) and (F+1,44)"
echo "== ECC2-97 transfer test and certificates"
(cd code/ecc2_97_transfer && g++ -O3 -march=native -std=c++17 certicom_schoof97.cpp -o certicom_schoof97 && g++ -O3 -std=c++17 certicom_bsgs97.cpp -lcrypto -o certicom_bsgs97)
cp data/certicom_transfer_results.csv data/certicom_transfer_prime_certificates.json data/certicom_transfer_verify_results.txt $T/
(cd code/ecc2_97_transfer && python3 certicom_transfer_test.py > /dev/null && python3 certicom_transfer_verify.py > ../../data/certicom_transfer_verify_results.txt)
same $T/certicom_transfer_results.csv data/certicom_transfer_results.csv certicom_transfer_results.csv
same $T/certicom_transfer_prime_certificates.json data/certicom_transfer_prime_certificates.json certicom_transfer_prime_certificates.json
same $T/certicom_transfer_verify_results.txt data/certicom_transfer_verify_results.txt certicom_transfer_verify_results.txt
echo "== independent cardinality cross-check (PARI ellcard vs the project's Schoof/BSGS orders)"
(cd code && python3 pari_count_check.py) | tail -n 1 | grep -q 'mismatches 0$' || fail "PARI cross-check found a mismatch"
echo "== challenge audit and solvability control"
cd audit/public_challenge_audit; cp candidates.txt provenance_results.txt results.txt $T/
python3 make_candidates.py > /dev/null; python3 provenance_check.py > provenance_results.txt; c++ -O3 audit.cpp -lcrypto -o audit && ./audit curves.tsv candidates.txt > results.txt
same $T/candidates.txt candidates.txt candidates.txt; same $T/provenance_results.txt provenance_results.txt provenance_results.txt; same $T/results.txt results.txt audit_results.txt
cd ../control_study; cp results.csv $T/control_results.csv; python3 test.py > /dev/null; same $T/control_results.csv results.csv control_results.csv
cd "$ROOT"; rm -f code/sect131_counting/certicom_sieve code/sect131_counting/certicom_schoof code/sect131_counting/certicom_bsgs code/ecc2_97_transfer/certicom_schoof97 code/ecc2_97_transfer/certicom_bsgs97 audit/public_challenge_audit/audit; rm -rf "$T"
echo "ALL CONTROLS PASSED"
