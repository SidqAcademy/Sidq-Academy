# 05 — QC: 5 marta to'liq tekshiruv + 100 ball

`python scripts/sidq_montaj.py qc PROJECT` → `06_qc/<nom>_qc-hisobot.md`, `_qc.json`, `_qc-varaq.png` (1 fps kontakt-varaq). Texnik blok avtomatik; qolgan 4 blok kontakt-varaq va alohida kadrlar (`ffmpeg -ss T -frames:v 1`) ni Read bilan **ko'rib** to'ldiriladi. Har o'tishda ≥10 haqiqiy kamchilik vaqt kodi bilan → tuzatish → qayta render → keyingi o'tish. Kamchilik topilmasa to'qilmaydi. To'liq video ko'rish imkoni bo'lmasa "faqat kadrlar orqali tekshirildi" deb yoziladi — hech qachon "5 marta to'liq ko'rdim" deyilmaydi.

## Render oldi (majburiy)
- safe zona ramkasi (ffmpeg drawbox 150,230,780x1365) bilan 6–12 kadr: urg'u so'zlar, ikonkalar, zoom cho'qqilari;
- yuz kesishuvi 0 (`captions` chiqishi);
- zoom ≤5, oraliq ≥8 s;
- 2.5 s dan uzun bo'sh oraliq yo'q;
- faktlar tekshirilgan (manba ro'yxati);
- raqam/yorliq faqat gapdan; o'zim qo'shgan so'z hisobotda.

## 1 — Creative Director
Hook kuchlimi? Birinchi kadr chiroylimi (harakat/rang)? Tomoshabin qiziqadimi? Hikoya tushunarlimi? Zerikarli joy (>2.5 s hech narsa)? B-roll gapga mosmi? Hissiyot? Professional ko'rinadimi? Yakun kuchlimi? Qayta ko'rishga sabab?

## 2 — Designer
Shrift uyg'unligi; rang (brend, sariq yo'q); caption dizayni (≥20 turli, bitta uslub); animatsiya (ease, overshoot, linear yo'q); hizalanish/pikselgacha; bo'shliq; kompozitsiya; safe zona; brend (logo joyi, buzilmagan); premium estetika (3D/xrom/bachkana yo'q); o'zbek harflari to'g'ri.

## 3 — Video Engineer (avtomatik + ko'z)
1080x1920; H.264 yuv420p; FPS 30/60 manbaga mos; faststart; qora kadr yo'q; muzlagan kadr yo'q; bitrate ≥8 (maqsad 15–20) Mbps; davomiylik; HDR→SDR to'g'ri (teri to'q sariq emas); A/V sinxron (lab ±1 kadr); dropped frames yo'q; ASS shriftlar yuklangan (fallback Arial bo'lmagan).

## 4 — Sound Designer
Nutq ravshan; musiqa −17 dB nutq ostida, hookda balandroq; shovqin/shitirlash; SFX kadrga aniq (±1 kadr), ≈ −30 LUFS; bass/boom ortiqcha emas; kesilish (klip) yo'q; −14 LUFS / TP ≤ −1; tabiiylik (robot yo'q); telefon dinamigida; quloqchinda. QULOQ BILAN TINGLANMAGAN bo'lsa shunday yoziladi (qaysi joylarni tinglash kerak).

## 5 — Tomoshabin va Marketolog
Men bu videoni ko'rarmidim? 1-soniyada o'tib ketarmidim? Oxirigacha? Do'stimga yuborarmidim? Saqlarmidim? Obuna bo'larmidim? Kompaniyaga ishonarmidim? Xizmatga qiziqarmidim? Raqobatchilar bilan bellasha oladimi (20 ta tahlil bilan solishtirib)? Keyingi videoni kutarmidim?

## 100 ballik baho (halol, dalil bilan)
Hook 15 · B-roll 15 · Storytelling 10 · Caption design 10 · Animation 10 · Color grading 10 · Sound design 10 · Audience retention 5 · Technical 5 · Brand identity 5 · Emotional impact 5. Maqsad 100; past chiqsa tuzatiladi; xursand qilish uchun 100 qo'yilmaydi. Har ball yonida dalil (kadr vaqti, o'lchov).

## Hisobotga kiradi
- nima o'zgardi (v(n-1) → v(n));
- nima tekshirildi (raqamlar: LUFS, TP, kesishuv soni, preset soni, zoom soni, bo'sh oraliqlar);
- nima taxmin (shubhali subtitr so'zlari, o'zim qo'shgan yozuvlar, B-roll mosligi);
- ovoz tinglanmagani;
- topilgan/tuzatilgan kamchiliklar soni (5 o'tish × ≥10).
