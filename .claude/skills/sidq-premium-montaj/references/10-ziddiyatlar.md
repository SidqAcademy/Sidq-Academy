# 10 — Ziddiyatlar qanday hal qilingan (yangisi ustun)

Ustuvorlik: V10 talab (2026-12-26) → Bobur akaning chat xotirasidagi oxirgi qoidalari (2026-12-25) → o'rnatilgan `sidq-master`/`sidq-reels-style`/`bobur-studio` → FXJ `reels-montaj` (yuklangan SKILL.md) → `reels-montaj` zip (Remotion) → Mustafo paketi (texnika kutubxonasi, uning brend ranglari/shriftlari emas) → `skilmantaj5050`, `uz-social-design`, `wss-storis` (dizayn namunalari).

| Mavzu | Eski qoida (manba) | Hozirgi qoida |
|---|---|---|
| Matn rangi | "Hamma matn oq, rangli aksent yo'q" (FXJ, Mustafo prompt 01) | SIDQ brend ranglari ruxsat: qizil/oq plakat hook, ko'k/oq teg, ingichka oltin strelka (V10 §7, sidq-reels-style). Sariq aksent, 3D/xrom yo'q. Bobur: oq/qora + amber |
| Hook | so'zma-so'z kinetik (shaxsiy-brend) | hook bo'lagi birdaniga chiqadi, ovozsiz o'qiladi, ≤12 so'z, 1-kadrdan (FXJ, V10) |
| Rang gradatsiyasi | "professional color grading" (V10 §12) vs "kamera rangi saqlanadi" (FXJ, prompt 01) vs avtomatik contrast 1.05 / sat 1.12 (Mustafo prep_cut) | Kamera rangi saqlanadi; **faqat** HDR→SDR tone-map va teri tabiiyligi (V10 ham sun'iy oqartirish/saturatsiyani taqiqlaydi). Grade faqat so'ralsa, oldin 1 kadr |
| Musiqa darajasi | −12 dB (~−21 LUFS) prompt 01; 0.20 (−14 dB) mix_audio; −17 (FXJ, real-sfx) | nutq ostida **−17 dB** (V10 oralig'i 14–22 ichida), hook +6 dB, drop'da −21 LUFS mumkin |
| SFX darajasi | +4 dB "bilinsin"; pop −16…−20, whoosh −12…−16 (shaxsiy) | SFX treki ≈ **−30 LUFS**; tiklar ~26 dB past |
| Kesimdagi tovush | whip whoosh / shutter / whoosh+thud | faqat **bassli swoosh**, ≥1.5 s oraliq |
| Katta zarba | har katta so'zga IMPACT+BOOM | butun videoda **bitta** IMPACT (+riser) |
| Yozuvga SFX | "sarlavhaga SFX qo'ymang" (shaxsiy/Mustafo) vs "har so'zga tik" (FXJ) | past klaviatura tiki har chiqqan so'zga (boom/whoosh yo'q); subtitrga hech narsa |
| Zoom miqdori | 109% (Mustafo), 111% (shaxsiy), zoom yo'q (reels-montaj zip) | punch 115–120% 10 kadr, push 112–118%, openOut 150→100; 3–5 ta/60 s, ≥8 s oraliq |
| Subtitr joyi | y 900 (Mustafo split), y 1500 (zonali), y 1290 (reels zip), hero y 1090 (shaxsiy) | talking-head **y≈1260**; to'liq ekran grafika y≈1500; 50/50 formatda y 960 (faqat o'sha format) |
| Safe zona | x 64–960 (Mustafo/shaxsiy), x 70–1010 (zonali), x 150–930 (FXJ/prompt 01) | **x 150–930, y 230–1595** matn uchun; kartalar x≈80 dan; sidq-master: tepa 220 / past 380 |
| Shrift | Helvetica Neue / SF Pro (Mustafo, Apple-only), Passion One (reels zip), Poppins+Playfair (sidq-reels-style) | OFL: Poppins, Montserrat, Playfair Display, Inter, Bebas, Oswald, Anton (+Lora, Quicksand, Manrope). Apple shriftlari ishlatilmaydi (Windows) |
| Fon | qora (Mustafo), oq (zonali) | kamera videosi fon; grafik sahnalar brend fonida (SIDQ qora/qizil, Bobur qora/qog'oz) |
| Render tasdig'i | "render faqat tasdiqdan keyin" (Mustafo, shaxsiy, reels zip "xom → yaxshi → yakun") | **tasdiq kutilmaydi** (V10, sidq-master); 10 s/xom faqat ichki tekshiruv; bitta pauza — musiqa |
| Tahlil → montaj | "to'xtamasdan tugat" (eski) | avval tahlil, kamchiliklar, musiqa/material so'rov, keyin montaj (chat xotirasi 25-dek, V10 §9) |
| AI ovoz | "AI ovoz yo'q" (chat xotirasi, sidq-master) | faqat bitta so'z/gap tuzatish, tasdiqlangan klon, lab sinxroni, hisobotda belgi (V10 §14); to'liq AI ovoz yo'q |
| Whisper modeli | small (zonali), medium (shaxsiy), large-v3 (Mustafo) | medium standart; GPU bo'lsa large-v3; faqat vaqtlar |
| Denoise | DeepFilterNet −42 dB gate (prompt 01) vs afftdn (prep_cut) | DeepFilterNet bo'lsa kesishdan oldin; bo'lmasa afftdn (SNR ga qarab) |
| Karusel o'lchami | 1080x1440 (uz-social-design) vs 1080x1350 (V10 post) | Post 4:5 = 1080x1350 (Instagram); karusel ham 1080x1350 standart, 1440 faqat so'ralsa |
| Logo shrift/sub (WSS vs uz-social) | Playfair "international academy" vs Lora "consulting" | SIDQ: rasmiy logo PNG (shrift bilan chizilmaydi) |
| Aksent sariq | #FFB800 / #FFC61A (uz-social, WSS) | SIDQ/Bobur videosida sariq yo'q (dizayn namunalari faqat WSS referensi sifatida) |
| Mustafo ranglari (#ED6B38 va h.k.) | uning shaxsiy brendi | ishlatilmaydi; faqat texnika (kutubxona, skriptlar) |
| Papka tizimi | ISHLAR/01-Loyihalar… (Mustafo prompt 02) | SIDQ-PREMIUM-MEDIA 30 papka (V10 §20); Mustafo tartibi shaxsiy loyihalarda ixtiyoriy |
