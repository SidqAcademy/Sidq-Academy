# Sinov

Sintetik video bilan butun quvurni tekshirish (internetsiz; Whisper o'rniga `words-from-text`):

```bash
python tests/make_test_video.py /tmp/testrun/src          # espeak-ng kerak (faqat sinov uchun)
python scripts/sidq_montaj.py init-library /tmp/testrun/LIB
python scripts/sidq_montaj.py init /tmp/testrun/src/test_source.mp4 --name test --brand sidq --lib /tmp/testrun/LIB
P=/tmp/testrun/LIB/14_PROJECTS/test
python scripts/sidq_montaj.py analyze $P
python scripts/sidq_montaj.py words-from-text $P --text /tmp/testrun/src/matn.txt
python scripts/sidq_montaj.py cutlist $P
python scripts/sidq_montaj.py music-brief $P
python scripts/sidq_montaj.py music-set $P <musiqa.wav> --license "test"
python scripts/sidq_montaj.py captions $P && python scripts/sidq_montaj.py sfx $P
python scripts/sidq_montaj.py render $P --draft && python scripts/sidq_montaj.py render $P
python scripts/sidq_montaj.py qc $P && python scripts/sidq_montaj.py deliver $P
```

2026-12-26 natija (bulut konteyner, 4 CPU, GPU yo'q): 33 s manba → 23.2 s montaj; render 1080x1920 ≈ 25 s; QC 20/23 avtomatik (sintetik kadrda bitrate past va fon deyarli harakatsiz bo'lgani uchun 'muzlagan kadr' bayrog'i normal; `cut-swoosh/impact/riser` SFX paketda yo'q). Yuz kesishuvi 0, element to'qnashuvi 0, LUFS −14.9, TP −1.1. 8 marta qayta render qilib 9 ta kamchilik tuzatildi (hook/subtitr takrori, kalit so'z plakat ustida, CTA juda kichik, true peak, bitrate rejimi, VFR tartibi, face-avoid, apostrof, SFX rollari).

## Unit testlar (shrift o'lchami va joylashuv standartlari)

```bash
cd .claude/skills/sidq-premium-montaj
python -m unittest discover -s tests -t tests -p 'test_*.py'
```

`tests/test_sizing.py` tekshiradi: ikki qavatli hook plakati bitta qator deb kichraymaydi (72 px qoladi); CTA minimal 48 px dan pastga tushmay 2 qatorga bo'linadi; yaqin planda (bosh qutisi safe zonani egallasa) element minimal shriftni saqlab, yuzning o'zidan (Haar qutisi + 24 px) tashqarida joylashadi.

Oxirgi sintetik test (v12): QC 23/25 — qolgan 2 ta ✗ kutilgan (sintetik kadr bitrate 0.7 Mbps; `cut-swoosh/impact/riser` SFX rollari foydalanuvchi paketida yo'q). Hook 72 px, CTA 48 px, eng kichik Style 44 px; yuz kesishuvi 0, element to'qnashuvi 0.
