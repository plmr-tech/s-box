# Источники (не перезаливаются в репозиторий из-за копирайта)

Стандарты, RFC, статьи и референс-реализации под этот проект **не включены** в
репозиторий. Скачайте их по ссылкам ниже; код проекта на них только ссылается.

## Стандарты и RFC
- ГОСТ Р 34.12-2015 «Блочные шифры» (Кузнечик/Магма):
  https://tc26.ru/standard/gost/GOST_R_3412-2015.pdf
- ГОСТ Р 34.13-2015 «Режимы работы блочных шифров»:
  https://tc26.ru/standard/gost/GOST_R_3413-2015.pdf
- RFC 7801 — GOST R 34.12-2015: Block Cipher "Kuznyechik":
  https://www.rfc-editor.org/rfc/rfc7801.txt

## Статьи
- Biryukov, Perrin, Udovenko, «Reverse-Engineering the S-Box of Streebog,
  Kuznyechik and STRIBOBr1», EUROCRYPT 2016 — IACR eprint 2016/071.
- Perrin, «Partitions in the S-Box of Streebog and Kuznyechik», ToSC 2019(1)
  — IACR eprint 2019/092. (TKlog, приложение E — SAGE-скрипт для π.)
- Perrin, Udovenko, «Exponential S-Boxes: a Link Between the S-Boxes of BelT and
  Kuznyechik/Streebog», ToSC 2016(2):
  https://orbilu.uni.lu/bitstream/10993/29887/1/exponential.pdf
  (приложение A — SAGE-скрипт для H BelT.)
- Stănică, Dutta, Mandal, «Extended Differential Cryptanalysis of Kuznyechik»,
  arXiv:2507.02181 (2026). (Extended-differential; значения 64/33/21.)

## Референс-реализации (для сверки таблиц S-box)
- BelT (C): https://github.com/Daeinar/belt
- BelT (TypeScript): https://github.com/li0ard/belt
- Официальная спецификация BelT: https://github.com/bcrypto/belt

## Таблицы S-box в коде
Значения π (src/dilithium/sbox.py) взяты из RFC 7801 §4.1.
Значения H BelT (src/dilithium/belt_sbox.py) сверены по двум реализациям выше.
Обе таблицы — опубликованные параметры государственных стандартов.
