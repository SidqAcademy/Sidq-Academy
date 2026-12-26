# 07 — Xatolar va tuzoqlar (barcha paketlardan yig'ilgan; yangi xato shu yerga qo'shiladi)

## Transkript / ovoz
| Belgi | Sabab | Yechim |
|---|---|---|
| Whisper matni ozarbayjon/turkcha | o'zbek modeli zaif, `-l uz` yordam bermaydi | vaqtlarni saqlab matnni qo'lda tuzatish, shubhali so'zlar ro'yxati |
| Subtitr 0.4–0.5 s oldin chiqadi | Whisper oldinda | RMS onsetlarga median siljish (dvigatel), kesish vaqtlari ovoz energiyasidan |
| Model yuklanmadi (403/offline) | huggingface.co yopiq | `words-from-text`, yoki foydalanuvchi PC da transcribe, yoki whisper.cpp b5454 |
| Whisper CPU da sekin | large model | medium; fon jarayon; GPU bo'lsa large-v3 |
| Shitirlash kuchaydi | +6 dB 4.5k, treble, 2 kompressor | yengil EQ, DeepFilterNet kesishdan oldin (−D), SNR<22 bo'lsa afftdn kuchliroq |
| Ovoz kesimga nisbatan siljigan | deep-filter `-D` siz | `deep-filter -D --pf` |
| Musiqa boshida eshitilmaydi | trek intro jim (0–7 s) | `quiet_intro` → `music-set --start` |
| Ikki xil musiqa darajasi so'ralgan | — | standart −17 dB nutq ostida, hook +6 |
| SFX "juda baland" | −19 LUFS | ≈ −30 LUFS trek; tiklar ~26 dB past |
| "Suv ovozlari juda ko'p" | water/bubble SFX | taqiq; QC teg tekshiradi |
| Kesim tovushi ~160 ms kech | slice ichida cho'qqi kech | `anchor=peak` |
| loudnorm bir bosqichda dinamik | pump | 2 bosqich: o'lchash → measured_* + linear=true |

## Video / ffmpeg
| Belgi | Sabab | Yechim |
|---|---|---|
| Teri to'q sariq / oqargan | HLG iPhone manba | zscale tone-map (hable) → bt709; `probe` hdr bayrog'i |
| Xom render rangi siljigan | color-space teglari yo'q | `-colorspace bt709 -color_primaries bt709 -color_trc bt709` (Remotion: `--color-space=bt709`) |
| Subtitr 1 kadr ortiqcha turibdi / "No frame found" | VFR iPhone, B-kadrlar | avval `fps=30/60` (CFR), Remotion uchun `-r 30 -bf 0 -g 30` nusxa |
| zoompan titraydi | yaxlitlash | kirishni 2x kattalashtirish (2160x3840) keyin zoompan s=1080x1920 |
| crop/scale w,h per-kadr o'zgarmaydi | faqat init da hisoblanadi | zoompan ishlating |
| ASS shrift Arial bo'lib chiqdi | fontsdir yo'q / nom noto'g'ri | `ass=...:fontsdir=assets/fonts`, Style Fontname = fayl ichki nomi (Poppins, Montserrat, Playfair Display) |
| Windows yo'lida `:` ASS filtrda buziladi | filtr sintaksisi | `C\:/path` ko'rinishiga (dvigatel qiladi) |
| Gradient PNG oxirida kadr oqarib ketdi (AE) | precomp multiply ostida bo'sh | gradient MAIN da video ustida; B-roll sahnadan uzunroq (+4 s) |
| ffmpeg crop+scale SAR 679:680 | — | `setsar=1` |
| time remap kartani uzaytirmaydi | — | `tpad=stop_mode=clone` |
| `-vsync` yo'q (ffmpeg 7+) | olib tashlangan | `fps=` filtri |
| Minimal `npx remotion ffmpeg` filtrlarni bilmaydi | kesilgan build | to'liq ffmpeg (winget Gyan.FFmpeg) |
| Fayl 30 MB dan katta telefonda ochilmadi | SendUserFile limiti | `_mobil` 720p nusxa |
| Pexels noto'g'ri shahar | nom bo'yicha qidiruv | taniladigan binoni kadrda tekshirish; litsenziya/manba ledger |
| Oraliq renderlar to'planib qoldi | — | final tasdiqlangach `_v1..v(n-1)`, `tmp/`, `*_raw` → 26_ARCHIVE/savat; xom va .aep tegilmaydi; A/B bo'lsa qaysi final — so'rash |

## Windows / muhit
- PowerShell: `$D` va `$d` bir xil — boshqa nom. PATH yangilash: `$env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User")`.
- exFAT flashda venv/node_modules qurilmaydi (`._*.pth`, mklink) — ichki diskda qurib mp4 ni ko'chirish.
- Yuklangan .exe (whisper-cli) xavfsizlik bloki — foydalanuvchidan so'raladi, aylanib o'tilmaydi.
- `montaj.py` (reels-montaj) yo'llari qattiq: `D:\dev`, `D:\mantaj br`, `D:\dev\montajbb\node_modules` (umumiy, o'zgartirilmaydi).
- Yangi loyiha bor-yo'qligini avval `status` bilan tekshirish; tugagan bosqich qayta bajarilmaydi (`--force` yo'q bo'lsa).
- Python 3.10/3.11 da f-string ichida `\` ishlatilmaydi (dvigatel shunga moslangan).

## After Effects (Mustafo paketi, macOS)
- Yangi build oldidan `app.project.close(CloseOptions.DO_NOT_SAVE_CHANGES)` — lib buni o'zi qiladi, shuning uchun AE ni so'ramasdan yopmaslik; ekranda dialog qolsa skript qotadi.
- `layer.scale` foizda (135, 1.35 emas); `parent=` dan keyin bola qiymatlari; keyframe'li xossada `setValue` xato; shape guruhida glyph fon guruhidan oldin; `$.evalFile` hoisting — kutubxona funksiyasi nomini takrorlamaslik; ternary ikkala shoxni bajaradi; shape pozitsiyasini aniq berish; gradText bola opacity meros olmaydi.
- Shape layerda blur/soya chegarada kesiladi → butun kadr solid + radial Ramp + Screen.
- aerender'ni `( ... ) &` bilan fonga qo'ymaslik; osilgan `aerendercore` → pkill.
- Render "Best Settings" + "H.264 - Match Render Settings - 15 Mbps".

## Remotion
- Subtitr sahifa boshi kadrida shaffof (spring) — 5–10 kadr keyin tekshirish; `len = round(end*fps) - from`.
- 2 qatorga o'tib ketdi → maxChars 22 + nowrap + shrift ×0.88.
- Icons8 qora → `filter: invert(1)`; rangli (verified) uchun keepColor.
- Birinchi render Chrome Headless Shell (~131 MB) yuklaydi; `render` skripti faqat `Reel` ni — boshqa kompozitsiya id aniq.
- Scenes2.tsx dagi mojibake (`К»`, `вЂ”`) → ʻ, —, →, ✓ bilan almashtirish (UTF-8 saqlash).
- Reel.tsx musiqa 0.08/3 s vs standart 0.1/7.1 s — standart MUSIC_START/MUSIC_VOLUME.

## Ish tartibi xatolari (buyurtmachi tanqidlari)
- v4 Italiya reel (katta oq oddiy subtitr, ko'k-oltin kartalar, sariq strelkalar, statik/bachkana grafika) — rad etilgan, qayta ishlatilmaydi.
- "Juda markazga taqib yuboribsan" — yon kartalar x≈80 dan.
- Panel videodan katta (v1) — ikkala karta bir xil o'lcham (940x590).
- Referens berilsa faqat layout/motion g'oyasi olinadi, ranglar/shriftlar/logolar emas (ko'k ranglar xato ko'chirilgan edi).
- 3D ikonkalar yoqmagan → tekis oq grafika.
- Standartlarni, shriftlarni, ranglarni qayta so'ramaslik; "finish without waiting" dan yangisi: avval tahlil + musiqa/material so'rov, keyin montaj (tokenni tejash).
