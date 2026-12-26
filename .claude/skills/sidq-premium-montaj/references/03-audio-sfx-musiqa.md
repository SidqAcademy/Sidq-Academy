# 03 — Ovoz, SFX, musiqa, TTS

## Nutq zanjiri (dvigatel `render` da)
`aresample 48k → highpass 80 → afftdn (SNR≥22: nf -22/nr 8; SNR<22: nf -30/nr 14) → EQ 320 Hz −2.5 / 2.2 kHz +2 / 4.5 kHz +2 → deesser 0.5 → acompressor −22 dB 2.5:1 attack 5 release 90 makeup 2`.
Og'ir yorqinlashtirish (+6 dB 4.5k, treble +5, ikki kompressor) shitirlashni kuchaytiradi. Tozalash natijasi gaplar orasidagi eng jim 12% kadrlarda o'lchanadi. DeepFilterNet (`deep-filter -D --pf`) bo'lsa kesishdan OLDIN (−D kechikishni tuzatadi). Robotga o'xshash ovoz taqiq.

## Darajalar (maqsad)
| Trek | Daraja |
|---|---|
| Final miks | **−14 LUFS integral**, true peak ≤ **−1 dBTP**, LRA ≤ 11–12 (loudnorm 2 bosqich, linear) |
| Musiqa nutq ostida | nutqdan **~17 dB past** (≈ −31 LUFS); 11–13 LU past variant ham yaxshi ishlagan; V10 oraliq 14–22 dB |
| Musiqa hook 0–4 s | +6 dB (≈ 0.25 lineer), 4–5 s da pasayadi |
| Musiqa motion-ko'p videoda drop | ≈ −21 LUFS bo'lishi mumkin |
| Monitorda o'z ovozli video o'ynasa | musiqa yana −14 dB |
| SFX treki | **≈ −30 LUFS** (ovozdan ~14 dB past); −19 "juda baland" deb rad etilgan |
| Klaviatura tiklari | gapdan ~26 dB past; faqat yozuv oynasida o'lchanadi (≈ −49.5 LUFS) |
Sidechain duck: `sidechaincompress threshold 0.03 ratio 6 attack 15 release 320`. Gap ustiga chiqqan tovush alohida pasaytiriladi, umumiy daraja tushirilmaydi.

## SFX qoidalari (faqat haqiqiy yozuvlar)
Sintez tovush yo'q. Kutubxona: `assets/sfx` + `07_SOUND_EFFECTS` (rol = fayl nomi boshi: `cut-swoosh`, `tick`, `pop`, `click`, `check`, `chime`, `whoosh`, `impact`, `riser`). Mos tovush yo'q → o'sha joy **jim** qoladi va hisobotga yoziladi. Avval ssenariy o'qiladi: "sado yo'q" joyda SFX yo'q, musiqa low-pass, qaytishda riser → bitta zarba. Tovush kadrdagi narsaning o'zidan (bilyard, poyezd, soat) — kutubxonada yo'q narsa o'ylab topilmaydi.

| Hodisa | Tovush | Qanday |
|---|---|---|
| Kesim / sahna almashishi | bitta **bassli swoosh** (birinchi to'lqin, oxiri 0.12 s fade) | anchor=peak kesim kadriga; ikki kesim tovushi orasi ≥1.5 s; IMPACT yonida yo'q |
| Yozuv chiqishi (har so'z) | haqiqiy **klaviatura tiki** | so'zga ceil(harf/2) ta, ≤4; oralig'i 0.06 s; t−0.02 dan; keyingi so'zdan ≥0.08 s oldin tugaydi; 16 take navbat, gain ±1.5 dB |
| Harfma-harf yozilish | har harfga 1 tik | harf va tik bitta jadvaldan (min 0.07 s) |
| Chip / yorliq / ikonka | yumshoq pop yoki click | 0.4 s ichidagi guruh = bitta pop |
| Belgi (check) | bitta UI click | |
| Katta so'z | yumshoq thud (highpass 90) yoki hech narsa | boom emas |
| Zoom punch | qisqa whoosh | kesimga 0.15 s dan yaqin bo'lsa tashlanadi |
| Katta moment (butun videoda **1 ta**) | riser (anchor=end) → **IMPACT** (anchor=peak) | musiqa 0.3–0.8 s to'xtaydi/pasayadi (stop-down) va zarba bilan qaytadi |
Taqiq: suv tovushlari (WaterImpact, bubble, slosh), oyna sinishi, glitch, oldi whoosh'li punch (sinxronni buzadi), lighter click "shiq", yozuvga surilish whoosh, titrlar/subtitrga whoosh/boom, 50 ms ichida ikki bir xil tovush. Hit/click onseti hodisa kadrining o'ziga (±1 kadr). Riser yolg'iz qolmaydi. Bir xil animatsiya = bir xil tovush (pitch aylantirilmaydi).

## Musiqa
- Faqat Bobur aka yuborgan / Instagram kutubxonasi / litsenziyali trek. Himoyalangan trek ko'chirilmaydi, qayta yaratilmaydi.
- `music-set`: tempo, beat, drop nomzodlari (2 s energiya sakrashi), jim intro (quiet_intro) → boshlanish. Drop videodagi asosiy o'tishga (IMPACT / hook→animatsiya) to'g'rilanadi; erta tugasa trek ichida crossfade bilan uzaytiriladi.
- Fade-in 0.6 s, fade-out oxirgi 2.5 s. Bo'lim o'zgarishi yoki "jimjitlik" momentida low-pass, keyin ochiladi.
- Bir nechta trek kelsa eng mosini o'zim tanlayman va qaysi biri ishlatilganini aytaman (almashtirish imkoni qoladi).

## Transkripsiya
faster-whisper `medium` (cpu int8; GPU bo'lsa large-v3), `language=uz`, word_timestamps, vad, `initial_prompt` da muhim so'zlar, audio numpy massiv. O'zbekcha yomon taniladi (ozarbayjon/turkchaga aylanadi) → **faqat vaqtlar ishlatiladi**, matn mantiqan tuzatiladi va tasdiqlanadi; shubhali so'zlar (p<0.5) hisobotda. Whisper ~0.4–0.5 s oldinda → RMS (25 ms) onsetlarga median siljish (dvigatel avtomatik). Model bo'lmasa: `words-from-text` (matn nutq oraliqlariga harf soniga proporsional taqsimlanadi, p=0.4, kadrda tekshiriladi) yoki whisper.cpp (b5454 Windows build, ggml-large-v3-turbo.bin 1.6 GB).

## TTS (ElevenLabs) — faqat tuzatish uchun
Bobur aka o'z ovozi va tasviridan foydalanishga rozilik bergan (V10 §14). Tartib: 1) original videodagi boshqa dubllar; 2) o'sha gapni original ovozdan qirqib yopish; 3) ElevenLabs klon ovoz **faqat o'sha so'z/gap** uchun (butun matn qayta yozilmaydi), pauzaga (silencedetect) ulanadi, hisobotda "AI tuzatilgan" deb belgilanadi, zarur AI belgilash talablari bajariladi. Avatar (HeyGen/SyncLabs) faqat tasdiqlangan model, rangi kameraga moslanadi, narx aytiladi.
Talaffuz: so'z qanday aytilsa shunday yoziladi; qisqartmalar kirillcha («эс-эм-эм», «Инстаграм», «алгоритм»); raqamlar so'z bilan ("o'n besh ming"); urg'u so'z KATTA HARF; [pause], [excited] teglar. Unli formant tekshiruvi: "a" F1 ≈ 800–860 Hz, "o" ≈ 420–490 Hz. Sekin chiqsa `atempo`, oxirida loudnorm I=-14.

## Lab sinxroni (qayta yozilgan gap)
Yangi take bir xil tezlikda cho'zilmaydi (bo'g'inlar 80–150 ms siljiydi). Asl ovozga **DTW + WSOLA** (librosa MFCC 20, hop 240 @ 48k, ~100 ms da qat'iy o'suvchi langarlar, pytsmod.wsola tolerance 256), 12 ms fade, RMS yangi take darajasiga. Tekshiruv: qoldiq siljish < 1 kadr (o'rtacha ~6 ms, maks ~20 ms). Og'iz ROI dan lab o'lchash ishonchsiz — ishlatilmaydi. Kod namunasi: skill tarixidagi `reels-montaj` SKILL (FXJ) §4.4.

## Tekshiruv vositalari
`qc` (ebur128: I, LRA, TP; RMS bo'sh oraliqlar; SFX taqiq teglar). earshot bo'lsa: `earshot timeline film.mp4 --cues cues.json` (kesim sinxroni ≥57% 1 kadr ichida, ~93% 100 ms), `earshot sheet -o sheet.png`, `earshot measure`. Ovoz quloq bilan tinglanmagan bo'lsa hisobotda ochiq aytiladi va qaysi joylarni tinglash kerakligi yoziladi.
