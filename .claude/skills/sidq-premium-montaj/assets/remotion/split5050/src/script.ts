import type { Caption } from "@remotion/captions";

// Videodagi gap: har bir jumla [boshlanish s, tugash s, matn].
// Vaqtlar Whisper'dan olingan, matn qo'lda o'zbekchaga tiklangan.
// "?" bilan belgilangan jumlalar aniq eshitilmagan — matnni tekshirib, shu yerda tuzating.
export const PHRASES: [number, number, string][] = [
  [0.05, 3.2, "Sahifangizga kirgan odam siz kimligingizni bilarmidi?"],
  [3.2, 4.37, "Koʻpchilik: ha, biladi."],
  [4.37, 4.93, "Bilmaydi!"],
  [4.93, 7.2, "Lekin yangi kirgan odam hech nimani bilmaydi."],
  [7.2, 10.24, "Odamlar profilga kirib: bu kim? Bu odamdan nima olaman?"],
  [10.24, 11.1, "Bilmaydi!"],
  [11.1, 13.36, "Lekin javob topmasa, chiqib ketadi."],
  [13.36, 18.24, "Shuning uchun sizda Instagram profilingiz opisaniyasida shunga oʻxshash jumla boʻlishi kerak."],
  [18.38, 22.2, "Misol uchun, biznesingiz mijozlarga nima beradi?"], // ?
  [22.2, 24.18, "Eng muhim jumla:"], // ?
  [24.18, 30.44, "mijozlaringiz haqida, ularning natijasi haqida yozing."], // ?
  [30.44, 34.08, "Shunda sahifangizga kirgan har bir inson obuna boʻlmay chiqib ketmaydi."],
];

// Video 2: vaqtlar Whisper'dan, matn qo'lda o'zbekchaga tiklangan. "?" — aniq eshitilmagan joylar.
// Video 3 — Whisper vaqtlari + tiklangan o'zbekcha matn
export const PHRASES_3: [number, number, string][] = [
  [0.05, 1.6, "Koʻpchilik kompaniya rahbarlari"],
  [1.6, 3.86, "faqatgina target, videolar"],
  [3.86, 4.56, "boʻlsa bas,"],
  [4.56, 6.68, "shulardan chiqqan natija yetadi deb oʻylaydi."],
  [6.68, 8.76, "Lekin odamlar sizning kompaniyangizga emas,"],
  [8.76, 9.6, "sizga ishonadi."],
  [9.6, 11.72, "Siz shaxsiyatingizni yoritib bersangiz,"],
  [11.72, 13.99, "ularning miyasida bu odam yaxshi odam"],
  [13.99, 15.28, "degan fikir paydo boʻladi."],
  [15.28, 17.3, "Siz ekspertligingizni yoritib bersangiz,"],
  [17.3, 19.75, "bu odamga ishini topshirsa boʻladi"],
  [19.75, 21.0, "degan fikir uygʻonadi."],
  [21.0, 22.08, "Sizni birinchi koʻrgan odam"],
  [22.08, 23.0, "siz bilan tanishadi,"],
  [23.0, 24.56, "qanaqa odam ekaningizni biladi,"],
  [24.56, 26.83, "keyin sizning xizmatingizga qiziqadi"],
  [26.83, 28.56, "va sotib olish osonlashadi."],
  [28.56, 30.2, "Eng asosiysi,"],
  [30.2, 32.28, "siz ijtimoiy tarmoqlarda kuniga"],
  [32.28, 33.04, "bir dona boʻlsa ham"],
  [33.04, 34.4, "video qoʻyib ketadigan boʻlsangiz,"],
  [34.4, 36.0, "bu jarayonni osonlashtiradi,"],
  [36.0, 38.24, "sizga boʻlgan ishonchni mustahkamlaydi."],
  [38.24, 39.18, "Instagram yuritish haqida"],
  [39.18, 40.68, "koʻproq maʼlumot olmoqchimisiz?"],
  [40.68, 42.1, "Unda sahifamga obuna boʻling."],
];

export const PHRASES_2: [number, number, string][] = [
  [0.09, 1.39, "Instagramga video olaman deb,"],
  [1.39, 2.55, "shijoatingiz joʻshib,"],
  [2.55, 3.78, "kamerani qoʻlingizga oldingiz-u,"],
  [3.78, 5.28, "lekin nima gapirishni bilmayapsizmi?"],
  // 2.55-3.78 Whisper: "kamerini kolingiz galdiyngizle" → "oldingiz-u"
  [5.28, 6.91, "Ammo shijoat toʻxtab qoladi."],
  [6.91, 8.25, "Video uchun gʻoya kerak,"],
  [8.25, 8.98, "mavzu kerak."],
  [8.98, 10.3, "Hech kim bunga vaqt ajratmaydi"],
  [10.3, 11.8, "va Instagramga video qoʻyilmaydi."],
  [11.8, 13.0, "Mavzu oʻylab topilmaydi,"],
  [13.0, 14.96, "atrofdagi mijozlardan olinadi."],
  [14.96, 17.52, "Mijozlaringiz, auditoriyangiz sizdan nima soʻraydi?"], // ?
  [17.52, 19.37, "Beshta mijozingizni analiz qiling"],
  [19.37, 22.24, "va ulardan keyin har biriga video olib chiqing."],
  [22.24, 24.84, "Shunda Instagramingiz uchun 5 ta video tayyor degani."],
  [24.84, 26.32, "Eng asosiysi shundaki,"],
  [26.32, 27.99, "odamlar siz nima qoʻyganingizga emas,"],
  [27.99, 29.6, "oʻzlarining ehtiyojlari va"],
  [29.6, 30.98, "oʻz muammolariga"],
  [30.98, 33.0, "sizning kontentingizdan yechim qidirishadi."],
];

// Jumla vaqtini so'zlarga harf soniga qarab taqsimlaymiz
export const captionsFromPhrases = (phrases = PHRASES): Caption[] => {
  const out: Caption[] = [];
  for (const [start, end, text] of phrases) {
    const words = text.split(/\s+/).filter(Boolean);
    const total = words.reduce((a, w) => a + w.length + 1, 0);
    let t = start * 1000;
    const span = (end - start) * 1000;
    for (const w of words) {
      const d = ((w.length + 1) / total) * span;
      out.push({ text: w, startMs: Math.round(t), endMs: Math.round(t + d), timestampMs: Math.round(t + d / 2), confidence: 1 });
      t += d;
    }
  }
  return out;
};
