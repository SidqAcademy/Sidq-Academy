# 01 — Standartlar (raqamlar bilan)

Hamma qiymat 1080x1920 kanvas uchun. Manba: FXJ reels-montaj + sidq-reels-style + Mustafo promptlar + V10 (2026-12-26). Ziddiyat bo'lsa `10-ziddiyatlar.md`.

## Kadr va joylashuv
| Element | Qiymat |
|---|---|
| Safe zona (hamma matn/karta) | x 150–930, y 230–1595; Instagram UI: tepa 220 px, past 380 px; o'ng ustun x>890 va y>956 da matn yo'q |
| Markaz matn kengligi | ≤ 720–780 px; yon kartalar x≈80 dan boshlanishi mumkin |
| Talking-head | hook y≈420; ko'zlar y≈810 (kerak bo'lsa video 120–130% kattalashtirilib pastga suriladi); subtitr y≈1260, iyakdan ≥40 px, pasti ≤1540 |
| To'liq ekran grafika | subtitr y≈1500 |
| Monitorda boshqa reels o'ynasa | bizning subtitr y 1570, bitta katta qator |
| Split (ikkiga bo'lish) | faqat yuzga grafika tushadigan joyda; ro'yxat/sanash — to'liq ekran grafikada |
| 50/50 format (ixtiyoriy, split5050) | tepa 0–960 motion, past 960–1920 odam, qizil ajratgich y 954–966, subtitr markazi y 960 |
| Logo (SIDQ) | tepa-o'ng, x≈930 o'ng chekka, y≈260, eni 150 px, 92% opacity, fonsiz rasmiy PNG |

## Yuzni yopmaslik (qat'iy)
Bosh qutisi = Haar yuz qutisi + tepaga 45%, pastga 25%, yonlarga 12%, + 40 px chegara. Hech qanday matn/ikonka/karta/strelka tegmaydi. Zoom hisobga olinadi (`x' = ax + (x-ax)*s`), elementning butun ko'rinish vaqtidagi eng katta quti bo'yicha. Joy yo'q → element kichrayadi (lekin minimal shriftdan pastga emas) yoki zoom pasayadi (132→112). Yaqin plan (bosh qutisi safe zonaning ko'p qismini egallasa): dvigatel soch/peshona chegarasidan voz kechib, faqat yuzning o'zi (Haar qutisi + 24 px) bo'sh qoldiradi va `captions` buni "yaqin plan" deb yozadi; yuzning o'zi hech qachon yopilmaydi. `captions` buyrug'i kesishuv sonini chiqaradi — 0 bo'lishi shart. To'liq ekran B-roll bo'laklari tekshiruvdan chiqariladi.

## Yozuv (tipografika)
- 2D, tekis, gorizontal. Yo'q: 3D ekstruziya, xrom gradient, bevel, glow, aks, burilish, diagonal, perspektiva, yoy.
- Tracking 0…30 (200+ yo'q). Minimal shrift: izoh/subtitr/so'z 44 px, CTA 48 px, hook 56 px — dvigatel bundan kichraytirmaydi, sig'masa 2 qatorga bo'ladi (QC: `captions.ass` dagi har bir Style ≥44). 100% opacity. Sarlavhaga drop shadow yo'q (o'qilish uchun gradient).
- Urg'u (qahramon) so'z ekranda ≥1.5 s, har bo'limda bitta. Hook ≤12 so'z, so'zlar birdaniga chiqadi (so'zma-so'z emas), 1-kadrdan.
- Subtitr: 1–3 so'z, ≤21–22 belgi, ≥5 kadr, sahna almashishidan ±3 kadr ichida boshlanmaydi/tugamaydi; aytilgan gap qisqartirilmaydi; grafikadagi so'z subtitrda takrorlanmaydi.
- Rang: SIDQ — oq asosiy, qizil/ko'k plakat, ingichka oltin strelka; sariq aksent, rangli "bachkana" strelkalar yo'q. Bobur — oq/qora + bitta amber.
- Shriftlar (OFL, `assets/fonts`): Poppins (subtitr/plakat), Montserrat (sarlavha), Playfair Display (serif aksent), Inter (yorliq), Bebas Neue/Oswald/Anton (raqam, shtamp), Manrope, Lora, Quicksand. O'zbek harflari tekshiriladi; dvigatel apostrofni bitta turga keltiradi: o’/g’ va qo'shtirnoq → ’ (U+2019, hamma shriftda bor). Kiril matn ishlatilmaydi (brend lotin).
- Kinetik: so'z butunicha (0.24 s blur + 34 px pastdan) yoki harfma-harf (kichik so'zlar, har harfga tik). Pop 84→106→100% (0.2–0.34 s). Chiqish 0.16–0.3 s fade.
- Logotiplar 140–200 px, vektor (Simple Icons / LobeHub), rasmdan kesib kattalashtirilgan xira logo yo'q.

## Zoom (kam, faqat diqqat uchun)
| Harakat | Qachon | Profil |
|---|---|---|
| openOut | video boshi | 150→100%, 0.7 s, ease-out |
| punch | urg'u gap | 100→115–120%, 10 kadr (6 kadr arzon), ease-out, gap tugaguncha ushlanadi, kesimda 100 ga |
| push | o'rtada (35–65%) | 100→112–118%, 1.5–2.6 s, ease-in-out |
| through | sahna o'tishi | kesimdan oldingi 4–6 kadrda tezlashib ×1.4 |
60 s ga 3–5 ta, oraliq ≥8 s, CTA da yo'q, har kesimga/subtitrga emas. Markaz = yuz (ko'z/burun). Sakrash kesimlari 100↔104% hold bilan yashiriladi (sanoqqa kirmaydi). Motion blur bo'lsa 180°.

## Kesish
- Pauza ≥0.5 s → 0.25 s; nutq oldidan 0.05 s, keyin 0.08 s qoladi; kamera burilishi, bosh/oxir kesiladi; "umm/aaa" olib tashlanadi; tabiiy tushunish pauzalari saqlanadi.
- Kesish ro'yxati manba vaqtida (`kesish-royxati.json`), montaj 4K originaldan shu ro'yxat bo'yicha.
- iPhone VFR → avval CFR (`fps=`), keyin select/setpts.

## Rang
Kamera videosi o'z rangida: contrast/saturation/curves/LUT/fon qoraytirish yo'q. Teri silliqlash — faqat retush. HDR (HLG/PQ) → BT.709 tone-map majburiy (zscale+tonemap hable, bo'lmasa colorspace). Yuzli bo'laklarda o'qilish uchun gradient: tepa 0.38→0 (640 px), past 0→0.32 (940 px dan), multiply 85%. Rang faqat so'ralsa: 1 kadrda yengil variant → tasdiq → saturation/kontrast ko'tarilmaydi. B-roll asosiy video rangiga moslanadi.

## Davomiylik / ritm
Reels 45–60 s ideal (ssenariy 110–130 so'z), 90 s dan oshmasin. Har 5–8 s diqqat qaytarish vositasi: kesim, zoom, raqam/yorliq, chip/ikonka, savol, twist, tovush zarbasi. Har soniyaning maqsadi bo'lsin.

## Render
1080x1920, manbaga mos 30 yoki 60 fps (4K60 bo'lsa 60), H.264 High 15–20 Mbps (GPU NVENC/QSV/AMF bo'lsa, aks holda libx264 slow), yuv420p, BT.709 teglar, AAC 256k 48 kHz, faststart. Master: manba o'lchamida (4K bo'lsa 4K; sun'iy upscale "4K" deb atalmaydi). Mobil preview 720x1280. Final faqat originaldan.
