# SIDQ-PREMIUM-MEDIA (doimiy media kutubxona)

`python scripts/sidq_montaj.py init-library <ROOT>` 30 ta papkani README bilan yaratadi va skill shriftlari/SFX/brend fayllarini ko'chiradi.

```
01_RAW_VIDEOS          11_COLOR_PRESETS        21_THUMBNAILS
02_TRANSCRIPTS         12_TRANSITIONS          22_STORIES
03_BROLL_LIBRARY       13_BRAND_ASSETS         23_REELS
04_COUNTRIES           14_PROJECTS             24_YOUTUBE
05_UNIVERSITIES        15_PROXY_FILES          25_TELEGRAM
06_MUSIC_LIBRARY       16_RENDER_CACHE         26_ARCHIVE
07_SOUND_EFFECTS       17_EXPORTS              27_LEARNINGS
08_PREMIUM_FONTS       18_QUALITY_CONTROL      28_APPROVED_EXAMPLES
09_CAPTION_PRESETS     19_TREND_RESEARCH       29_REJECTED_EXAMPLES
10_ANIMATION_PRESETS   20_COMPETITOR_ANALYSIS  30_MOBILE_DELIVERY
```

- Har media yonida `.json`: manba, litsenziya, mavzu, sifat, ishlatilgan loyiha. B-roll takrori `03_BROLL_LIBRARY/ledger.json`.
- `07_SOUND_EFFECTS/roles.json`: rol → fayl (cut-swoosh, whoosh, impact, riser, tick, pop, click, check, chime). Faqat haqiqiy yozuvlar.
- `13_BRAND_ASSETS/`: `sidq_logo_white.png` (fonsiz), `sidq.json`, `bobur.json`.
- `14_PROJECTS/<nom>/state.json` — bosqichlar; uzilsa `status` → davom.
- Final tasdiqlangach eski versiyalar `26_ARCHIVE`; xom video va loyiha fayllari tegilmaydi.
