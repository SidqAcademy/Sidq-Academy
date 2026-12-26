# 04 — Tadqiqot: 20 raqobatchi, trend, B-roll, musiqa manbalari, faktlar

Hammasi musiqa kutish vaqtida bajariladi va `19_TREND_RESEARCH/`, `20_COMPETITOR_ANALYSIS/` ga sana bilan yoziladi. **Ko'rilmagan video "ko'rildi" deyilmaydi; statistika to'qilmaydi; internet yo'q bo'lsa "bajarilmadi" deb yoziladi.**

## 20 ta raqobatchi (majburiy, har montajdan oldin)
1. Mavzu/nisha aniqlanadi (masalan "Italiya grant", "Türkiye Bursları hujjat", "IELTS").
2. Kamida **30 nomzod** yig'iladi, eng sifatli **20 tasi** chuqur tahlil qilinadi. Bozorlar: O'zbekiston, AQSH, Buyuk Britaniya, Kanada, Germaniya, Italiya, Fransiya, Turkiya, Saudiya, BAA, Qatar, Rossiya, Qozog'iston, Koreya, Xitoy, Yaponiya, Singapur, Avstraliya, Hindiston. Platformalar: Instagram Reels, TikTok, YouTube Shorts/YouTube, Pinterest, TikTok Creative Center, Meta Ads Library, Behance, Vimeo, rasmiy universitet sahifalari. O'zbek namunalar (Bobur aka bergan): wss_international_academy, farrukh_umataliev, taallamuz, target_consulting.uz — o'rganish uchun, logo/brend/videolari ko'chirilmaydi.
3. Jadval ustunlari (har video): havola · muallif · mamlakat · sana · ochiq statistika (faqat ko'rinib turgani) · birinchi soniya · hook · storytelling · rakurs · B-roll · ritm (kesim chastotasi) · rang · yorug'lik · ovoz · musiqa · sound design · subtitr · shrift · animatsiya · transition · hissiy ta'sir · CTA · kuchli/zaif · bizga qanday qo'llash.
4. Chiqish: 5 ta umumiy pattern + bizning videoning vaqt chizig'iga moslash (qaysi soniyada qaysi usul).
5. Vositalar (mavjud bo'lsa): WebSearch (standard → kerak bo'lsa extended), Firecrawl `firecrawl_search`/`firecrawl_scrape`, Exa, vidIQ `vidiq_instagram_tiktok_outlier_search`, `vidiq_tiktok_profile_videos`, `vidiq_ig_profile_reels`, `vidiq_watch_shortform_content`, `vidiq_trending_videos`; brauzer bo'lsa kadrma-kadr ko'rish (`video.currentTime`). Faqat g'oya/struktura olinadi, matn/rang/logo emas.

## Trend (avval 7 kun, keyin 30 kun)
Instagram/TikTok/Shorts trendlari (O'zbekiston + jahon): musiqa, caption dizayni, motion, hook, storytelling, reklama uslubi, SFX, kompozitsiya. Vositalar: vidIQ `vidiq_trend_radar`/`vidiq_trending_videos`/`vidiq_tiktok_trending_sound_search`, Viberate (musiqa chartlari), WebSearch, TikTok Creative Center (brauzer). Har trend SIDQ brendiga moslanadi; bachkana/sifatsiz trend olinmaydi. "Kecha ishlagan bugun ham ishlaydi" deb taxmin qilinmaydi. Doimiy monitoring xizmati yo'q bo'lsa har buyurtmada yangidan.

## Hook 5 variant
Emotional · Curiosity · Problem · Visual · Unexpected Fact → baholash (auditoriya og'rig'i, 0–1 s ta'sir, ovozsiz o'qilishi, haqiqat) → eng kuchlisi. 0.0–0.8 s eng kuchli kadr; 0.8–2.0 mavzuni ochuvchi kadr; 2.0–4.0 qiziqishni kuchaytiruvchi; keyin spikerga tabiiy o'tish. Yolg'on va'da yo'q.

## B-roll
- Har muhim gap/hissiy nuqta uchun 3–5 nomzod, eng yaxshisi. Mezon: mazmunga moslik, emotsiya, tiniqlik, tabiiy yorug'lik, rang uyg'unligi, kinematik kompozitsiya, kamera harakati, fokus, vertikalga moslik, haqiqiylik. Real 4K/60fps, dron, close-up, haqiqiy talaba hayoti; AI ko'rinish, suv belgisi, piksel, soxta/boshqa davlat universiteti, sababsiz takror — yo'q.
- Manbalar: Pexels (API kaliti bepul; yuklash havolasi `videos.pexels.com` ga yo'naltirilishi tekshiriladi), Pixabay, Mixkit, Coverr, Videvo, Unsplash; rasmiy universitet/turizm sahifalari; SIDQ arxivi (`03_BROLL_LIBRARY`, `04_COUNTRIES`, `05_UNIVERSITIES`); vidIQ `vidiq_find_broll` (kredit bo'lsa). Pinterest/Instagram/TikTok/Google — faqat referens topish; asl manba va huquq aniqlanadi.
- Yuklashdan oldin ro'yxat: fayl nomi, sayt, hajm, litsenziya. Ledger `03_BROLL_LIBRARY/ledger.json`: har klip qaysi loyihada ishlatildi (takror yo'q). Klip gap davomiyligidan uzunroq (+4 s) kesiladi; chetiga yengil blur, intro zoom 5%, radial vinyetka, xromatik aberratsiya yengil (reels-montaj `broll`).
- Nomlangan joy real bo'lishi shart (taniladigan bino bilan tekshiriladi).

## Faktlar (3 bosqich)
Har da'vo → web qidiruv → rasmiy manba (universitet/stipendiya sahifasi) → `fxj-script-tahlil.md`/post matniga havola, tekshirilgan sana, deadline vaqt zonasi, davriy kontrakt vs bir martalik to'lov. Noma'lum fakt "taxminiy" deb belgilanadi yoki olib tashlanadi; ovoz qayta yozilmaydi, xato faqat belgilanadi. Kafolat so'zlari yo'q. Turkiya — faqat Türkiye Bursları. Talaba shaxsiy ma'lumotlari (pasport, telefon, bank) hech qachon kadrga/postga chiqmaydi.

## Musiqa manbalari (5 taklif uchun)
Instagram/TikTok trend ovozlari (vidIQ trending sound, TikTok Creative Center), Viberate (track/playlist chartlari: Spotify, TikTok, Shazam), WebSearch "reels trending audio <hafta>", Instagram musiqa kutubxonasi (reklama uchun ruxsatli), Epidemic/Artlist (Bobur aka obunasi bo'lsa), Pixabay Music/Mixkit (bepul litsenziya). Jadvalda reklama (biznes akkaunt) uchun foydalanish holati alohida ustun. Himoyalangan trek ko'chirilmaydi.

## Hisobot formati (tadqiqot)
`20_COMPETITOR_ANALYSIS/<sana>_<mavzu>.md` (jadval) + `19_TREND_RESEARCH/<sana>.md` (7/30 kun) + `fxj-script-tahlil.md` (Qism | Vaqt | Ulush | Ovoz | Ekranda; v(n-1)→v(n); faktlar jadvali). Bobur akaga faqat xulosa: 5 pattern, tanlangan hook, 5 musiqa, B-roll ro'yxati.
