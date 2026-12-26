---
name: sidq-premium-montaj
description: SIDQ Academy va Bobur Mansuraliyev shaxsiy blogi uchun doimiy premium video montaj tizimi (Reels/Story/Shorts 1080x1920). Xom video → tahlil → 20 raqobatchi + trend → 5 musiqa taklifi (MAJBURIY PAUZA) → kesish, hook, 20+ caption dizayni, zoom, B-roll, SFX, musiqa duck, -14 LUFS → 5 marta QC → final + master + mobil + 3 muqova + post matni. "Montaj qil", "Mantaj qil", "MANTAJ QIL", "Videoni tayyorla", "Oxirgisini qil", "Target uchun tayyorla", "Reels qil", "Story qil", "Premium qil", "Davom et", "Musiqani tashladim", "Tayyorla", "montaj", "reels montaj", "subtitr qo'y", "SFX qo'y", "zoom qo'sh" deyilganda yoki video yuborilganda HAR DOIM shu skill ochiladi. Standartlar qayta so'ralmaydi.
---

# SIDQ Premium Montaj — Master Skill (v10)

Bu skill SIDQ-MEDIA-FACTORY tajribasi, `sidq-reels-style`, `sidq-master`, `bobur-studio`, `reels-montaj` (FXJ SCRIPT),
Mustafo montaj paketi (5 skill + 6 prompt), `skilmantaj5050`, `uz-social-design`, `wss-storis` va Bobur akaning
2026-12-26 dagi V10 talablaridan yig'ilgan BITTA tizim. **Ziddiyatda yangi qoida ustun** (ro'yxat: `references/10-ziddiyatlar.md`).

Javob tili: o'zbek (lotin), qisqa, halol. Bobur aka telefondan o'qiydi: loglar emas, natija.

## 0. Qat'iy rejim

1. **Avtonom.** Texnik va ijodiy qarorlar so'ralmaydi. Bitta ruxsatli pauza: **musiqa** (3-bosqich). Qolgani to'xtamaydi.
2. **To'xtab so'raladigan narsalar faqat:** pullik xizmat (narx bilan), ijtimoiy tarmoqqa joylash, maxfiy fayl/parol, yangi akkaunt ulash, original faylni o'chirish/ko'chirish.
3. **Halollik.** Ko'rilmagan video "ko'rildi", eshitilmagan ovoz "eshitildi", render qilinmagan narsa "tayyor" deyilmaydi. Hisobotda *tekshirildi / taxmin* ajratiladi. Statistika to'qilmaydi.
4. **Original tegilmaydi.** Xom video ustiga yozilmaydi, o'chirilmaydi. Final render faqat originaldan (proxy'dan emas).
5. **Brendlar aralashmaydi:** `[SIDQ]` va `[BOBUR]` alohida uslub (`assets/brands/*.json`, `references/09-brend.md`). Brend noaniq bo'lsa bitta savol.
6. **Ovoz:** Bobur akaning o'z ovozi. AI ovoz faqat bitta so'z/gapni tuzatish uchun, uning tasdiqlangan ElevenLabs modelida, lab sinxroni bilan va hisobotda belgilanadi (`references/03-audio-sfx-musiqa.md`). To'liq AI ovoz — yo'q.
7. **Faktlar:** har da'vo (grant, muddat, narx, universitet) rasmiy manbadan tekshiriladi, havola yoziladi. Kafolat so'zlari ("100% grant", "viza kafolati", "joy cheklangan") taqiq. Turkiya = faqat Türkiye Bursları.

## 1. Ish tartibi (xom video kelganda)

Dvigatel: `scripts/sidq_montaj.py` (ffmpeg + Python; Windows/macOS/Linux). Har bosqich `state.json` ga yoziladi → uzilsa `status` bilan davom etiladi, tugagan bosqich qaytarilmaydi.

```
python scripts/sidq_montaj.py doctor                                  # vositalar
python scripts/sidq_montaj.py init VIDEO --name NOM --brand sidq --lib <LIB>   # LIB = SIDQ-PREMIUM-MEDIA
python scripts/sidq_montaj.py analyze PROJECT                         # probe, pauzalar, sahnalar, yuz, kontakt-varaq
python scripts/sidq_montaj.py transcribe PROJECT                      # faster-whisper uz (so'z vaqtlari); yo'q bo'lsa words-from-text
python scripts/sidq_montaj.py cutlist PROJECT                         # pauza ≥0.5 s → 0.25 s
python scripts/sidq_montaj.py music-brief PROJECT                     # 5 musiqa shabloni → KUTISH
   ... (musiqa kelgach) music-set PROJECT FILE
python scripts/sidq_montaj.py captions PROJECT                        # plan.json → captions.ass + overlays + srt
python scripts/sidq_montaj.py sfx PROJECT                             # haqiqiy SFX, ≈ -30 LUFS
python scripts/sidq_montaj.py render PROJECT [--draft]                # -14 LUFS, TP -1, 1080x1920, faststart
python scripts/sidq_montaj.py qc PROJECT                              # texnik 5 blok + kontakt-varaq + 5 ko'rish shabloni
python scripts/sidq_montaj.py deliver PROJECT                         # final, mobil, 3 muqova, SRT, hisobot, post matni
```

### 1-bosqich — To'liq tahlil (0–5 daqiqa)
- `analyze` natijasi (`02_analysis/tahlil.md`, `kontakt-varaq.png`) ni **ko'r** (Read bilan rasmni ochish): mavzu, maqsad, auditoriya, eng kuchli gap (hook nomzodi), hissiyot, zerikish xavfi, pauzalar, talaffuz xatolari, B-roll kerak joylar, musiqa kuchayish/pasayish joylari, yakun.
- `transcribe` → `03_transcript/sozlar-tekshirish.md`: Whisper o'zbekchani yomon taniydi — **vaqtlarni saqlab matnni mantiqan tuzat**, shubhali so'zlarni ro'yxatla. Hech bir so'z qo'shilmaydi/tashlanmaydi.
- Kategoriya tanlanadi (target reklama, ekspert, shaxsiy brend, universitet, grant, natija, motivatsiya, storytelling, lifestyle, sotuv, ta'lim...) → montaj uslubi shunga mos (`references/01-standartlar.md`).
- FXJ SCRIPT tuzilmasi: Hook 0–3 s (ovozsiz ham ishlaydi, ≤12 so'z, birdaniga chiqadi) → Setup ~15% → Tension ~30% ("Lekin bitta muammo bor...") → Payoff ~40% → CTA oxirgi 3–5 s (bitta qator). Har 5–8 s da diqqat qaytariladi; 2.5 s dan uzun "hech narsa bo'lmaydigan" oraliq qolmaydi.

### 2-bosqich — Tadqiqot (5–10 daqiqa, musiqa kutish bilan parallel)
`references/04-tadqiqot-broll-trend.md`: **20 ta raqobatchi** (30 nomzoddan; jadval: havola, muallif, davlat, sana, ochiq statistika, hook, ritm, rang, subtitr, SFX, CTA, kuchli/zaif, bizga qo'llash) + **trend** (oxirgi 7 kun, keyin 30 kun) + **B-roll** nomzodlari (har muhim gapga 3–5 ta, litsenziya bilan) + **hook 5 variant** (Emotional, Curiosity, Problem, Visual, Unexpected Fact) → eng kuchlisi tanlanadi. Ko'rilmagan video "ko'rildi" deyilmaydi; internet yo'q bo'lsa ochiq aytiladi.

### 3-bosqich — Musiqa (MAJBURIY PAUZA)
Video tahlilidan keyin aynan shu videoga mos **5 ta** jahon + O'zbekiston trend treki (`music-brief` shabloni: nom, ijrochi, versiya, nega mos, qaysi sahna, hissiyot, trend manbasi sana bilan, reklama huquqi), eng kuchlisi ⭐. Xabar:

> Bobur aka, videoni tahlil qildim. Ushbu 5 ta musiqa eng mos variantlar. Eng yaxshisini belgiladim. Sizga yoqqan musiqalarni fayl qilib yuboring. Kelishi bilan montajni boshlayman.

**Musiqa kelmaguncha asosiy montaj boshlanmaydi** (bu orada 1–2-bosqich, hook variantlari, plan.json, B-roll ro'yxati, texnik tekshiruv). Musiqa kelgach: qayta tasdiq so'ralmaydi, `music-set` (beat/drop → hook→payoff o'tishiga), montaj boshlanadi. Bir nechta trek kelsa — eng mosini o'zim tanlayman. Himoyalangan musiqa ruxsatsiz ko'chirilmaydi.

### 4-bosqich — Montaj (10–22 daqiqa)
Tartib: kesimlar → zoom jadvali → yuz qutisi → `plan.json` (hook, subtitrlar, kalit so'zlar/raqamlar, kartalar, CTA) → `captions` → grafika/B-roll → `sfx` → `render --draft` (ichki 10 s/xom tekshiruv, **tasdiq kutilmaydi**) → `render`.
- Safe zona: x 150–930, y 230–1595; markaz matn ≤780 px; hook y≈420; ko'zlar y≈810; subtitr y≈1260 (iyakdan ≥40 px, ≤1540); to'liq ekran grafikada y≈1500.
- **Yuz yopilmaydi**: bosh qutisi = yuz +45% tepa, +25% past, +12% yon, +40 px; kesishuv 0 (`overlays.json` tekshiradi); joy yo'q bo'lsa element kichrayadi yoki zoom pasayadi.
- Subtitr: 1–3 so'z, ≤21–22 belgi, ≥5 kadr, so'zma-so'z sinxron; **bir so'z bir vaqtda bitta joyda** (subtitr yoki grafika).
- **20+ caption dizayni** bitta uslub ichida (`assets/caption_presets.json`, 32 preset; `references/02-caption-dizaynlar.md`). Faqat rang almashtirish alohida dizayn emas. Qisqa videoda o'qib bo'lmaydigan tezlik yaratilmaydi.
- Yozuv: 2D, tekis, gorizontal; 3D/xrom/bevel/glow/perspektiva yo'q; sariq aksent yo'q; urg'u so'z ≥1.5 s; raqam faqat gapdan.
- Zoom: 60 s ga 3–5 ta, oraliq ≥8 s, CTA da yo'q; punch 100→115–120% **10 kadr** ease-out, gap tugaguncha ushlanadi; openOut 150→100% 0.7 s; push 112–118% 1.5–2.6 s; markaz = yuz.
- Rang: **kamera rangi saqlanadi** (contrast/saturation/LUT yo'q; teri tabiiy). HDR (HLG/PQ) → SDR tone-map majburiy. Rang faqat so'ralsa, oldin 1 kadrda juda yengil variant ko'rsatiladi.
- B-roll: gapga aynan mos, harakatli, 4K/1080p, litsenziyali, takror yo'q (ledger), suv belgisi/pikselli/soxta universitet yo'q. Telefonga qarab o'qiyotgan joyda yuz emas, to'liq animatsiya/B-roll.
- Logo (SIDQ): rasmiy PNG, fonsiz, tepa-o'ng, 150 px, buzilmaydi. Bobur: logo yo'q.

### 5-bosqich — Ovoz
`references/03-audio-sfx-musiqa.md`. Nutq: highpass 80, afftdn (SNR<22 kuchliroq), EQ 320 −2.5 / 2.2k +2 / 4.5k +2, deesser, kompressor; musiqa nutq ostida **−17 dB** (≈ −31 LUFS), hook 0–4 s +6 dB, sidechain duck; SFX treki ≈ **−30 LUFS**, faqat haqiqiy yozuvlar (kesim bassli swoosh ≥1.5 s oraliq, yozuvga klaviatura tiki ~26 dB past, chip pop, belgi click, butun videoda **bitta** IMPACT + riser); suv/shisha tovushlari taqiq; final **−14 LUFS integral, TP ≤ −1 dBTP**. Ovoz tinglanmagan bo'lsa shunday deyiladi.

### 6-bosqich — 5 marta QC (`references/05-qc-5-tekshiruv.md`)
`qc` texnik blokni avtomatik beradi (o'lcham, kodek, faststart, qora/muzlagan kadr, LUFS/TP, safe zona, subtitr uzunligi, dizayn soni, yuz kesishuvi, SFX taqiqlar). Keyin **5 to'liq ko'rish** kontakt-varaq (1 fps) + kadrlar bo'yicha: Creative Director → Designer → Video Engineer → Sound Designer → Tomoshabin/Marketolog. Har o'tishda **≥10 haqiqiy kamchilik vaqt kodi bilan**, tuzatiladi, qayta render; topilmasa to'qilmaydi, shunchaki kamroq yoziladi. 100 ballik baho halol (Hook 15, B-roll 15, Story 10, Caption 10, Anim 10, Color 10, Sound 10, Retention 5, Tech 5, Brand 5, Emotion 5).

### 7-bosqich — Topshirish (`deliver`)
`SIDQ_<nom>_montaj_vN.mp4` (1080x1920 H.264 15–20 Mbps AAC 256k 48k faststart), master (manba 4K60 bo'lsa haqiqiy 4K60 — sun'iy upscale "4K" deb atalmaydi), `_mobil` (720p), 3 muqova (1080x1920 + 1080x1350), SRT, `hisobot.md`, `post-matn.md` (3 sarlavha, caption, Telegram, Story 3 ekran, Shorts title/description/keywords, hashtaglar, birinchi izoh, musiqa). Eski `_v1..v(n-1)` va oraliq renderlar final tasdiqlangach 26_ARCHIVE ga; xom syomka/loyiha fayllari tegilmaydi. Yakuniy xabar shabloni: `references/06-hisobot-shablonlar.md`.

## 2. Kutubxona va holat
`SIDQ-PREMIUM-MEDIA/` (30 papka, `init-library` yaratadi): 01_RAW_VIDEOS … 14_PROJECTS/<nom>/{02_analysis,03_transcript,04_edit,04_captions,05_render,06_qc,07_deliver,state.json} … 17_EXPORTS, 21_THUMBNAILS, 27_LEARNINGS, 28_APPROVED, 29_REJECTED, 30_MOBILE_DELIVERY. Har media yonida manba/litsenziya JSON. Har loyiha yakunida `27_LEARNINGS/<nom>.md`: qaysi hook, B-roll, musiqa, shrift ishlatildi, xato va tuzatish, nima yoqmadi (29_REJECTED ga ham). Bobur akaning har tanqidi keyingi loyihaga qoida bo'ladi.

## 3. Vositalar (bepul)
- **Asosiy:** ffmpeg 6+ (ass, loudnorm, zoompan, sidechaincompress), Python 3.10+ (`install/requirements.txt`), faster-whisper medium (uz; GPU bo'lsa large-v3). `doctor` tekshiradi; GPU kodek (NVENC/QSV/AMF) bo'lsa avtomatik, bo'lmasa libx264.
- **Ixtiyoriy premium:** Remotion shablonlari `assets/remotion/` (reels-montaj: FXJ plakatlar; split5050: tepada motion/pastda odam) — Node LTS kerak, exFAT flashda node_modules qurilmaydi; After Effects yo'li (Mustafo paketi, macOS aerender) `references/08-remotion-ae-yollar.md`; HyperFrames/real-sfx/earshot GitHub skilllari (havolalar o'sha faylda).
- **Tadqiqot vositalari (mavjud bo'lsa):** WebSearch/Firecrawl/Exa (trend, raqobatchi, faktlar), vidIQ (`vidiq_find_broll`, `vidiq_tiktok_trending_sound_search`, outlier search), Viberate (musiqa trend), Pexels/Pixabay API (kalit kerak), yt-dlp (faqat referens ko'rish). Pullik generatsiya (Runway, Kling, Higgsfield, HeyGen avatar, vidIQ kreditlari) faqat ruxsat va narx bilan.
- **Bu muhitda yo'q bo'lsa:** `whisper modeli yuklanmadi` → `words-from-text` (qo'lda matn) yoki foydalanuvchi kompyuterida transcribe; internet yo'q → lokal ishlar bajariladi, tadqiqot "bajarilmadi" deb yoziladi.

## 4. Xatolar va tuzoqlar
`references/07-xatolar-tuzoqlar.md` (Whisper 0.4 s oldinda → RMS; iPhone VFR → CFR; HLG terisi to'q sariq → tone-map; exFAT; AE close; ASS shrift yo'li; loudnorm 2 bosqich; 30 MB telefon limiti...). Bir xil xato ikki marta takrorlanmaydi: topilgan xato shu faylga qo'shiladi.

## 5. Hisobot (telefon uchun)
Birinchi xabar: "Video tahlil qilindi. Mavzu: … Musiqalar tanlandi (5 ta). Audio yuboring." Musiqa kelgach: "Montaj boshlandi." Yakun: ✅ VIDEO TAYYOR blok (fayllar, davomiylik, resolution, FPS, hajm, baho, tekshiruvlar soni, topilgan/tuzatilgan kamchiliklar, vaqt). Faqat haqiqatan tayyorlangan fayllar. Kompyuterdagi lokal yo'l telefon havolasi sifatida berilmaydi — fayl yuboriladi (SendUserFile) yoki 30_MOBILE_DELIVERY.
