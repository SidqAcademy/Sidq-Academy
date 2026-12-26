# sidq-premium-montaj — SIDQ Academy / Bobur Mansuraliyev premium video montaj skilli

Bitta doimiy skill: xom video → postga tayyor Reels (1080x1920), master, mobil preview, 3 muqova, SRT, post matni, QC hisobot.
Qoidalar `SKILL.md` da, tafsilotlar `references/` da, dvigatel `scripts/sidq_montaj.py` da (ffmpeg + Python, bepul).

## O'rnatish
**Windows (Bobur akaning kompyuteri):**
```powershell
powershell -ExecutionPolicy Bypass -File install\install.ps1 -Library "D:\SIDQ-PREMIUM-MEDIA"
```
Skill `%USERPROFILE%\.claude\skills\sidq-premium-montaj` ga ko'chadi (eski nusxa `.bak-<sana>` bo'lib saqlanadi), ffmpeg/Python/Node (winget), Python kutubxonalar, 30 papkali media kutubxona, `doctor` tekshiruvi. Claude Code qayta ochiladi.

**macOS / Linux:** `bash install/install.sh ~/SIDQ-PREMIUM-MEDIA`

**Loyiha ichida (bu repo):** `.claude/skills/sidq-premium-montaj/` avtomatik topiladi.

## Ishlatish
Telefondan: video + «MANTAJ QIL» (yoki "Montaj qil", "Reels qil", "Story qil", "Oxirgisini qil", "Target uchun tayyorla", "Davom et", "Musiqani tashladim"). Standartlar so'ralmaydi. Yagona pauza — 5 ta musiqa taklifi; musiqa kelgach montaj tasdiqsiz tugaydi.

Qo'lda:
```
python scripts/sidq_montaj.py doctor
python scripts/sidq_montaj.py init VIDEO.mp4 --name italiya-grant --brand sidq --lib D:\SIDQ-PREMIUM-MEDIA
python scripts/sidq_montaj.py analyze|transcribe|cutlist|music-brief|music-set|captions|sfx|render|qc|deliver|status PROJECT
```
`PROJECT` = `<LIB>\14_PROJECTS\<nom>` (ichida `state.json` — uzilsa `status` bilan davom).

## Tarkib
- `SKILL.md` — asosiy qoidalar va ish tartibi (Claude o'qiydi).
- `references/01…10` — standartlar, 32 caption dizayni, audio/SFX/musiqa/TTS, tadqiqot (20 raqobatchi, trend, B-roll), 5 marta QC, hisobot shablonlari, xatolar, Remotion/AE yo'llari, brend, ziddiyatlar.
- `scripts/sidq_montaj.py` — dvigatel; `scripts/brandkit.py` — Pillow story/karusel (uz-social-design).
- `assets/caption_presets.json` (32), `assets/brands/{sidq,bobur}.json`, `assets/fonts` (OFL: Poppins, Montserrat, Playfair, Inter, Bebas, Oswald, Anton, Manrope, Lora, Quicksand), `assets/sfx` (foydalanuvchi paketidagi 5 ta real tovush), `assets/remotion/{reels-montaj,split5050}` (ixtiyoriy premium yo'l), `assets/wss-storis.html`.
- `install/` — o'rnatish skriptlari; `tests/make_test_video.py` — sintetik test.

## Cheklovlar (halol)
- Whisper modeli birinchi marta internetdan yuklanadi (huggingface.co). Yopiq muhitda `words-from-text` ishlatiladi.
- Haqiqiy `cut-swoosh`, `impact`, `riser`, `whoosh` tovushlari paketda yo'q — `07_SOUND_EFFECTS/roles.json` orqali o'z SFX paketingizdan (masalan art_vfxs) bog'lanadi; bo'lmasa o'sha joy jim qoladi va hisobotga yoziladi.
- "Odam orqasidagi yozuv" ffmpeg yo'lida maska talab qiladi (Remotion/AE).
- Pullik vositalar (ElevenLabs, HeyGen, Runway, vidIQ kreditlari) faqat narx aytilib ruxsat olingach.
