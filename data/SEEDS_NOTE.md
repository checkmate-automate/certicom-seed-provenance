`seeds.csv` holds 108 seed roles (one per document occurrence of a 160-bit seed in a curve, base-point
or challenge role) covering 102 distinct values; the six repeats are the same value appearing in more
than one standard or role and are kept as separate rows because that reuse is itself a result.
Deduplicate on the `seed` column for unique values. `nist_seed_sweep.csv` is the NIST/X9.62 sweep
table that `code/certicom_provenance.py` filters for the MinghuaQu marker.

WTLS aliases: the `wap-wsg-idm-ecid-wtls*` names in `seeds.csv` and `standards_openssl.csv` are
OpenSSL's, which follow a later WTLS edition. The 11 Feb 1999 WTLS specification assigns number 7
to the 160-bit prime curve with p = 2^160 − 2^31 − 1 and seed 1053CDE4… (secp160r1); OpenSSL's
wtls7 is secp160r2 (seed B99B99B0…). Any statement about which curves the 1999 WTLS carried must
use the 1999 table (numbers 1, 3, 4, 5, 6, 7, 8, 9: sect113k-type basic curve, sect163k1,
sect113r1, c2pnb163v1, secp112r1, secp160r1, secp112r2, secp160k1-type), not the OpenSSL aliases.
