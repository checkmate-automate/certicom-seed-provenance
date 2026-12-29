# Results manifest

Retained outputs, the script that produces each, and SHA-256 prefix. Files marked "earlier assembly" are inputs assembled during the research and kept as shipped; `tests/run_controls.sh` regenerates and checks everything else.

| File | Produced by | SHA-256 |
|---|---|---|
| `data/results.txt` | `code/build_graph.py` | b1d1fd1bbc8277aa… |
| `data/provenance.graphml` | `code/build_graph.py` | e33af5ed77895057… |
| `data/provenance.dot` | `code/build_graph.py` | 0a66a1f7f2cbf44e… |
| `data/near_seed_edges.csv` | `code/build_graph.py` | c41ed1259ff434b7… |
| `data/cross_hash_edges.csv` | `code/build_graph.py` | b1210c046f418350… |
| `data/shared_blocks.csv` | `code/build_graph.py` | c4d53b9104946990… |
| `data/flank_edges.csv` | `code/build_graph.py` | c1ba4260e7b831f2… |
| `data/edge_edit_matches.csv` | `code/build_graph.py` | 6fc449870d6e6825… |
| `data/components.csv` | `code/build_graph.py` | 3fd6c6ee8eaafeeb… |
| `data/all_pair_differences.csv` | `code/build_graph.py` | 0fe8c63696e2c1aa… |
| `data/own_derivations.csv` | `code/build_graph.py` | 8846b3c16f7f03a7… |
| `figures/figure1_exact_provenance.svg` | `code/render_graph.py` | 72e99e333aee8e99… |
| `figures/figure2_expanded_provenance.svg` | `code/render_graph.py` | 41567821d39b9147… |
| `figures/figure1_exact_provenance.png` | `code/render_graph.py (rsvg-convert)` | ebc4a7c8f3910345… |
| `figures/figure2_expanded_provenance.png` | `code/render_graph.py (rsvg-convert)` | 27f538bfe4c9267e… |
| `data/certicom_seed_structure.csv` | `code/certicom_provenance.py` | 8261d696e30628f8… |
| `data/certicom_provenance_results.txt` | `code/certicom_provenance.py` | 6c7b9178e32905b7… |
| `data/certicom_hash_search_results.txt` | `code/certicom_hash_search.py (timing line varies)` | 431f91b52bce1dc4… |
| `data/certicom_cross_scan_results.txt` | `code/certicom_cross_scan.py` | 24d8c41a68263aba… |
| `data/certicom_neighbourhood.csv` | `code/sect131_counting/certicom_neighbourhood.py` | 4dbe6c96065719f1… |
| `data/certicom_neighbourhood_sieved.csv` | `code/certicom_torsion5.py` | 2615160f8feedaf8… |
| `data/certicom_replay.csv` | `code/sect131_counting/certicom_replay.py` | 3bfd317680715a36… |
| (cross-check) | `code/pari_count_check.py`: all 77 retained orders agree with PARI ellcard (27 Dec 2026) | - |
| `data/certicom_exact_counts.csv` | `code/sect131_counting/certicom_exact_count.py (from certicom_full_offset_loop.csv)` | 72a5455b8f13aa64… |
| `data/certicom_complete_grid.csv` | `earlier assembly of the 46-cell grid (see certicom_count_README.txt)` | f90c06cbe74fd224… |
| `data/certicom_all_offsets.csv` | `earlier assembly (see certicom_count_README.txt)` | 4571741071921c87… |
| `data/certicom_full_offset_loop.csv` | `earlier assembly (see certicom_count_README.txt)` | bc0e66dc241ea81c… |
| `data/certicom_transfer_results.csv` | `code/ecc2_97_transfer/certicom_transfer_test.py` | a2de7da42dabdc6c… |
| `data/certicom_transfer_prime_certificates.json` | `code/ecc2_97_transfer/certicom_transfer_verify.py` | 4156bd147706e1f7… |
| `data/certicom_transfer_verify_results.txt` | `code/ecc2_97_transfer/certicom_transfer_verify.py` | 85a7e7642455413a… |
| `audit/public_challenge_audit/candidates.txt` | `make_candidates.py` | 1a1da3b1168c1f1e… |
| `audit/public_challenge_audit/provenance_results.txt` | `provenance_check.py` | fdc4f12e54ba542c… |
| `audit/public_challenge_audit/results.txt` | `audit (C++)` | 0d17ffa5a2dc2a20… |
| `audit/control_study/results.csv` | `test.py` | 4c8e230df8cdd170… |
| `audit/control_study/additional_target_tests.csv` | `extra.py` | 5f40a51859862342… |
| `audit/control_study/documentation_check.csv` | `extra.py` | f7c83970421fd952… |
| `audit/control_study/linked_counter_paths.csv` | `extra.py` | d637f2b5e8077be2… |
| `audit/control_study/raw_point_verification.csv` | `extra.py` | 490c7acf23d667bb… |
