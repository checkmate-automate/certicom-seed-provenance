Certicom transfer test, ECC2-97. Run from extracted directory.
Sources: https://www.certicom.com/en/curves-list ; https://www.certicom.com/content/dam/certicom/images/pdfs/cert_ecc_challenge.pdf (section 3.1.4).
Frozen test: see certicom_transfer_plan.txt. Known endpoint, not blinded. We tested the cofactor-two, subgroup length, non-anomalous and MOV>20 criteria; no claim that they exhaust all possible historical criteria. Both eligible orders have Lucas primality certificates and MOV>1024. The starting seed and all-offset order are hypotheses. The independent earlier eligible seed falsifies that particular first-success rule for the selected starting condition.
Build on x86-64 with carryless multiplication support, C++17, OpenSSL headers/libcrypto, Python and SymPy:
  g++ -O3 -march=native -std=c++17 certicom_schoof97.cpp -o certicom_schoof97
  g++ -O3 -std=c++17 certicom_bsgs97.cpp -lcrypto -o certicom_bsgs97
  python certicom_transfer_test.py
  python certicom_transfer_verify.py
Point counts use Schoof residues, CRT, the Hasse bound and unique annihilator search with BSGS. Published ECC2-97 count is the positive control. Both eligible counts were repeated with 29 instead of 23 in the CRT. Research code, not independently audited. Certificate verification uses integer arithmetic only (certificate construction uses SymPy).
