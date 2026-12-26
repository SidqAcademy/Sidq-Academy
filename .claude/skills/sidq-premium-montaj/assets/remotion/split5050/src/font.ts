import { loadFont } from "@remotion/google-fonts/Montserrat";
import { loadFont as loadPoppins } from "@remotion/google-fonts/Poppins";

// Montserrat latin-ext: oʻ / gʻ (U+02BB) glifini ko'taradi — tepadagi motion uchun
export const { fontFamily } = loadFont("normal", {
  weights: ["500", "700", "800"],
  subsets: ["latin", "latin-ext"],
});

// Poppins — subtitrlar uchun (namunadagi uslub)
export const { fontFamily: subtitleFont } = loadPoppins("normal", {
  weights: ["600", "700"],
  subsets: ["latin", "latin-ext"],
});
