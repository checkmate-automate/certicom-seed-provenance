# Source register

Inputs the analysis rests on, where each came from, and what it establishes. Retained copies are listed with SHA-256; items marked "to add" need the author's citation or checksum before publication.

| ID | Source | Location / retrieval | Establishes |
|---|---|---|---|
| S001 | Certicom ECC Challenge, curve parameter list | https://www.certicom.com/content/certicom/en/curves-list.html (retrieved 21 Dec 2026, transcribed by hand into audit/public_challenge_audit/curves.tsv and data/challenge.tsv; page not retained) | Challenge seeds, field polynomials, a, b, base points, orders |
| S002 | Certicom ECC Challenge document, 10 Nov 2009, §3.1.4, §3.2.4, §6.1 | https://www.certicom.com/content/dam/certicom/images/pdfs/challenge-2009.pdf (retrieved 21 Dec 2026; checksum of the copy used to be added by the author) | Ten published solutions used as the solvability control; challenge status |
| S003 | Challenge status page | https://certicom.com/en/the-certicom-ecc-challenge (retrieved 21 Dec 2026) | Which challenges are solved |
| S004a | GEC 2, Certicom, Version 0.2, August 1999 (TeX stamp 1999.08.30; often cited as September 1999) | author's copy gec2.ps | Example scalars; co-authored by M. Qu, whose name is the ASCII marker inside 93 of the 108 seed roles |
| S004 | SEC 2 v1 (Sep 2000) and v2 (Jan 2010), Certicom/SECG | https://www.secg.org/SEC2-Ver-1.0.pdf, https://www.secg.org/sec2-v2.pdf | sect*/secp* seeds; sect163r2 seed (v1 only); normal-basis note |
| S005 | Standard-curve parameters via OpenSSL 3.5.5 ecparam | data/standards_openssl.csv (generated 20 Dec 2026) | a, b, G, order, seed for every named curve OpenSSL carries |
| S006 | ANSI X9.62-1998 Annex J binary examples (c2pnb/c2tnb/c2onb), incl. the four optimal-normal-basis examples | ANSI X9.62-1998 (print; the ONB example values are in data/normal_basis.tsv) | X9.62 example seeds; identity of c2tnb/c2pnb examples with ECC2-163/191/238/353 |
| S007 | WTLS curve table | WAP WTLS specification 11 Feb 1999 (SPEC-WTLS-19990211), Appendix A | Assigned numbers 1–9 (2 unassigned); number 7 is secp160r1 in this edition, whereas OpenSSL's wtls7 alias is secp160r2 (later edition); see data/SEEDS_NOTE.md |
| S008 | garlonicon and vjudeu, bitcointalk thread 5469657 (2023–2024) | https://bitcointalk.org/index.php?topic=5469657 | Prior conjecture of seed recycling; sect131r1→r2 transformation; challenge-seed corpus; cross-role reuse |
| S009 | K. Hamadeh, certicom-generators, commit 02d2d84f4f42727bcb9cb923589fdb4858cc8d36 (19 Oct 2026) | https://github.com/khalid-hamadeh/certicom-generators | Generator-point recycling in the same families |
| S010 | Brian Smith, gist `SECG-Curve-Seeds.txt` (forked copy dated 23 Feb 2020 at gist.github.com/daedalus/5128a73efb3baf5520795cb2c45129fb); DiSSECT project, V. Sedláček, V. Suchánek, A. Dufka, M. Sýs, V. Matyáš, AFRICACRYPT 2022, ePrint 2022/943, https://dissect.crocs.fi.muni.cz | https://gist.github.com/briansmith (original); https://eprint.iacr.org/2022/943 | Earlier notice of the MinghuaQu marker (Smith); standard-curve seed database (DiSSECT) |
| S011 | S. Weis, "How were the NIST ECDSA curve parameters generated?", September 2023 | https://saweis.net/posts/nist-curve-seed-origins.html | Prior examination of the seed families; X9.62 binary seeds tabulated; MinghuaQu marker identified |
| S012 | Anthropic, "Claude reveals ECDSA curve origins", 16 Oct 2026 | https://www.anthropic.com/research/ecdsa-curve-origins | NIST/X9.62 prime seeds as lrand48 output; cited for §3.6 |

## Checksums of shipped input files

| File | SHA-256 |
|---|---|
| `data/seeds.csv` | 2b9db295bb08226373b2fc77ecc4c357dd3be2a79f6b4c04c163c6cd8b6d6768 |
| `data/targets.csv` | 3862a3985618c11b5dc6b529c6610f6b8b3a57ccbf06298b76ac305db71cab4b |
| `data/challenge.tsv` | ddda1834e079aa087b1e3d7c531c34236e881f727b012316593d77d08d63e407 |
| `data/normal_basis.tsv` | 2c6921e5d1562824f82647252d5498a1e628ee84cf5f86fc8345a45f569d2c28 |
| `data/prime_b.tsv` | ef719cbbc137a797a475ed8ebf0977f863761c7e181bb187049226155e197ea0 |
| `data/standards_openssl.csv` | b95646abcf9686a5762db0d2050d06c0fa88df2c456c75d68b7ab63399019e74 |
| `data/nist_seed_sweep.csv` | b6b633650f099667497cc2ff18bbe363cda10b406c104fb74f87cb80b2bb4a66 |
| `audit/public_challenge_audit/curves.tsv` | 8d506fb35e32fbe24683cee33bc130614a69aefa64d41e7518d340303ae336cd |
| `audit/control_study/challenge.tsv` | ddda1834e079aa087b1e3d7c531c34236e881f727b012316593d77d08d63e407 |
| `audit/control_study/controls.tsv` | 4226cddd7ecb4a2a58dff14426810d24db0dcf7b7b65abd582da0e722a2ae645 |
| `audit/control_study/unsolved.tsv` | 8d506fb35e32fbe24683cee33bc130614a69aefa64d41e7518d340303ae336cd |
