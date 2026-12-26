# 02 — Caption dizaynlari (32 preset, `assets/caption_presets.json`)

Har videoda (45+ s) kamida **20 ta turli kompozitsiya**, bitta izchil uslub ichida. Faqat rang almashtirish alohida dizayn emas. Dvigatel `captions` buyrug'i `plan.json` dagi `preset` id bo'yicha ASS (libass) hodisalarini yasaydi; ranglar brend palitrasidan (`fill: "red"` → brend qizili). Remotion yo'lida shu ro'yxat React komponentlarga ko'chiriladi.

## Qoidalar
- Hamma yozuv x150–930, y230–1595 ichida; markaz matn ≤780 px
- Faqat 2D, tekis, gorizontal; 3D/xrom/bevel/glow/perspektiva yo'q
- Urg'u so'z ≥1.5 s; subtitr 1–3 so'z, ≤21–22 belgi, ≥5 kadr
- Bir so'z bir vaqtda bitta joyda (subtitr yoki grafika)
- Sariq aksent yo'q (SIDQ: qizil/ko'k/oltin ingichka; Bobur: amber)
- Yuz qutisiga tegmaydi (tepaga +45%, pastga +25%, yon +12%, +40 px)
- 45+ s videoda ≥20 ta turli preset; qisqa videoda o'qib bo'lmaydigan tezlik yaratilmaydi
- Rotatsiya: Subtitr preseti bo'lim bo'yicha almashadi (har ~6 sahifa); kalit so'z/karta presetlari navbat bilan; CTA bitta.

## Presetlar

| # | id | Rol | Nomi | Shrift | O'lcham | Rang | Quti | Animatsiya | Eslatma |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `sub-plaque-karaoke` | subtitle | Oq plakat, so'z aytilganda qorayadi (SIDQ imzo) | Poppins 700 | 56 | ink/grey | plaque | karaoke |  |
| 2 | `sub-white-pop` | subtitle | Oq, yumshoq soya, pop | Poppins 700 | 58 | white | none | pop |  |
| 3 | `sub-glass` | subtitle | Glassmorphism karta | Inter 600 | 54 | white | glass | fadeup |  |
| 4 | `sub-pill-ink` | subtitle | Qora shaffof pill | Poppins 600 | 50 | white | pill | scale |  |
| 5 | `sub-cinematic-bold` | subtitle | Kinematik katta harf, tracking | Montserrat 800 | 60 | white | none | stamp |  |
| 6 | `sub-editorial-serif` | subtitle | Editorial serif kursiv | Playfair Display 700 kursiv | 58 | white | none | blur-in |  |
| 7 | `sub-keyword-band` | subtitle | To'liq enli yarim shaffof band, karaoke | Poppins 700 | 56 | white/grey | bar | karaoke |  |
| 8 | `sub-minimal-track` | subtitle | Luxury minimal, keng tracking | Inter 500 | 52 | white | none | fadeup |  |
| 9 | `hook-plaque-split` | hook | Hook: tepa qizil / past oq ikki qavatli plakat (SIDQ) | Poppins 800 | 72 | white | ikki qavat (red/white) | pop |  |
| 10 | `hook-cinematic-title` | hook | Kinematik sarlavha, blur bilan ochiladi | Montserrat 800 | 84 | white | none | blur-in |  |
| 11 | `hook-serif-question` | hook | Savol — editorial serif | Playfair Display 700 kursiv | 80 | white | none | fadeup |  |
| 12 | `hook-stamp-anton` | hook | Anton shtamp (katta, qisqa) | Anton 400 | 110 | white | none | stamp |  |
| 13 | `key-hero-white` | keyword | Qahramon so'z 120px | Montserrat 800 | 120 | white | none | pop |  |
| 14 | `key-serif-italic` | keyword | Editorial serif kursiv so'z | Playfair Display 700 kursiv | 96 | white | none | fadeup |  |
| 15 | `key-red-accent` | keyword | Qizil aksent so'z | Montserrat 800 | 100 | red | none | stamp |  |
| 16 | `key-underline` | underline | Oq so'z + ochiladigan qizil chiziq | Montserrat 700 | 88 | white | none | underline |  |
| 17 | `key-tracking-wide` | split | Dinamik keng tracking, Oswald | Oswald 700 | 96 | white | none | slide-right |  |
| 18 | `card-glass` | card | Glassmorphism karta (fakt) | Inter 600 | 48 | white | glass | scale |  |
| 19 | `label-white` | label | Premium oq yorliq (qora matn) | Inter 600 | 44 | ink | plaque | slide-left |  |
| 20 | `lowerthird-doc` | lowerthird | Hujjatli pastki uchlik (chap, aksent chiziq) | Inter 600 | 44 | white | lowerthird | slide-left |  |
| 21 | `quote-premium` | quote | Premium iqtibos (serif) | Playfair Display 700 kursiv | 64 | white | none | fadeup |  |
| 22 | `number-bebas` | number | Katta raqam (Bebas 190) | Bebas Neue 400 | 190 | white | none | scale |  |
| 23 | `number-tag-blue` | label | Ikki qavatli ko'k/oq teg (IELTS / ball) | Poppins 800 | 64 | white | ikki qavat (blue/white) | pop |  |
| 24 | `pill-location` | location | Joy nomi pill (▸ prefiks) | Inter 600 | 44 | white | pill | pop |  |
| 25 | `date-label` | date | Hujjatli sana yorlig'i | Inter 500 | 40 | white | pill | fadeup |  |
| 26 | `checklist-item` | checklist | Ro'yxat bandi (✓ prefiks, chapdan) | Inter 600 | 50 | white | none | slide-left |  |
| 27 | `compare-col` | compare | Taqqoslash ustuni | Montserrat 700 | 60 | white | plaque | scale |  |
| 28 | `soft-shadow-title` | keyword | Yumshoq soyali sarlavha | Montserrat 700 | 80 | white | none | pop |  |
| 29 | `floating-caption` | label | Suzuvchi izoh (sekin harakat) | Inter 500 | 48 | white | none | drift |  |
| 30 | `typewriter` | keyword | Harfma-harf yoziladi (klaviatura tiki bilan) | Inter 600 | 56 | white | none | typewriter |  |
| 31 | `cta-dynamic` | cta | CTA: qizil pill, bitta qator (▶ ikonka) | Poppins 700 | 54 | white | pill | pop |  |
| 32 | `text-behind-subject` | keyword | Odam orqasidagi katta yozuv (MASKA kerak: Remotion/AE yoki seg) | Oswald 700 | 260 | white | none | fadeup | MASKA kerak. ffmpeg yo'lida oddiy ustki yozuv sifatida chiqadi; haqiqiy 'orqasida' effekti uchun odam maskasi kerak |

## Animatsiya turlari (ASS)
- `pop` 84→106→100% (0.2–0.34 s) · `fadeup` 34 px pastdan + 0.24 s blur · `karaoke` so'z aytilganda rang almashadi (\\k, Secondary→Primary) · `typewriter` har harf alohida hodisa (tik bilan) · `stamp` 135→100% tez · `scale` 60→100% · `slide-left/right` 90 px · `blur-in` blur 14→0 · `drift` sekin suzish · `underline` klip bilan ochiladigan aksent chiziq.
- Qutilar: `plaque` (dumaloq burchak), `glass` (shaffof oq + oq chegara), `pill`, `bar` (to'liq en), `lowerthird` (chapdan, aksent chiziq), ikki qavatli plakat (hook/teg).

## Joylashuv va yuz
`place_cue`: safe zona ichida, bosh qutisiga tegmaydi; tegsa subtitr/CTA pastga (iyak +40 px, ≤1540), sarlavha tepaga; baribir tegsa 90→60% gacha kichrayadi; qolgan kesishuvlar nomi bilan logda (0 bo'lishi shart).

## Yangi dizayn qo'shish
`caption_presets.json` ga yangi obyekt (id, role, font, size, fill, box, anim…) → `captions --auto` yoki `plan.json` da `preset` ko'rsatiladi. Shrift `assets/fonts` da bo'lishi va `Fontname` ichki nomga mos kelishi kerak.