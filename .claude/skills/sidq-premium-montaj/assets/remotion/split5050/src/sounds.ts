import { staticFile } from "remotion";

// Fon musiqasi (D:\MONTAJ BR dan nusxa)
export const MUSIC = staticFile("music/background.m4a");
// Doimiy qoida (foydalanuvchi so'rovi): qo'shiq jim intro'siz, beat boshlanadigan joydan
// (7.1 s) boshlansin — video boshlanishi bilan musiqa ham darrov eshitilsin.
export const MUSIC_START = 7.1; // soniya; trimBefore={Math.round(MUSIC_START * fps)}
// Balandlik: 0.14 baland deyildi -> standart 0.1, fade-in 3 kadr
export const MUSIC_VOLUME = 0.1;

// SFX pack (art_vfxs) — public/sfx ichida
const sfx = (name: string) => staticFile(`sfx/${name}`);

export const SFX = {
  whoosh1: sfx("Whoosh  (1).mp3"),
  whoosh2: sfx("Whoosh  (2).mp3"),
  whoosh3: sfx("Whoosh  (3).mp3"),
  whoosh4: sfx("Whoosh  (4).mp3"),
  whoosh5: sfx("Whoosh  (5).mp3"),
  whoosh8: sfx("Whoosh  (8).mp3"),
  transition: sfx("ES_Medium, Video Transition, Motion 01 - Epidemic Sound.mp3"),
  popBubble: sfx("Cinematic Sound Design - Cartoonish - Popping Bubble.aac"),
  popVase: sfx("Cinemear - Graphix - Pop Finger Drum On A Tiny Vase.aac"),
  popBurst: sfx("DeanKR - Graphical Essence - Pop Burst Speech Bubble.wav"),
  popBurstSmall: sfx("DeanKR - Graphical Essence - Small Pop Burst Speech Bubble.wav"),
  popUp: sfx("ES_Pop Up, Alert Tones - Epidemic Sound.mp3"),
  select: sfx("ES_Select, Soft Round Pluck, Short, Reverb - Epidemic Sound.mp3"),
  click: sfx("ES_Mouse, SteelSeries, Right Click, Various Single - Epidemic Sound.mp3"),
  ticks: sfx("Chad Grove - Wood UI - Ascending Ticks.aac"),
  mechanical: sfx("CB Sounddesign - Prime Logos - Winding Action Mechanical UI.wav"),
  confirm: sfx("Sound Response - Solid Ui - Positive Confirmation Bouncy Cheerful.wav"),
  waterDrop: sfx("freesound_community-water-drop-85731.mp3"),
  discordLeave: sfx("Discord Leave - Sound Effect (HD) - Gaming Sound FX.mp3"),
};
