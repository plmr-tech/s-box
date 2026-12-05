# Sources (not redistributed here, for copyright reasons)

Standards, RFCs, papers and reference implementations used by this project are
**not** included in the repository. Download them from the links below; the
project code only references them.

## Standards and RFCs
- GOST R 34.12-2015 "Block ciphers" (Kuznyechik/Magma):
  https://tc26.ru/standard/gost/GOST_R_3412-2015.pdf
- GOST R 34.13-2015 "Modes of operation of block ciphers":
  https://tc26.ru/standard/gost/GOST_R_3413-2015.pdf
- RFC 7801 — GOST R 34.12-2015: Block Cipher "Kuznyechik":
  https://www.rfc-editor.org/rfc/rfc7801.txt

## Papers
- Biryukov, Perrin, Udovenko, "Reverse-Engineering the S-Box of Streebog,
  Kuznyechik and STRIBOBr1", EUROCRYPT 2016 — IACR ePrint 2016/071.
- Perrin, "Partitions in the S-Box of Streebog and Kuznyechik", ToSC 2019(1)
  — IACR ePrint 2019/092. (TKlog; Appendix E has the SAGE script for π.)
- Perrin, Udovenko, "Exponential S-Boxes: a Link Between the S-Boxes of BelT
  and Kuznyechik/Streebog", ToSC 2016(2):
  https://orbilu.uni.lu/bitstream/10993/29887/1/exponential.pdf
  (Appendix A has the SAGE script for the BelT H.)
- Stănică, Dutta, Mandal, "Extended Differential Cryptanalysis of Kuznyechik",
  arXiv:2507.02181 (2026). (Extended differential; the values 64/33/21.)

## Reference implementations (used to cross-check the S-box tables)
- BelT (C): https://github.com/Daeinar/belt
- BelT (TypeScript): https://github.com/li0ard/belt
- Official BelT specification: https://github.com/bcrypto/belt

## S-box tables in the code
The π values (`src/dilithium/sbox.py`) are taken from RFC 7801 §4.1.
The BelT H values (`src/dilithium/belt_sbox.py`) were cross-checked against the
two implementations above. Both tables are published parameters of national
standards.
