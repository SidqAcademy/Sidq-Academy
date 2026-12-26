#!/usr/bin/env python3
"""
sidq_montaj.py — SIDQ Premium Montaj dvigateli (ffmpeg + Python, Windows / Linux / macOS).

Bitta xom videodan postga tayyor 1080x1920 Reels: tahlil → transkript → kesish →
subtitr/yozuv (ASS, 24 ta dizayn) → zoom → SFX → musiqa (duck) → render → QC → topshirish.

Buyruqlar (hammasi `python sidq_montaj.py <buyruq> --help` bilan):
  doctor                       vositalarni tekshiradi (ffmpeg, kodeklar, python, node, whisper, shriftlar)
  init-library ROOT            SIDQ-PREMIUM-MEDIA kutubxonasini (30 papka) yaratadi
  init VIDEO --name N --brand sidq|bobur [--lib ROOT]
  analyze PROJECT              probe, proxy, kadrlar, pauzalar, sahnalar, yuz, HDR
  transcribe PROJECT           faster-whisper (uz) so'z vaqtlari; model bo'lmasa aniq xabar
  words-from-text PROJECT --text matn.txt   Whisper ishlamasa: matnni nutq oraliqlariga taqsimlaydi
  cutlist PROJECT              pauzalarni qisqartirish ro'yxati (kesish-royxati.json)
  music-brief PROJECT          5 ta musiqa taklifi shabloni + "kutish" holati (majburiy pauza)
  music-set PROJECT FILE       musiqa faylini qo'shadi, drop/beat topadi
  captions PROJECT             plan.json + captions.ass + overlays.json + .srt
  sfx PROJECT                  haqiqiy SFX trekini yig'adi (sfx.wav), ≈ -30 LUFS
  render PROJECT [--draft]     yakuniy render (zoom, ASS, gradient, logo, duck, loudnorm -14)
  qc PROJECT|VIDEO             texnik tekshiruv 5 blok + hisobot + kontakt-varaq
  deliver PROJECT              final, master, mobil preview, 3 muqova, SRT, hisobot, post matni
  status PROJECT               bosqichlar holati (resume uchun)
  brandkit --logo PNG --brand sidq   logodan palitra taklifi

Qoidalar manbai: ../SKILL.md va ../references/. Hech qanday pullik xizmat chaqirilmaydi.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import math
import os
import platform
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
ASSETS = SKILL / "assets"
FONTS_DIR = ASSETS / "fonts"
SFX_DIR = ASSETS / "sfx"
BRANDS_DIR = ASSETS / "brands"
PRESETS_FILE = ASSETS / "caption_presets.json"

W, H = 1080, 1920
SAFE = {"x0": 150, "x1": 930, "y0": 230, "y1": 1595}
IG_TOP, IG_BOTTOM = 220, 380  # Instagram UI qoplaydigan joylar
TARGET_LUFS, TARGET_TP = -14.0, -1.0
LOUDNORM_TP = -1.0  # loudnorm maqsadi; alimiter 0.85 (-1.4 dBFS) true peak oshib ketishini ushlaydi
MUSIC_UNDER_VOICE_DB = -17.0  # nutq ostida musiqa ≈ -31 LUFS
SFX_TRACK_LUFS = -30.0
STAGES = [
    "init",
    "analyze",
    "transcribe",
    "cutlist",
    "music_wait",
    "music",
    "captions",
    "sfx",
    "render",
    "qc",
    "deliver",
]

LIBRARY_FOLDERS = [
    "01_RAW_VIDEOS",
    "02_TRANSCRIPTS",
    "03_BROLL_LIBRARY",
    "04_COUNTRIES",
    "05_UNIVERSITIES",
    "06_MUSIC_LIBRARY",
    "07_SOUND_EFFECTS",
    "08_PREMIUM_FONTS",
    "09_CAPTION_PRESETS",
    "10_ANIMATION_PRESETS",
    "11_COLOR_PRESETS",
    "12_TRANSITIONS",
    "13_BRAND_ASSETS",
    "14_PROJECTS",
    "15_PROXY_FILES",
    "16_RENDER_CACHE",
    "17_EXPORTS",
    "18_QUALITY_CONTROL",
    "19_TREND_RESEARCH",
    "20_COMPETITOR_ANALYSIS",
    "21_THUMBNAILS",
    "22_STORIES",
    "23_REELS",
    "24_YOUTUBE",
    "25_TELEGRAM",
    "26_ARCHIVE",
    "27_LEARNINGS",
    "28_APPROVED_EXAMPLES",
    "29_REJECTED_EXAMPLES",
    "30_MOBILE_DELIVERY",
]
LIBRARY_DESC = {
    "01_RAW_VIDEOS": "Xom videolar (telefon MOV/MP4). Hech qachon o'chirilmaydi, ustiga yozilmaydi.",
    "02_TRANSCRIPTS": "words.json, transcript.txt, SRT nusxalari (loyiha nomi bilan).",
    "03_BROLL_LIBRARY": "Litsenziyali B-roll (Pexels/Pixabay/Mixkit/Coverr/rasmiy). Har klip yonida .json: manba, litsenziya, mavzu, sifat.",
    "04_COUNTRIES": "Davlatlar bo'yicha B-roll va faktlar (Italiya, Turkiya, Koreya...).",
    "05_UNIVERSITIES": "Rasmiy kampus videolari va rasmlar, manba havolasi bilan.",
    "06_MUSIC_LIBRARY": "Buyurtmachi yuborgan / litsenziyali musiqa. Har trek yonida .json: nom, ijrochi, huquq, drop vaqti.",
    "07_SOUND_EFFECTS": "Faqat haqiqiy yozilgan SFX. Rol nomlari: cut-swoosh, tick, pop, click, check, impact, riser, whoosh, chime.",
    "08_PREMIUM_FONTS": "Shriftlar (OFL). Skill assets/fonts dan nusxa.",
    "09_CAPTION_PRESETS": "caption_presets.json nusxasi va loyihaga mos variantlar.",
    "10_ANIMATION_PRESETS": "Zoom jadvallari, kirish/chiqish profillari (JSON).",
    "11_COLOR_PRESETS": "Rang presetlari (odatda ishlatilmaydi: kamera rangi saqlanadi). HLG tone-map LUT lari.",
    "12_TRANSITIONS": "O'tish turlari va parametrlari.",
    "13_BRAND_ASSETS": "Logo PNG (fonsiz), brand JSON, ranglar.",
    "14_PROJECTS": "Har video uchun loyiha papkasi (state.json bilan). Resume shu yerdan.",
    "15_PROXY_FILES": "Yengil proxy nusxalar (tahlil uchun). Final render FAQAT originaldan.",
    "16_RENDER_CACHE": "Oraliq renderlar, test kadrlar. Tozalanishi mumkin.",
    "17_EXPORTS": "Final MP4 lar (master, reels, mobil preview).",
    "18_QUALITY_CONTROL": "QC hisobotlari, kontakt-varaqlar.",
    "19_TREND_RESEARCH": "Trend tahlillari (sana bilan). 7 va 30 kunlik.",
    "20_COMPETITOR_ANALYSIS": "20 ta raqobatchi tahlili jadvallari (havola, sana, kuzatilgan statistika).",
    "21_THUMBNAILS": "Muqovalar (3 ta/video), 1080x1920 va 1080x1350.",
    "22_STORIES": "Story variantlari.",
    "23_REELS": "Reels uchun tayyor fayllar.",
    "24_YOUTUBE": "Shorts/uzun video eksportlar, title/description.",
    "25_TELEGRAM": "Telegram MP4 va post matnlari.",
    "26_ARCHIVE": "Eski versiyalar (final tasdiqlangandan keyin).",
    "27_LEARNINGS": "Har loyiha yakunida saboqlar: nima ishladi, nima yoqmadi.",
    "28_APPROVED_EXAMPLES": "Tasdiqlangan namunalar (etalon).",
    "29_REJECTED_EXAMPLES": "Rad etilgan uslublar (qayta ishlatilmaydi).",
    "30_MOBILE_DELIVERY": "Telefondan ochiladigan yengil nusxalar.",
}

IS_WIN = platform.system() == "Windows"


# ----------------------------------------------------------------------------- utils
def log(msg: str) -> None:
    print(msg, flush=True)


def now() -> str:
    return _dt.datetime.now().astimezone().isoformat(timespec="seconds")


def which(name: str) -> str | None:
    return shutil.which(name)


def run(
    cmd: list[str], check: bool = True, capture: bool = True, timeout: int | None = None
) -> subprocess.CompletedProcess:
    cmd = [str(c) for c in cmd]
    try:
        cp = subprocess.run(cmd, check=False,
            capture_output=capture,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
    except FileNotFoundError:
        raise SystemExit(
            f"XATO: dastur topilmadi: {cmd[0]} (doctor buyrug'ini ishga tushiring)"
        )
    if check and cp.returncode != 0:
        err = (cp.stderr or "")[-2500:]
        raise SystemExit(f"XATO ({cmd[0]} kod {cp.returncode}):\n{err}")
    return cp


def ffprobe_json(path: Path) -> dict:
    cp = run(
        [
            "ffprobe",
            "-v",
            "error",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            path,
        ]
    )
    return json.loads(cp.stdout or "{}")


def read_json(p: Path, default=None):
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding="utf-8-sig"))


def write_json(p: Path, data) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")


def write_text(p: Path, text: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def fmt_t(t: float) -> str:
    m, s = divmod(max(0.0, t), 60)
    return f"{int(m):02d}:{s:05.2f}"


def hex_to_ass(hex_color: str, alpha: float = 0.0) -> str:
    """#RRGGBB (+ alpha 0..1 shaffoflik) -> &HAABBGGRR"""
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    a = int(round(max(0.0, min(1.0, alpha)) * 255))
    return f"&H{a:02X}{b:02X}{g:02X}{r:02X}"


def ass_time(t: float) -> str:
    t = max(0.0, t)
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h:d}:{m:02d}:{s:05.2f}"


def srt_time(t: float) -> str:
    t = max(0.0, t)
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = int(t % 60)
    ms = int(round((t - int(t)) * 1000))
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def load_brand(name: str) -> dict:
    p = BRANDS_DIR / f"{name}.json"
    if not p.exists():
        raise SystemExit(f"XATO: brend topilmadi: {p}")
    return read_json(p)


def load_presets() -> list[dict]:
    data = read_json(PRESETS_FILE, {"presets": []})
    return data["presets"]


# ----------------------------------------------------------------------------- project / state
class Project:
    def __init__(self, path: Path):
        self.dir = Path(path).resolve()
        self.state_file = self.dir / "state.json"
        if not self.state_file.exists():
            raise SystemExit(f"XATO: loyiha topilmadi (state.json yo'q): {self.dir}")
        self.state = read_json(self.state_file)

    # paths
    @property
    def name(self) -> str:
        return self.state["name"]

    @property
    def brand(self) -> dict:
        return load_brand(self.state["brand"])

    @property
    def source(self) -> Path:
        return Path(self.state["source"]["path"])

    def p(self, *parts) -> Path:
        q = self.dir.joinpath(*parts)
        q.parent.mkdir(parents=True, exist_ok=True)
        return q

    def save(self) -> None:
        self.state["updated"] = now()
        write_json(self.state_file, self.state)

    def mark(self, stage: str, done: bool = True, **info) -> None:
        st = self.state.setdefault("stages", {})
        st[stage] = {"done": done, "at": now(), **info}
        self.save()

    def is_done(self, stage: str) -> bool:
        return bool(self.state.get("stages", {}).get(stage, {}).get("done"))

    def need(self, stage: str, hint: str) -> None:
        if not self.is_done(stage):
            raise SystemExit(f"XATO: avval '{stage}' bosqichi kerak → {hint}")

    @property
    def analysis(self) -> dict:
        return read_json(self.p("02_analysis", "analysis.json"), {})

    @property
    def words(self) -> list[dict]:
        return read_json(self.p("03_transcript", "words.json"), [])

    @property
    def cuts(self) -> list[dict]:
        return read_json(self.p("04_edit", "kesish-royxati.json"), {"segments": []})[
            "segments"
        ]


# ----------------------------------------------------------------------------- doctor
def ff_has(kind: str, name: str) -> bool:
    flag = {"filter": "-filters", "encoder": "-encoders", "decoder": "-decoders"}[kind]
    cp = run(["ffmpeg", "-hide_banner", flag], check=False)
    return re.search(rf"\s{re.escape(name)}\s", cp.stdout or "") is not None


def py_has(mod: str) -> bool:
    import importlib.util

    return importlib.util.find_spec(mod) is not None


def whisper_cache_models() -> list[str]:
    roots = []
    hf = os.environ.get("HF_HOME")
    if hf:
        roots.append(Path(hf) / "hub")
    roots.append(Path.home() / ".cache" / "huggingface" / "hub")
    found = []
    for r in roots:
        if r.exists():
            for d in r.glob("models--*whisper*"):
                found.append(d.name.replace("models--", "").replace("--", "/"))
    return sorted(set(found))


def cmd_doctor(args) -> None:
    rows = []

    def add(name, ok, note=""):
        rows.append((name, "OK" if ok else "YO'Q", note))

    ff = which("ffmpeg")
    fp = which("ffprobe")
    add("ffmpeg", bool(ff), ff or "winget install Gyan.FFmpeg / brew install ffmpeg")
    add("ffprobe", bool(fp), fp or "")
    if ff:
        ver = (
            run(["ffmpeg", "-version"], check=False).stdout.splitlines()[0]
            if ff
            else ""
        )
        rows.append(("ffmpeg versiya", "", ver))
        for f in [
            "ass",
            "subtitles",
            "loudnorm",
            "afftdn",
            "deesser",
            "acompressor",
            "sidechaincompress",
            "zoompan",
            "xfade",
            "silencedetect",
            "ebur128",
            "blackdetect",
            "freezedetect",
            "huesaturation",
            "zscale",
            "tonemap",
        ]:
            add(
                f"filter:{f}",
                ff_has("filter", f),
                ""
                if ff_has("filter", f)
                else (
                    "ixtiyoriy"
                    if f in ("zscale", "tonemap", "huesaturation")
                    else "kerak"
                ),
            )
        for e in ["libx264", "h264_nvenc", "h264_qsv", "h264_amf", "hevc_nvenc", "aac"]:
            add(
                f"encoder:{e}",
                ff_has("encoder", e),
                "GPU" if e != "libx264" and e != "aac" else "",
            )
    add("python", True, sys.version.split()[0])
    for m, note in [
        ("numpy", "kerak"),
        ("cv2", "yuz (opencv-python-headless)"),
        ("PIL", "kontakt-varaq (pillow)"),
        ("soundfile", "SFX trek"),
        ("pyloudnorm", "LUFS o'lchov"),
        ("librosa", "beat/drop"),
        ("faster_whisper", "transkript"),
        ("scenedetect", "ixtiyoriy"),
    ]:
        add(f"py:{m}", py_has(m), note)
    models = whisper_cache_models()
    add(
        "whisper model kesh",
        bool(models),
        ", ".join(models)
        if models
        else "birinchi transcribe internetdan yuklaydi (medium ≈1.5 GB)",
    )
    nd = which("node")
    npx = which("npx")
    add(
        "node",
        bool(nd),
        run(["node", "--version"], check=False).stdout.strip()
        if nd
        else "winget install OpenJS.NodeJS.LTS (Remotion uchun, ixtiyoriy)",
    )
    add("npx", bool(npx), "")
    for tpl in ["reels-montaj", "split5050"]:
        nm = ASSETS / "remotion" / tpl / "node_modules"
        add(f"remotion:{tpl} node_modules", nm.exists(), "npm install (ixtiyoriy)")
    fonts = sorted(p.name for p in FONTS_DIR.glob("*.ttf"))
    add(
        "shriftlar",
        len(fonts) >= 6,
        f"{len(fonts)} ta: " + ", ".join(fonts[:6]) + ("..." if len(fonts) > 6 else ""),
    )
    roles = sfx_roles_available()
    add(
        "SFX rollari",
        bool(roles),
        ", ".join(f"{k}:{v.name}" for k, v in roles.items())
        if roles
        else "assets/sfx bo'sh",
    )
    missing_roles = [
        r for r in ["cut-swoosh", "impact", "riser", "whoosh"] if r not in roles
    ]
    if missing_roles:
        add(
            "SFX yetishmaydi",
            False,
            "07_SOUND_EFFECTS ga qo'ying: "
            + ", ".join(missing_roles)
            + " (bo'lmasa o'sha joy jim qoladi)",
        )
    add("espeak-ng (test ovoz)", bool(which("espeak-ng")), "faqat sinov uchun")
    add("OS", True, f"{platform.system()} {platform.release()} | CPU {os.cpu_count()}")
    wmax = max(len(r[0]) for r in rows)
    for n, ok, note in rows:
        log(f"{n.ljust(wmax)}  {ok.ljust(5)}  {note}")
    if getattr(args, "json", False):
        write_json(
            Path(args.json),
            [{"name": n, "ok": ok, "note": note} for n, ok, note in rows],
        )


# ----------------------------------------------------------------------------- library
def cmd_init_library(args) -> None:
    root = Path(args.root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    for f in LIBRARY_FOLDERS:
        d = root / f
        d.mkdir(exist_ok=True)
        rd = d / "README.md"
        if not rd.exists():
            write_text(rd, f"# {f}\n\n{LIBRARY_DESC.get(f, '')}\n")
    # skill assets nusxalari
    for src, dst in [
        (FONTS_DIR, root / "08_PREMIUM_FONTS" / "skill-fonts"),
        (SFX_DIR, root / "07_SOUND_EFFECTS" / "skill-sfx"),
        (PRESETS_FILE, root / "09_CAPTION_PRESETS" / "caption_presets.json"),
    ]:
        if src.is_dir():
            shutil.copytree(src, dst, dirs_exist_ok=True)
        elif src.exists():
            dst.parent.mkdir(exist_ok=True)
            shutil.copy2(src, dst)
    for b in BRANDS_DIR.glob("*.json"):
        shutil.copy2(b, root / "13_BRAND_ASSETS" / b.name)
    rj = root / "07_SOUND_EFFECTS" / "roles.json"
    if not rj.exists():
        write_json(rj, {"_izoh": "rol → fayl nomi (shu papkada). Faqat haqiqiy yozuvlar. Masalan SFX pack (art_vfxs): cut-swoosh → 'Whoosh  (1).mp3'",
                        "cut-swoosh": "", "whoosh": "", "impact": "", "riser": "", "tick": "skill-sfx/ticks.wav", "pop": "skill-sfx/pop.wav",
                        "click": "skill-sfx/click.wav", "check": "skill-sfx/ping2.wav", "chime": "skill-sfx/chime.wav"})
    write_json(
        root / "library.json",
        {
            "created": now(),
            "version": 1,
            "folders": LIBRARY_FOLDERS,
            "skill": str(SKILL),
            "note": "SIDQ-PREMIUM-MEDIA: doimiy media kutubxona",
        },
    )
    log(f"Kutubxona tayyor: {root} ({len(LIBRARY_FOLDERS)} papka)")


# ----------------------------------------------------------------------------- init
def probe_source(path: Path) -> dict:
    info = ffprobe_json(path)
    v = next(
        (s for s in info.get("streams", []) if s.get("codec_type") == "video"), None
    )
    a = next(
        (s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None
    )
    if not v:
        raise SystemExit("XATO: video oqimi topilmadi")

    def fr(x):
        try:
            n, d = x.split("/")
            return float(n) / float(d) if float(d) else 0.0
        except Exception:
            return float(x or 0)

    fps = fr(v.get("avg_frame_rate", "0/1")) or fr(v.get("r_frame_rate", "30/1"))
    rot = 0
    for sd in v.get("side_data_list", []) or []:
        if "rotation" in sd:
            rot = int(float(sd["rotation"]))
    if "rotate" in (v.get("tags") or {}):
        rot = int(float(v["tags"]["rotate"]))
    w, h = int(v["width"]), int(v["height"])
    if rot in (90, -90, 270, -270):
        w, h = h, w
    transfer = (v.get("color_transfer") or "").lower()
    hdr = (
        "hlg"
        if "arib" in transfer or "hlg" in transfer
        else ("pq" if "smpte2084" in transfer else "none")
    )
    dur = float(info.get("format", {}).get("duration") or v.get("duration") or 0)
    return {
        "path": str(path),
        "width": w,
        "height": h,
        "fps": round(fps, 3),
        "duration": round(dur, 3),
        "rotation": rot,
        "codec": v.get("codec_name"),
        "pix_fmt": v.get("pix_fmt"),
        "color_transfer": transfer,
        "hdr": hdr,
        "color_primaries": v.get("color_primaries"),
        "audio": {
            "codec": a.get("codec_name") if a else None,
            "sample_rate": int(a.get("sample_rate", 0)) if a else 0,
            "channels": int(a.get("channels", 0)) if a else 0,
        },
        "size_mb": round(Path(path).stat().st_size / 1e6, 1),
        "vertical": h > w,
    }


def cmd_probe(args) -> None:
    log(json.dumps(probe_source(Path(args.video)), ensure_ascii=False, indent=1))


def cmd_init(args) -> None:
    src = Path(args.video).resolve()
    if not src.exists():
        raise SystemExit(f"XATO: video yo'q: {src}")
    name = re.sub(r"[^\w\-]+", "-", args.name.strip()).strip("-") or "video"
    lib = Path(args.lib).resolve() if args.lib else None
    base = (lib / "14_PROJECTS") if lib else Path.cwd() / "projects"
    pdir = base / name
    pdir.mkdir(parents=True, exist_ok=True)
    if (pdir / "state.json").exists() and not args.force:
        log(
            f"Loyiha allaqachon bor: {pdir} (davom etish uchun status/analyze; qayta boshlash --force)"
        )
        return
    probe = probe_source(src)
    fps_out = 60 if probe["fps"] >= 50 else 30
    state = {
        "version": 1,
        "name": name,
        "brand": args.brand,
        "lang": args.lang,
        "created": now(),
        "library": str(lib) if lib else None,
        "source": probe,
        "fps_out": fps_out,
        "target": {
            "w": W,
            "h": H,
            "fps": fps_out,
            "lufs": TARGET_LUFS,
            "tp": TARGET_TP,
        },
        "stages": {},
        "version_no": 1,
        "notes": [],
    }
    write_json(pdir / "state.json", state)
    for d in [
        "02_analysis",
        "03_transcript",
        "04_edit",
        "04_captions",
        "05_render",
        "06_qc",
        "07_deliver",
        "tmp",
    ]:
        (pdir / d).mkdir(exist_ok=True)
    prj = Project(pdir)
    prj.mark("init", source=str(src))
    log(f"Loyiha yaratildi: {pdir}")
    log(
        f"Manba: {probe['width']}x{probe['height']} @ {probe['fps']} fps, {probe['duration']} s, HDR={probe['hdr']}, rot={probe['rotation']}"
    )
    if probe["hdr"] != "none":
        log(
            "DIQQAT: HDR (HLG/PQ) manba — renderda tone-map qo'llanadi (zscale bo'lsa), bo'lmasa yumshoq variant."
        )


# ----------------------------------------------------------------------------- analyze
def extract_audio(src: Path, out: Path, sr: int = 16000, ch: int = 1) -> Path:
    run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            src,
            "-vn",
            "-ac",
            str(ch),
            "-ar",
            str(sr),
            "-c:a",
            "pcm_s16le",
            out,
        ]
    )
    return out


def rms_speech_segments(
    wav: Path,
    win: float = 0.025,
    thresh_db_below_p90: float = 24.0,
    min_gap: float = 0.25,
    min_run: float = 0.10,
) -> dict:
    import numpy as np
    import soundfile as sf

    y, sr = sf.read(str(wav), dtype="float32", always_2d=True)
    y = y.mean(axis=1)
    hop = int(sr * win)
    n = len(y) // hop
    if n == 0:
        return {"segments": [], "speech_db": None, "noise_db": None}
    frames = y[: n * hop].reshape(n, hop)
    rms = np.sqrt((frames**2).mean(axis=1)) + 1e-9
    db = 20 * np.log10(rms)
    p90 = float(np.percentile(db, 90))
    noise = float(np.percentile(db, 10))
    thr = p90 - thresh_db_below_p90
    on = db > thr
    segs = []
    i = 0
    while i < n:
        if on[i]:
            j = i
            while j < n and on[j]:
                j += 1
            segs.append([i * win, j * win])
            i = j
        else:
            i += 1
    # merge gaps
    merged = []
    for s in segs:
        if merged and s[0] - merged[-1][1] < min_gap:
            merged[-1][1] = s[1]
        else:
            merged.append(s)
    merged = [s for s in merged if s[1] - s[0] >= min_run]
    pauses = []
    for a, b in zip(merged, merged[1:]):
        pauses.append(
            {
                "start": round(a[1], 3),
                "end": round(b[0], 3),
                "dur": round(b[0] - a[1], 3),
            }
        )
    return {
        "segments": [[round(a, 3), round(b, 3)] for a, b in merged],
        "speech_db": round(p90, 1),
        "noise_db": round(noise, 1),
        "snr_db": round(p90 - noise, 1),
        "pauses": pauses,
        "total": round(n * win, 3),
    }


def detect_scenes(src: Path, thresh: float = 0.30) -> list[float]:
    cp = run(
        [
            "ffmpeg",
            "-v",
            "info",
            "-i",
            src,
            "-vf",
            f"select='gt(scene,{thresh})',showinfo",
            "-an",
            "-f",
            "null",
            "-",
        ],
        check=False,
    )
    times = []
    for m in re.finditer(r"pts_time:([0-9.]+)", cp.stderr or ""):
        times.append(round(float(m.group(1)), 3))
    return times


def measure_loudness(path: Path) -> dict:
    cp = run(
        [
            "ffmpeg",
            "-v",
            "info",
            "-i",
            path,
            "-vn",
            "-af",
            "ebur128=peak=true",
            "-f",
            "null",
            "-",
        ],
        check=False,
    )
    txt = cp.stderr or ""

    def grab(key):
        m = re.search(rf"{key}:\s*(-?[0-9.]+)", txt.split("Summary:")[-1])
        return float(m.group(1)) if m else None

    return {
        "integrated_lufs": grab("I"),
        "lra": grab("LRA"),
        "true_peak_dbtp": grab("Peak"),
    }


def face_track(
    src: Path, duration: float, probe: dict, step: float = 0.5, work: Path | None = None
) -> list[dict]:
    """Haar yuz qutilari (manba koordinatasida). [{t,x,y,w,h}]"""
    try:
        import cv2
        import numpy as np
    except Exception as e:
        log(f"  yuz kuzatuvi o'tkazib yuborildi (opencv yo'q: {e})")
        return []
    if not hasattr(cv2, "CascadeClassifier") or not hasattr(cv2, "data"):
        log("  yuz kuzatuvi o'tkazib yuborildi: cv2.CascadeClassifier yo'q → pip install opencv-python-headless==4.10.0.84")
        return []
    casc_dir = Path(cv2.data.haarcascades)
    front = cv2.CascadeClassifier(str(casc_dir / "haarcascade_frontalface_default.xml"))
    prof = cv2.CascadeClassifier(str(casc_dir / "haarcascade_profileface.xml"))
    sw, sh = probe["width"], probe["height"]
    scale = 960 / max(sw, sh)
    dw, dh = int(sw * scale) // 2 * 2, int(sh * scale) // 2 * 2
    cap = cv2.VideoCapture(str(src))
    out = []
    t = 0.0
    while t < duration:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, frame = cap.read()
        if not ok:
            t += step
            continue
        if probe["rotation"] in (90, -270):
            frame = (
                cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)
                if frame.shape[1] > frame.shape[0] and sh > sw
                else frame
            )
        elif probe["rotation"] in (-90, 270):
            frame = (
                cv2.rotate(frame, cv2.ROTATE_90_COUNTERCLOCKWISE)
                if frame.shape[1] > frame.shape[0] and sh > sw
                else frame
            )
        small = cv2.resize(frame, (dw, dh))
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        faces = front.detectMultiScale(gray, 1.1, 5, minSize=(40, 40))
        if len(faces) == 0:
            faces = prof.detectMultiScale(gray, 1.1, 5, minSize=(40, 40))
        if len(faces) == 0:
            faces = prof.detectMultiScale(cv2.flip(gray, 1), 1.1, 5, minSize=(40, 40))
            faces = [(dw - x - w, y, w, h) for (x, y, w, h) in faces]
        if len(faces):
            x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
            out.append(
                {
                    "t": round(t, 2),
                    "x": int(x / scale),
                    "y": int(y / scale),
                    "w": int(w / scale),
                    "h": int(h / scale),
                }
            )
        t += step
    cap.release()
    # smooth (median k=5)
    if len(out) >= 5:
        import numpy as np

        for key in ("x", "y", "w", "h"):
            arr = np.array([o[key] for o in out], dtype=float)
            sm = arr.copy()
            for i in range(len(arr)):
                sm[i] = np.median(arr[max(0, i - 2) : i + 3])
            for o, v in zip(out, sm):
                o[key] = int(v)
    return out


def compute_reframe(probe: dict, faces: list[dict]) -> dict:
    """Manbani 1080x1920 ga joylash: scale + crop (yuzga markazlangan)."""
    sw, sh = probe["width"], probe["height"]
    s = max(W / sw, H / sh)
    scaled_w, scaled_h = int(round(sw * s)), int(round(sh * s))
    if faces:
        cx = sum(f["x"] + f["w"] / 2 for f in faces) / len(faces) * s
        cy = sum(f["y"] + f["h"] / 2 for f in faces) / len(faces) * s
    else:
        cx, cy = scaled_w / 2, scaled_h * 0.42
    crop_x = int(max(0, min(scaled_w - W, cx - W / 2)))
    # ko'zlar ≈ y 810 bo'lishi uchun vertikal siljish (vertikal manbada odatda 0)
    crop_y = int(max(0, min(scaled_h - H, cy - 760))) if scaled_h > H else 0
    return {
        "scale": round(s, 5),
        "scaled_w": scaled_w,
        "scaled_h": scaled_h,
        "crop_x": crop_x,
        "crop_y": crop_y,
    }


def face_to_out(f: dict, rf: dict) -> dict:
    s = rf["scale"]
    return {
        "t": f["t"],
        "x": int(f["x"] * s - rf["crop_x"]),
        "y": int(f["y"] * s - rf["crop_y"]),
        "w": int(f["w"] * s),
        "h": int(f["h"] * s),
    }


MIN_SIZE = {"hook": 56, "cta": 48, "subtitle": 44, "keyword": 44, "card": 44, "label": 44}  # 01-standartlar: izohlar ≥44 px
FACE_HARD_MARGIN = 24  # yuzning o'zi (ko'z/og'iz/iyak) + 24 px: hech qachon yopilmaydi


def min_size_for(preset: dict, kind: str) -> int:
    return int(preset.get("min_size", MIN_SIZE.get(kind, 44)))


def face_rect(face: dict, margin: int = FACE_HARD_MARGIN) -> tuple[int, int, int, int]:
    """Yuzning o'zi (Haar qutisi) + kichik chegara — qattiq chegara, yaqin planda ham yopilmaydi."""
    x, y, w, h = face["x"], face["y"], face["w"], face["h"]
    return (int(x - margin), int(y - margin), int(x + w + margin), int(y + h + margin))


def union_boxes(boxes):
    if not boxes:
        return None
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def head_box(face: dict, margin: int = 40) -> tuple[int, int, int, int]:
    """Bosh qutisi: tepaga +45%, pastga +25%, yonlarga +12%, +40 px chegara (yuz yopilmasligi qoidasi)."""
    x, y, w, h = face["x"], face["y"], face["w"], face["h"]
    return (
        int(x - w * 0.12 - margin),
        int(y - h * 0.45 - margin),
        int(x + w * 1.12 + margin),
        int(y + h * 1.25 + margin),
    )


def contact_sheet(
    src: Path,
    out_png: Path,
    every: float = 2.0,
    cols: int = 6,
    thumb_w: int = 270,
    probe: dict | None = None,
    labels: bool = True,
) -> Path:
    from PIL import Image, ImageDraw

    tmp = out_png.parent / (out_png.stem + "_frames")
    tmp.mkdir(parents=True, exist_ok=True)
    for f in tmp.glob("*.jpg"):
        f.unlink()
    vf = f"fps=1/{every},scale={thumb_w}:-2"
    run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            src,
            "-vf",
            vf,
            "-q:v",
            "4",
            str(tmp / "f%04d.jpg"),
        ]
    )
    frames = sorted(tmp.glob("f*.jpg"))
    if not frames:
        raise SystemExit("XATO: kadrlar olinmadi")
    im0 = Image.open(frames[0])
    tw, th = im0.size
    rows = math.ceil(len(frames) / cols)
    sheet = Image.new("RGB", (cols * tw, rows * (th + 22)), (12, 12, 12))
    d = ImageDraw.Draw(sheet)
    for i, fp in enumerate(frames):
        im = Image.open(fp)
        r, c = divmod(i, cols)
        sheet.paste(im, (c * tw, r * (th + 22)))
        if labels:
            d.text(
                (c * tw + 6, r * (th + 22) + th + 4),
                fmt_t(i * every),
                fill=(255, 255, 255),
            )
    sheet.save(out_png, quality=88)
    return out_png


def cmd_analyze(args) -> None:
    prj = Project(Path(args.project))
    probe = prj.state["source"]
    src = prj.source
    an_dir = prj.p("02_analysis", "x").parent
    t0 = time.time()
    log("1/6 ovoz ajratilmoqda...")
    wav16 = extract_audio(src, an_dir / "audio16.wav", 16000, 1)
    log("2/6 nutq/pauzalar (RMS 25 ms)...")
    speech = rms_speech_segments(wav16)
    log("3/6 sahna almashishlari...")
    scenes = detect_scenes(src)
    log("4/6 yuz kuzatuvi (Haar)...")
    faces_src = face_track(src, probe["duration"], probe, step=0.5)
    rf = compute_reframe(probe, faces_src)
    faces_out = [face_to_out(f, rf) for f in faces_src]
    log("5/6 kontakt-varaq (har 2 s)...")
    sheet = contact_sheet(src, an_dir / "kontakt-varaq.png", every=2.0)
    log("6/6 manba ovoz darajasi...")
    loud = measure_loudness(src)
    coverage = min(1.0, len(faces_src) / max(1, int(probe["duration"] / 0.5)))
    # diqqat oraliqlari: 2.5 s dan uzun "hech narsa bo'lmaydigan" joylar keyin plan bosqichida to'ldiriladi
    analysis = {
        "at": now(),
        "probe": probe,
        "speech": speech,
        "scene_changes": scenes,
        "faces_src": faces_src,
        "faces_out": faces_out,
        "reframe": rf,
        "face_coverage": round(coverage, 2),
        "loudness_source": loud,
        "flags": [],
    }
    if speech.get("snr_db") is not None and speech["snr_db"] < 22:
        analysis["flags"].append(
            "SHOVQIN BALAND: SNR < 22 dB — tozalash zanjiri kuchliroq qo'llanadi, natijani quloq bilan tekshiring"
        )
    if probe["hdr"] != "none":
        analysis["flags"].append(f"HDR manba ({probe['hdr']}): tone-map kerak")
    if coverage < 0.3:
        analysis["flags"].append(
            "Yuz kam topildi (<30%): yuz-yopmaslik tekshiruvi cheklangan, markazga joylash ishlatiladi"
        )
    long_pauses = [p for p in speech.get("pauses", []) if p["dur"] >= 0.5]
    analysis["long_pauses"] = long_pauses
    write_json(an_dir / "analysis.json", analysis)
    # odam o'qiydigan tahlil
    md = (
        [
            f"# Tahlil: {prj.name}",
            "",
            f"- Manba: {probe['width']}x{probe['height']} @ {probe['fps']} fps, {probe['duration']} s, {probe['size_mb']} MB, HDR={probe['hdr']}",
            f"- Nutq oraliqlari: {len(speech['segments'])} ta; pauzalar ≥0.5 s: {len(long_pauses)} ta (jami {round(sum(p['dur'] for p in long_pauses), 1)} s)",
            f"- SNR ≈ {speech.get('snr_db')} dB (nutq {speech.get('speech_db')} dB / shovqin {speech.get('noise_db')} dB)",
            f"- Sahna almashishlari: {len(scenes)} ta: {', '.join(fmt_t(t) for t in scenes[:12])}{'...' if len(scenes) > 12 else ''}",
            f"- Yuz topilgan ulush: {round(coverage * 100)}%; reframe: scale {rf['scale']}, crop x {rf['crop_x']}, y {rf['crop_y']}",
            f"- Manba ovoz: {loud}",
            "",
            "## Bayroqlar",
        ]
        + [f"- {f}" for f in analysis["flags"]]
        + ["", f"Kontakt-varaq: {sheet}"]
    )
    write_text(an_dir / "tahlil.md", "\n".join(md))
    prj.mark("analyze", seconds=round(time.time() - t0, 1), sheet=str(sheet))
    log("\n".join(md))


# ----------------------------------------------------------------------------- transcribe
def cmd_transcribe(args) -> None:
    prj = Project(Path(args.project))
    prj.need("analyze", "python sidq_montaj.py analyze PROJECT")
    wav16 = prj.p("02_analysis", "audio16.wav")
    try:
        import soundfile as sf
        from faster_whisper import WhisperModel
    except Exception as e:
        prj.mark("transcribe", done=False, error=str(e))
        raise SystemExit(
            "XATO: faster-whisper o'rnatilmagan → pip install faster-whisper soundfile numpy"
        )
    y, sr = sf.read(str(wav16), dtype="float32", always_2d=True)
    y = y.mean(axis=1).astype("float32")
    models = [args.model] + [m for m in ["medium", "small"] if m != args.model]
    model = None
    last_err = ""
    for m in models:
        try:
            log(f"Whisper model yuklanmoqda: {m} (cpu, int8)...")
            model = WhisperModel(
                m, device="cpu", compute_type="int8", local_files_only=args.offline
            )
            used = m
            break
        except Exception as e:
            last_err = str(e)[:300]
            log(f"  {m}: yuklanmadi ({last_err[:120]})")
    if model is None:
        prj.mark("transcribe", done=False, error=last_err)
        raise SystemExit(
            "XATO: Whisper modeli yuklanmadi (internet/huggingface.co kerak yoki kesh yo'q). "
            "Variant: `words-from-text PROJECT --text matn.txt` (qo'lda yozilgan matnni nutq oraliqlariga taqsimlaydi)."
        )
    prompt = (
        args.prompt
        or "SIDQ Academy, grant, universitet, stipendiya, Italiya, Turkiya, Türkiye Bursları, Koreya, Xitoy, IELTS, konsultatsiya, hujjat, viza, bakalavr, magistratura"
    )
    t0 = time.time()
    segments, info = model.transcribe(
        y,
        language=args.lang,
        word_timestamps=True,
        vad_filter=True,
        beam_size=5,
        condition_on_previous_text=False,
        initial_prompt=prompt,
    )
    words, segs = [], []
    for seg in segments:
        segs.append(
            {"s": round(seg.start, 3), "e": round(seg.end, 3), "text": seg.text.strip()}
        )
        for w in seg.words or []:
            words.append(
                {
                    "w": w.word.strip(),
                    "s": round(w.start, 3),
                    "e": round(w.end, 3),
                    "p": round(float(w.probability), 3),
                }
            )
    # Whisper ~0.4 s oldinda: RMS onsetlarga median siljish bilan moslash
    an = prj.analysis
    onsets = [s[0] for s in an.get("speech", {}).get("segments", [])]
    shift = 0.0
    if onsets and segs:
        diffs = []
        for sg in segs:
            near = min(onsets, key=lambda o: abs(o - sg["s"]))
            if abs(near - sg["s"]) < 0.6:
                diffs.append(near - sg["s"])
        if diffs:
            diffs.sort()
            shift = round(diffs[len(diffs) // 2], 3)
    if abs(shift) > 0.02:
        for w in words:
            w["s"] = round(max(0, w["s"] + shift), 3)
            w["e"] = round(max(0, w["e"] + shift), 3)
        for sg in segs:
            sg["s"] = round(max(0, sg["s"] + shift), 3)
            sg["e"] = round(max(0, sg["e"] + shift), 3)
    tdir = prj.p("03_transcript", "x").parent
    write_json(tdir / "words.json", words)
    write_json(tdir / "segments.json", segs)
    write_text(tdir / "transcript.txt", "\n".join(s["text"] for s in segs))
    doubtful = [w for w in words if w["p"] < 0.5]
    md = [
        f"# Transkript tekshiruvi ({used}, til={args.lang}, siljish={shift:+.2f} s)",
        "",
        "Whisper o'zbekchani yomon taniydi: matnni MANTIQAN tuzating, vaqtlarni saqlang. Shubhali so'zlar (p<0.5):",
        "",
    ]
    md += [f"- {fmt_t(w['s'])}  «{w['w']}»  p={w['p']}" for w in doubtful[:80]]
    md += ["", "To'liq matn:", "", *(s["text"] for s in segs)]
    write_text(tdir / "sozlar-tekshirish.md", "\n".join(md))
    prj.mark(
        "transcribe",
        model=used,
        words=len(words),
        doubtful=len(doubtful),
        shift=shift,
        seconds=round(time.time() - t0, 1),
    )
    log(
        f"So'zlar: {len(words)}, shubhali: {len(doubtful)}, siljish {shift:+.2f} s → {tdir / 'words.json'}"
    )


def cmd_words_from_text(args) -> None:
    """Whisper bo'lmasa: matn so'zlarini nutq oraliqlariga (RMS) harf soniga proporsional taqsimlash."""
    prj = Project(Path(args.project))
    prj.need("analyze", "python sidq_montaj.py analyze PROJECT")
    text = Path(args.text).read_text(encoding="utf-8-sig").strip()
    toks = [t for t in re.split(r"\s+", text) if t]
    segs = prj.analysis["speech"]["segments"]
    if not segs:
        raise SystemExit("XATO: nutq oraliqlari topilmadi")
    total_len = sum(len(t) + 1 for t in toks)
    total_t = sum(b - a for a, b in segs)
    words, i, acc = [], 0, 0.0
    # har segmentga vaqt ulushiga mos so'zlar soni
    budget = [(b - a) / total_t * total_len for a, b in segs]
    for (a, b), bud in zip(segs, budget):
        chunk = []
        used = 0.0
        while i < len(toks) and (used + len(toks[i]) + 1 <= bud or not chunk):
            chunk.append(toks[i])
            used += len(toks[i]) + 1
            i += 1
        if not chunk:
            continue
        L = sum(len(c) + 1 for c in chunk)
        t = a
        for c in chunk:
            d = (b - a) * (len(c) + 1) / L
            words.append({"w": c, "s": round(t, 3), "e": round(t + d, 3), "p": 0.4})
            t += d
    while i < len(toks):  # qolganlari oxirgi segmentga
        last = words[-1]["e"] if words else segs[-1][1]
        words.append(
            {"w": toks[i], "s": round(last, 3), "e": round(last + 0.3, 3), "p": 0.3}
        )
        i += 1
    tdir = prj.p("03_transcript", "x").parent
    write_json(tdir / "words.json", words)
    write_text(tdir / "transcript.txt", text)
    write_json(
        tdir / "segments.json",
        [
            {"s": a, "e": b, "text": " ".join(w["w"] for w in words if a <= w["s"] < b)}
            for a, b in segs
        ],
    )
    prj.mark("transcribe", model="text-align", words=len(words))
    log(
        f"{len(words)} so'z nutq oraliqlariga taqsimlandi (taxminiy, p=0.4). Subtitr vaqtlarini kadrda tekshiring."
    )


# ----------------------------------------------------------------------------- cutlist / timeline
def build_cutlist(
    speech_segs: list,
    duration: float,
    pause_max: float = 0.5,
    keep: float = 0.25,
    pre: float = 0.05,
    post: float = 0.08,
    head: bool = True,
    tail: bool = True,
) -> list[dict]:
    """Nutq oraliqlaridan saqlanadigan bo'laklar: pauza ≥ pause_max → keep ga qisqaradi; bosh/oxir kesiladi."""
    if not speech_segs:
        return [{"in": 0.0, "out": duration}]
    segs = [[max(0.0, a - pre), min(duration, b + post)] for a, b in speech_segs]
    keepers = []
    for a, b in segs:
        if keepers:
            gap = a - keepers[-1][1]
            if gap < pause_max:
                keepers[-1][1] = b  # qisqa pauza — qoladi
            else:
                keepers[-1][1] += (
                    keep / 2
                )  # uzun pauza → keep soniya qoladi (yarmi oldin, yarmi keyin)
                keepers.append([max(0.0, a - keep / 2), b])
        else:
            keepers.append([a if head else 0.0, b])
    if not tail:
        keepers[-1][1] = duration
    out, acc = [], 0.0
    for a, b in keepers:
        a, b = round(a, 3), round(b, 3)
        if b - a <= 0.04:
            continue
        out.append(
            {
                "in": a,
                "out": b,
                "edit_in": round(acc, 3),
                "edit_out": round(acc + (b - a), 3),
            }
        )
        acc += b - a
    return out


def map_time(t: float, cuts: list[dict]) -> float | None:
    """Manba vaqtini kesilgan (edit) vaqtga o'tkazadi; kesib tashlangan joy → eng yaqin chegara."""
    for c in cuts:
        if c["in"] <= t <= c["out"]:
            return round(c["edit_in"] + (t - c["in"]), 3)
    # kesilgan oraliqda: keyingi bo'lak boshi
    for c in cuts:
        if t < c["in"]:
            return c["edit_in"]
    return cuts[-1]["edit_out"] if cuts else t


def edit_duration(cuts: list[dict]) -> float:
    return cuts[-1]["edit_out"] if cuts else 0.0


def cmd_cutlist(args) -> None:
    prj = Project(Path(args.project))
    prj.need("analyze", "python sidq_montaj.py analyze PROJECT")
    an = prj.analysis
    dur = an["probe"]["duration"]
    if args.manual:
        data = read_json(Path(args.manual))
        raw = data["segments"] if isinstance(data, dict) else data
        acc, segs = 0.0, []
        for s in raw:
            a, b = float(s["in"]), float(s["out"])
            segs.append(
                {
                    "in": a,
                    "out": b,
                    "edit_in": round(acc, 3),
                    "edit_out": round(acc + b - a, 3),
                }
            )
            acc += b - a
    elif args.none:
        segs = [{"in": 0.0, "out": dur, "edit_in": 0.0, "edit_out": dur}]
    else:
        segs = build_cutlist(
            an["speech"]["segments"],
            dur,
            args.pause,
            args.keep,
            head=not args.keep_head,
            tail=not args.keep_tail,
        )
    removed = round(dur - edit_duration(segs), 2)
    write_json(
        prj.p("04_edit", "kesish-royxati.json"),
        {
            "source_duration": dur,
            "edit_duration": edit_duration(segs),
            "removed": removed,
            "segments": segs,
        },
    )
    prj.mark(
        "cutlist",
        segments=len(segs),
        removed=removed,
        edit_duration=edit_duration(segs),
    )
    log(
        f"Kesish ro'yxati: {len(segs)} bo'lak, {removed} s olib tashlandi, natija {edit_duration(segs)} s → 04_edit/kesish-royxati.json"
    )
    if edit_duration(segs) > 90:
        log(
            "DIQQAT: 90 s dan uzun. Reels uchun 45–60 s ideal; ssenariyni qisqartirishni ko'rib chiqing."
        )


# ----------------------------------------------------------------------------- music
MUSIC_BRIEF = """# Musiqa taklifi — {name} ({brand})

Bobur aka, videoni tahlil qildim. Ushbu 5 ta musiqa eng mos variantlar. Eng yaxshisini belgiladim.
Sizga yoqqan musiqalarni fayl qilib yuboring (yoki 06_MUSIC_LIBRARY ga tashlang). Kelishi bilan montajni boshlayman.

| # | Musiqa | Ijrochi | Versiya | Nima uchun mos | Qaysi sahna | Hissiyot | Trend manbasi (sana) | Reklama huquqi |
|---|--------|---------|---------|----------------|-------------|----------|----------------------|----------------|
| 1 ⭐ | | | | | Hook 0–4 s | | | |
| 2 | | | | | Payoff | | | |
| 3 | | | | | | | | |
| 4 | | | | | | | | |
| 5 | | | | | | | | |

Qoidalar: faqat litsenziyali/Instagram kutubxonasidagi yoki foydalanuvchi bergan trek. Himoyalangan musiqani ko'chirmaslik.
Musiqa kelgach: `music-set PROJECT FILE` → drop avtomatik topiladi va hook→payoff o'tishiga to'g'rilanadi.
"""


def cmd_music_brief(args) -> None:
    prj = Project(Path(args.project))
    p = prj.p("04_edit", "musiqa-taklif.md")
    if not p.exists() or args.force:
        write_text(p, MUSIC_BRIEF.format(name=prj.name, brand=prj.state["brand"]))
    prj.mark("music_wait", done=False, waiting=True)
    log(
        f"Musiqa taklifi shabloni: {p}\nHolat: MUSIQA KUTILMOQDA (asosiy montaj boshlanmaydi). Bu orada: tahlil, raqobatchi, B-roll, hook variantlari, plan."
    )


def detect_drops(music: Path) -> dict:
    """Energiya sakrashlari (onset strength) bo'yicha drop nomzodlari."""
    try:
        import librosa

        y, sr = librosa.load(str(music), sr=22050, mono=True)
        tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
        beat_times = librosa.frames_to_time(beats, sr=sr)
        rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0]
        t = librosa.frames_to_time(range(len(rms)), sr=sr, hop_length=512)
        # 2 s oyna energiya farqi
        win = int(2.0 * sr / 512)
        jumps = []
        for i in range(win, len(rms) - win):
            before = rms[i - win : i].mean() + 1e-6
            after = rms[i : i + win].mean()
            jumps.append((20 * math.log10(after / before), float(t[i])))
        jumps.sort(reverse=True)
        drops = []
        for db, tt in jumps:
            if tt < 1.0 or any(abs(tt - d) < 4.0 for d in drops):
                continue
            drops.append(round(tt, 2))
            if len(drops) >= 4:
                break
        tempo_v = float(tempo) if not hasattr(tempo, "__len__") else float(tempo[0])
        quiet_intro = 0.0
        thr = rms.max() * 0.15
        for v, tt in zip(rms, t):
            if v > thr:
                quiet_intro = round(float(tt), 2)
                break
        return {
            "tempo": round(tempo_v, 1),
            "beats": [round(float(b), 3) for b in beat_times[:400]],
            "drops": drops,
            "quiet_intro": quiet_intro,
            "duration": round(len(y) / sr, 2),
        }
    except Exception as e:
        return {"error": str(e)[:200], "drops": [], "beats": []}


def cmd_music_set(args) -> None:
    prj = Project(Path(args.project))
    src = Path(args.file).resolve()
    if not src.exists():
        raise SystemExit(f"XATO: musiqa topilmadi: {src}")
    dst = prj.p("04_edit", "music" + src.suffix.lower())
    shutil.copy2(src, dst)
    info = detect_drops(dst)
    start = args.start if args.start is not None else info.get("quiet_intro", 0.0)
    drop = (
        args.drop
        if args.drop is not None
        else (info["drops"][0] if info.get("drops") else None)
    )
    music = {
        "file": str(dst),
        "original": str(src),
        "start": start,
        "drop": drop,
        "analysis": info,
        "level_db_under_voice": MUSIC_UNDER_VOICE_DB,
        "level_db_hook": MUSIC_UNDER_VOICE_DB + 6,
        "license": args.license or "foydalanuvchi bergan (tekshiring)",
    }
    write_json(prj.p("04_edit", "music.json"), music)
    prj.mark("music_wait", done=True, waiting=False)
    prj.mark("music", file=str(dst), drop=drop, start=start)
    log(
        f"Musiqa qo'shildi: {src.name}; tempo {info.get('tempo')} BPM; drop nomzodlari {info.get('drops')}; boshlanish {start} s"
    )


# ----------------------------------------------------------------------------- captions (ASS)
def pages_from_words(
    words: list[dict], max_words: int = 3, max_chars: int = 21, gap_ms: int = 350
) -> list[dict]:
    pages, cur = [], []

    def flush():
        if cur:
            pages.append(
                {
                    "words": list(cur),
                    "s": cur[0]["s"],
                    "e": cur[-1]["e"],
                    "text": " ".join(w["w"] for w in cur),
                }
            )
            cur.clear()

    for w in words:
        if cur:
            txt = " ".join(x["w"] for x in cur) + " " + w["w"]
            if (
                len(cur) >= max_words
                or len(txt) > max_chars
                or (w["s"] - cur[-1]["e"]) * 1000 > gap_ms
                or cur[-1]["w"][-1:] in ".?!,:"
            ):
                flush()
        cur.append(w)
    flush()
    # sahifa ≥ 5 kadr (0.17 s), oxiri keyingi sahifadan oshmasin, 600 ms gacha cho'zish
    for i, p in enumerate(pages):
        nxt = pages[i + 1]["s"] if i + 1 < len(pages) else p["e"] + 0.6
        p["e"] = max(p["s"] + 0.17, min(p["e"] + 0.6, nxt - 0.01, p["e"] + 0.9))
    return pages


def auto_plan(prj: Project, presets: list[dict]) -> dict:
    """Avtomatik reja: hook, subtitrlar, kalit so'zlar, CTA, zoomlar. Claude bu faylni tahrirlaydi."""
    brand = prj.brand
    words_src = prj.words
    cuts = prj.cuts or [
        {
            "in": 0,
            "out": prj.state["source"]["duration"],
            "edit_in": 0,
            "edit_out": prj.state["source"]["duration"],
        }
    ]
    dur = edit_duration(cuts)
    # vaqtni edit timeline ga ko'chirish
    words = []
    for w in words_src:
        s, e = map_time(w["s"], cuts), map_time(w["e"], cuts)
        if s is None or e is None:
            continue
        if e <= s:
            e = s + 0.12
        words.append({**w, "s": s, "e": e})
    pages = pages_from_words(words)
    # hook: birinchi gap (≤12 so'z), birdaniga chiqadi; matnni Claude moslashtiradi
    first_sentence = []
    for w in words:
        first_sentence.append(w["w"])
        if w["w"][-1:] in ".?!" or len(first_sentence) >= 9:
            break
    hook_text = " ".join(first_sentence).strip(" .")
    # bo'limlar (FXJ SCRIPT): hook 0-3s, setup 15%, tension 30%, payoff 40%, CTA oxirgi 4 s
    sections = [
        {"id": "hook", "s": 0.0, "e": min(3.0, dur)},
        {"id": "setup", "s": min(3.0, dur), "e": dur * 0.18},
        {"id": "tension", "s": dur * 0.18, "e": dur * 0.48},
        {"id": "payoff", "s": dur * 0.48, "e": max(dur * 0.48, dur - 4.0)},
        {"id": "cta", "s": max(0.0, dur - 4.0), "e": dur},
    ]

    def section_at(t):
        for sct in sections:
            if sct["s"] <= t < sct["e"]:
                return sct["id"]
        return "payoff"

    # subtitr preset rotatsiyasi: bo'limga qarab (24 ta dizayn, kamida 20 tasi 45+ s videoda ishlatiladi)
    sub_presets = [p for p in presets if p["role"] == "subtitle"]
    key_presets = [
        p
        for p in presets
        if p["role"]
        in (
            "keyword",
            "card",
            "number",
            "label",
            "quote",
            "lowerthird",
            "checklist",
            "compare",
            "location",
            "date",
            "counter",
            "glass",
            "split",
            "underline",
            "stamp",
            "gradient",
            "pill",
            "bar",
        )
    ]
    cues = []
    # subtitrlar: har 6 sahifada preset almashadi (bitta uslub ichida)
    for i, pg in enumerate(pages):
        sp = sub_presets[(i // 4) % len(sub_presets)] if sub_presets else None
        cues.append(
            {
                "id": f"sub{i:03d}",
                "kind": "subtitle",
                "preset": sp["id"] if sp else "sub-plaque-karaoke",
                "s": round(pg["s"], 3),
                "e": round(pg["e"], 3),
                "text": pg["text"],
                "words": [
                    {"w": w["w"], "s": round(w["s"], 3), "e": round(w["e"], 3)}
                    for w in pg["words"]
                ],
                "y": None,
                "section": section_at(pg["s"]),
            }
        )
    # hook (birdaniga, ≥1.5 s, 1-kadrdan). Hook paytida subtitr chiqmaydi (bir so'z bir joyda).
    if hook_text:
        hook_end = min(4.5, dur, (words[len(first_sentence) - 1]["e"] + 0.3) if words else 3.2)
        hook_end = max(hook_end, 1.8)
        cues = [c for c in cues if not (c["kind"] == "subtitle" and c["s"] < hook_end - 0.05)]
        cues.insert(0, {"id": "hook", "kind": "hook", "preset": "hook-plaque-split", "s": 0.0, "e": round(hook_end, 3), "text": hook_text[:44], "y": brand["layout"]["hook_y"], "section": "hook"})
    # kalit so'zlar: har ~7 s da bitta nomzod (raqam → number-bebas, Bosh harfli joy/nom → pill-location, aks holda navbat) — Claude almashtiradi
    key_i = 0
    t_mark = 2.5
    while t_mark < dur - 5:
        cand = [w for w in words if t_mark <= w["s"] < t_mark + 7 and (re.search(r"\d", w["w"]) or len(w["w"]) >= 6)]
        if cand:
            w = max(cand, key=lambda x: (bool(re.search(r"\d", x["w"])), x["w"][:1].isupper(), len(x["w"])))
            clean = re.sub(r"[.,!?:;]$", "", w["w"])
            if re.search(r"\d", clean):
                pid, y, txt = "number-bebas", 560, clean
            elif clean[:1].isupper() and key_i > 0:
                pid, y, txt = "pill-location", 480, "▸ " + clean
            else:
                kp = key_presets[key_i % len(key_presets)] if key_presets else None
                pid, y, txt = (kp["id"] if kp else "key-hero-white"), 520, clean.upper()
            cues.append({"id": f"key{key_i:02d}", "kind": "keyword", "preset": pid, "s": round(w["s"], 3), "e": round(min(w["s"] + 1.8, dur), 3),
                         "text": txt, "y": y, "section": section_at(w["s"]), "note": "AVTO-TANLOV: gapdan chiqqan so'z; kerak bo'lsa almashtiring/olib tashlang"})
            for c in cues:  # shu so'z subtitrda takrorlanmasin
                if c["kind"] == "subtitle" and c["s"] <= w["s"] < c["e"] + 0.05 and c.get("words"):
                    keep = [x for x in c["words"] if not (abs(x["s"] - w["s"]) < 0.01 and x["w"] == w["w"])]
                    if keep:
                        c["words"] = keep; c["text"] = " ".join(x["w"] for x in keep)
                    else:
                        c["text"] = ""
                    break
            cues = [c for c in cues if c.get("text")]
            key_i += 1
        t_mark += 7
    # CTA: bitta aniq qator, ikonka bilan. Oxirgi gap CTA so'zlarini o'z ichiga olsa, o'sha matn; CTA oynasida subtitr chiqmaydi.
    cta_s = max(0.0, dur - 4.0)
    cta_text = brand["cta_examples"][0]
    # oxirgi GAP (oldingi gapning tugash belgisidan keyin): CTA so'zlari bo'lsa o'sha matn, boshlanishi = gap boshi
    last_sentence = []
    for w in reversed(words):
        if last_sentence and w["w"][-1:] in ".?!":
            break
        last_sentence.insert(0, w)
    if last_sentence:
        tail_text = " ".join(w["w"] for w in last_sentence)
        if re.search(r"koment|obuna|yozing|saqla|bosing|direkt|konsult|ulash", tail_text, re.I) and 3 <= len(last_sentence) <= 14 and dur - last_sentence[0]["s"] <= 7.0:
            cta_text = re.sub(r"[.!?]$", "", tail_text)
            cta_s = max(0.0, last_sentence[0]["s"] - 0.05)
    cues = [c for c in cues if not (c["kind"] == "subtitle" and c["e"] > cta_s + 0.05)]
    cues.append({"id": "cta", "kind": "cta", "preset": "cta-dynamic", "s": round(cta_s, 3), "e": round(dur, 3), "text": cta_text, "y": 1380, "section": "cta"})
    # zoomlar: 60 s ga 3–5 ta, ≥ 8 s oraliq, CTA da yo'q
    zooms = []
    if dur > 6:
        zooms.append({"t": 0.0, "type": "openOut", "amount": 1.5, "dur": 0.7})
        first_key = next((c for c in cues if c["kind"] == "keyword"), None)
        t_mid = round(dur * 0.5, 2)
        zooms.append(
            {
                "t": round(
                    min(max(2.0, first_key["s"] if first_key else 4.0), dur * 0.3), 2
                ),
                "type": "punch",
                "amount": 1.16,
                "dur": 10 / prj.state["fps_out"],
                "hold": 1.8,
            }
        )
        if dur > 25:
            zooms.append({"t": t_mid, "type": "push", "amount": 1.14, "dur": 2.2})
        pay = next(
            (c for c in cues if c["kind"] == "keyword" and c["section"] == "payoff"),
            None,
        )
        if pay and dur - pay["s"] > 6:
            zooms.append(
                {
                    "t": pay["s"],
                    "type": "punch",
                    "amount": 1.15,
                    "dur": 10 / prj.state["fps_out"],
                    "hold": 1.6,
                }
            )
        # ≥ 8 s oraliq filtri
        filtered = []
        for z in sorted(zooms, key=lambda z: z["t"]):
            if (
                not filtered
                or z["t"] - filtered[-1]["t"] >= 8.0
                or z["type"] == "openOut"
            ):
                filtered.append(z)
        zooms = filtered[:5]
    plan = {
        "version": 1,
        "brand": prj.state["brand"],
        "edit_duration": round(dur, 3),
        "sections": sections,
        "cues": cues,
        "zooms": zooms,
        "big_moment": {
            "t": round(dur * 0.48, 2),
            "note": "Payoff boshi: riser → IMPACT (bitta). Claude moslashtiradi.",
        },
        "gradients": {"top": True, "bottom": True},
        "logo": True,
        "notes": [
            "AVTO-REJA. Matnlar gapdan olingan. Claude: hook ≤12 so'z, matn mantiqan tuzatilgan, kalit so'zlar/raqamlar faqat aytilgan narsadan."
        ],
    }
    return plan


def rounded_rect_ass(x0: float, y0: float, x1: float, y1: float, r: float) -> str:
    """ASS chizma buyruqlari (\\p1) — dumaloq burchakli to'rtburchak."""
    r = max(0, min(r, (x1 - x0) / 2, (y1 - y0) / 2))
    k = 0.5523 * r

    def f(v):
        return f"{v:.1f}"

    return (
        f"m {f(x0 + r)} {f(y0)} l {f(x1 - r)} {f(y0)} b {f(x1 - r + k)} {f(y0)} {f(x1)} {f(y0 + r - k)} {f(x1)} {f(y0 + r)} "
        f"l {f(x1)} {f(y1 - r)} b {f(x1)} {f(y1 - r + k)} {f(x1 - r + k)} {f(y1)} {f(x1 - r)} {f(y1)} "
        f"l {f(x0 + r)} {f(y1)} b {f(x0 + r - k)} {f(y1)} {f(x0)} {f(y1 - r + k)} {f(x0)} {f(y1 - r)} "
        f"l {f(x0)} {f(y0 + r)} b {f(x0)} {f(y0 + r - k)} {f(x0 + r - k)} {f(y0)} {f(x0 + r)} {f(y0)}"
    )


def text_width_est(
    text: str, size: int, font: str = "", weight: int = 700, tracking: int = 0
) -> float:
    """Taxminiy matn kengligi (px): o'rtacha harf eni ≈ 0.56 em (bold 0.6; Bebas/Oswald/Anton tor ≈ 0.42)."""
    narrow = any(k in font.lower() for k in ("bebas", "oswald", "anton"))
    em = 0.42 if narrow else (0.60 if weight >= 700 else 0.55)
    return len(text) * size * em + max(0, len(text) - 1) * tracking / 10.0


def resolve_color(val: str, palette: dict) -> str:
    if val.startswith("#"):
        return val
    return palette.get(val, "#FFFFFF")


class AssBuilder:
    def __init__(self, brand: dict, fps: int):
        self.brand = brand
        self.pal = brand["palette"]
        self.fps = fps
        self.styles = {}
        self.events = []
        self.overlays = []

    def style(self, preset: dict) -> str:
        name = f"S_{preset['id']}"
        if name in self.styles:
            return name
        font = preset.get("font", "Poppins")
        fill = resolve_color(preset.get("fill", "#FFFFFF"), self.pal)
        sec = resolve_color(
            preset.get("secondary", preset.get("fill", "#FFFFFF")), self.pal
        )
        oc = resolve_color(preset.get("outline_color", "#000000"), self.pal)
        bold = -1 if preset.get("weight", 700) >= 600 else 0
        italic = -1 if preset.get("italic") else 0
        outline = preset.get("outline", 0)
        shadow = preset.get("shadow", 0)
        back = hex_to_ass(oc, 1 - preset.get("shadow_alpha", 0.5))
        spacing = preset.get("tracking", 0) / 10.0
        # Style: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
        self.styles[name] = (
            f"Style: {name},{font},{preset.get('size', 60)},{hex_to_ass(fill)},{hex_to_ass(sec)},{hex_to_ass(oc)},{back},"
            f"{bold},{italic},0,0,100,{preset.get('scale_y', 100)},{spacing:.1f},0,1,{outline},{shadow},5,0,0,0,1"
        )
        return name

    def box_event(
        self,
        s: float,
        e: float,
        x0: float,
        y0: float,
        x1: float,
        y1: float,
        color: str,
        alpha: float,
        radius: float,
        anim_in: str,
        layer: int = 0,
        border: str | None = None,
        blur: float = 0,
    ):
        draw = rounded_rect_ass(x0, y0, x1, y1, radius)
        blur_tag = ("\\blur" + str(blur)) if blur else ""
        tags = f"\\an7\\pos(0,0)\\1c{hex_to_ass(color)}\\1a&H{int(alpha * 255):02X}&\\bord0\\shad0{blur_tag}{anim_in}"
        self.events.append((layer, s, e, "S_box", f"{{{tags}\\p1}}{draw}{{\\p0}}"))
        if border:
            tagsb = f"\\an7\\pos(0,0)\\1c{hex_to_ass(border)}\\1a&HFF&\\3c{hex_to_ass(border)}\\3a&H60&\\bord2\\shad0{anim_in}"
            self.events.append((layer, s, e, "S_box", f"{{{tagsb}\\p1}}{draw}{{\\p0}}"))

    def ensure_box_style(self):
        if "S_box" not in self.styles:
            self.styles["S_box"] = (
                "Style: S_box,Arial,20,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1"
            )

    def add_text(self, cue: dict, preset: dict, cx: float, cy: float, text: str, words: list[dict] | None = None, layer: int = 2, lines: int = 1):
        st = self.style(preset)
        s, e = cue["s"], cue["e"]
        size = preset.get("size", 60)
        anim = preset.get("anim", "pop")
        dur_in = int(preset.get("in_ms", 240))
        fade_out = int(preset.get("out_ms", 160))
        tags = f"\\an5\\pos({cx:.0f},{cy:.0f})\\fad({min(dur_in, 120)},{fade_out})"
        body = text
        if preset.get("uppercase"):
            body = body.upper()
        if anim == "pop":
            tags += f"\\fscx84\\fscy84\\t(0,{dur_in // 2},\\fscx106\\fscy106)\\t({dur_in // 2},{dur_in},\\fscx100\\fscy100)"
        elif anim == "fadeup":
            tags = f"\\an5\\move({cx:.0f},{cy + 34:.0f},{cx:.0f},{cy:.0f},0,{dur_in})\\fad({dur_in},{fade_out})\\blur8\\t(0,{dur_in},\\blur0)"
        elif anim == "scale":
            tags += f"\\fscx60\\fscy60\\t(0,{dur_in},\\fscx100\\fscy100)"
        elif anim == "stamp":
            tags += f"\\fscx135\\fscy135\\t(0,{min(dur_in, 140)},\\fscx100\\fscy100)"
        elif anim == "slide-left":
            tags = f"\\an5\\move({cx - 90:.0f},{cy:.0f},{cx:.0f},{cy:.0f},0,{dur_in})\\fad({dur_in},{fade_out})"
        elif anim == "slide-right":
            tags = f"\\an5\\move({cx + 90:.0f},{cy:.0f},{cx:.0f},{cy:.0f},0,{dur_in})\\fad({dur_in},{fade_out})"
        elif anim == "blur-in":
            tags += f"\\blur14\\t(0,{dur_in},\\blur0)"
        elif anim == "drift":
            tags = f"\\an5\\move({cx:.0f},{cy + 6:.0f},{cx:.0f},{cy - 6:.0f},0,{int((e - s) * 1000)})\\fad({dur_in},{fade_out})"
        elif anim == "karaoke" and words:
            # \k: SecondaryColour (kelayotgan so'z) -> PrimaryColour (aytilgan)
            parts = []
            for w in words:
                lead = max(0, int(round((w["s"] - s) * 100)))
                parts.append(
                    (
                        lead,
                        int(round(max(0.05, w["e"] - w["s"]) * 100)),
                        w["w"].upper() if preset.get("uppercase") else w["w"],
                    )
                )
            txt = ""
            prev_end = 0
            for lead, d, w in parts:
                gap = lead - prev_end
                if gap > 0:
                    txt += f"{{\\k{gap}}}"
                txt += f"{{\\k{d}}}{w} "
                prev_end = lead + d
            body = txt.strip()
            tags += f"\\fscx92\\fscy92\\t(0,{min(dur_in, 120)},\\fscx100\\fscy100)"
        elif anim == "typewriter":
            # harfma-harf: har harf alohida event (klaviatura tiki shu jadvaldan)
            step = min(0.07, max(0.02, (e - s) * 0.5 / max(1, len(body))))
            for i in range(1, len(body) + 1):
                ts = s + (i - 1) * step
                te = s + i * step if i < len(body) else e
                self.events.append(
                    (
                        layer,
                        ts,
                        te,
                        st,
                        f"{{\\an5\\pos({cx:.0f},{cy:.0f})\\q2}}{body[:i]}",
                    )
                )
            self.overlays.append(self._ov(cue, preset, cx, cy, body, size, lines))
            return
        elif anim == "underline":
            tags += ""
            # pastki chiziq: alohida box, klip bilan ochiladi
            wdt = text_width_est(
                body,
                size,
                preset.get("font", ""),
                preset.get("weight", 700),
                preset.get("tracking", 0),
            )
            y_u = cy + size * 0.62
            col = resolve_color(preset.get("accent", "red"), self.pal)
            self.ensure_box_style()
            self.events.append(
                (
                    layer - 1,
                    s,
                    e,
                    "S_box",
                    f"{{\\an7\\pos(0,0)\\1c{hex_to_ass(col)}\\bord0\\shad0\\clip({cx - wdt / 2:.0f},{y_u - 10:.0f},{cx - wdt / 2:.0f},{y_u + 10:.0f})\\t(80,{dur_in + 200},\\clip({cx - wdt / 2:.0f},{y_u - 10:.0f},{cx + wdt / 2:.0f},{y_u + 10:.0f}))\\p1}}{rounded_rect_ass(cx - wdt / 2, y_u, cx + wdt / 2, y_u + 8, 4)}{{\\p0}}",
                )
            )
        self.events.append((layer, s, e, st, f"{{{tags}\\q2}}{body}"))
        self.overlays.append(self._ov(cue, preset, cx, cy, text, size, lines))

    def _ov(self, cue, preset, cx, cy, text, size, lines=1):
        text = max(text.split("\\N"), key=len) if "\\N" in text else text
        wdt = min(
            W - 2 * 60,
            text_width_est(
                text,
                size,
                preset.get("font", ""),
                preset.get("weight", 700),
                preset.get("tracking", 0),
            )
            + 2 * preset.get("pad_x", 0),
        )
        hgt = size * 1.25 * lines + 2 * preset.get("pad_y", 0)
        return {
            "id": cue["id"],
            "kind": cue["kind"],
            "preset": preset["id"],
            "t0": cue["s"],
            "t1": cue["e"],
            "box": [
                int(cx - wdt / 2),
                int(cy - hgt / 2),
                int(cx + wdt / 2),
                int(cy + hgt / 2),
            ],
        }

    def render(self, title: str) -> str:
        head = [
            "[Script Info]",
            f"Title: {title}",
            "ScriptType: v4.00+",
            f"PlayResX: {W}",
            f"PlayResY: {H}",
            "WrapStyle: 2",
            "ScaledBorderAndShadow: yes",
            "YCbCr Matrix: TV.709",
            "",
            "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        ]
        head += list(self.styles.values())
        head += [
            "",
            "[Events]",
            "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        ]
        lines = []
        for layer, s, e, st, txt in sorted(self.events, key=lambda x: (x[1], x[0])):
            lines.append(
                f"Dialogue: {layer},{ass_time(s)},{ass_time(e)},{st},,0,0,0,,{txt}"
            )
        return "\n".join(head + lines) + "\n"


def place_cue(cue: dict, preset: dict, brand: dict, faces_edit: list[dict], default_y: float) -> tuple[float, float, float, str]:
    """Markaz (cx, cy), shrift koeffitsienti va rejim: safe zona ichida, bosh qutisiga tegmaydi.
    Shrift min_size dan pastga tushmaydi. Rejim: "ok" — bosh qutisi (soch/peshona +45%) ham bo'sh;
    "hair" — yaqin plan, faqat yuzning o'zi (+24 px) bo'sh qoldirildi; "overlap" — joy yo'q, yuz bilan eng kam kesishadigan joy."""
    lay = brand["layout"]
    base_size = preset.get("size", 60)
    kind = cue["kind"]
    k_min = min(1.0, min_size_for(preset, kind) / max(1, base_size))
    ks = [k for k in (1.0, 0.9, 0.8, 0.7, 0.6) if k + 1e-9 >= k_min] or [1.0]
    want_y = cue.get("y") or preset.get("y") or default_y
    near = [f for f in faces_edit if cue["s"] - 0.3 <= f["t"] <= cue["e"] + 0.3]
    soft = union_boxes([head_box(f) for f in near])
    hard = union_boxes([face_rect(f) for f in near])

    def geometry(k: float, y: float):
        size = base_size * k
        hgt = (size * 1.3 + 2 * preset.get("pad_y", 0) * k) * preset.get("place_height_mult", 1.0)
        wdt = min(lay["text_max_width"], text_width_est(cue["text"], size, preset.get("font", ""), preset.get("weight", 700), preset.get("tracking", 0))) + 2 * preset.get("pad_x", 0) * k
        cx = (lay["safe"]["x0"] + lay["safe"]["x1"]) / 2
        if preset.get("align") == "left":
            cx = lay["safe"]["x0"] + 20 + wdt / 2
        y = max(lay["safe"]["y0"] + hgt / 2, min(lay["safe"]["y1"] - hgt / 2, y))
        return cx, y, wdt, hgt

    def hits(hb, cx, y, wdt, hgt):
        return not (cx + wdt / 2 < hb[0] or cx - wdt / 2 > hb[2] or y + hgt / 2 < hb[1] or y - hgt / 2 > hb[3])

    def overlap_area(hb, cx, y, wdt, hgt):
        ix = max(0.0, min(cx + wdt / 2, hb[2]) - max(cx - wdt / 2, hb[0]))
        iy = max(0.0, min(y + hgt / 2, hb[3]) - max(y - hgt / 2, hb[1]))
        return ix * iy

    def candidates(hb, k):
        cands = [want_y]
        _, _, _, h0 = geometry(k, want_y)
        below = hb[3] + 40 + h0 / 2
        above = hb[1] - 40 - h0 / 2
        cands += [below, above] if kind in ("subtitle", "cta") else [above, below]
        if kind in ("subtitle", "cta"):
            cands = [min(c, lay["subtitle_max_y"] - h0 / 2) for c in cands]
        return cands

    if soft is None:
        cx, cy, _, _ = geometry(1.0, want_y)
        return cx, cy, 1.0, "ok"
    for mode, hb in (("ok", soft), ("hair", hard)):
        for k in ks:
            for y in candidates(hb, k):
                cx, cy, wdt, hgt = geometry(k, y)
                if not hits(hb, cx, cy, wdt, hgt):
                    return cx, cy, k, mode
    k = ks[-1]
    best = None
    for y in candidates(hard, k):
        cx, cy, wdt, hgt = geometry(k, y)
        a = overlap_area(hard, cx, cy, wdt, hgt)
        if best is None or a < best[0]:
            best = (a, cx, cy)
    return best[1], best[2], k, "overlap"


def normalize_uz(text: str) -> str:
    """O'zbek apostrofi: o'/g' va qo'shtirnoq → ’ (U+2019); hamma shriftda bor, bitta turda."""
    return text.replace("ʻ", "’").replace("ʼ", "’").replace("‘", "’").replace("`", "’").replace("'", "’")


def wrap_balanced(text: str) -> tuple[str, str]:
    """Ikki qatorga eng tekis bo'lish (so'z chegarasida)."""
    toks = text.split()
    best, best_d = (text, ""), 10**9
    for i in range(1, len(toks)):
        a, b = " ".join(toks[:i]), " ".join(toks[i:])
        d = abs(len(a) - len(b))
        if d < best_d:
            best, best_d = (a, b), d
    return best


def fit_text(text: str, preset: dict, maxw: float, kind: str) -> tuple[str, int, int, float]:
    """Matnni kenglikka sig'dirish. Shrift min_size dan pastga tushmaydi (standart: izoh ≥44, CTA ≥48, hook ≥56 px);
    sig'masa 2 qatorga bo'linadi. Ikki qavatli plakat (split_plaque) uchun eng uzun qavat kengligi hisoblanadi."""
    size = int(preset.get("size", 60))
    font, weight, tracking = preset.get("font", ""), preset.get("weight", 700), preset.get("tracking", 0)
    min_size = min_size_for(preset, kind)

    def w(t: str, sz: int) -> float:
        return text_width_est(t, sz, font, weight, tracking)

    if preset.get("split_plaque") and " " in text:
        a, b = wrap_balanced(text)
        longest = max(a, b, key=lambda x: w(x, size))
        wdt = w(longest, size)
        if wdt > maxw:
            size = max(min_size, int(size * maxw / wdt))
            wdt = w(longest, size)
        return text, size, 1, min(maxw, wdt)
    wdt = w(text, size)
    if wdt <= maxw:
        return text, size, 1, wdt
    new_size = int(size * maxw / wdt)
    if new_size >= min_size or kind == "subtitle" or " " not in text:
        size = max(min_size, new_size)
        return text, size, 1, min(maxw, w(text, size))
    a, b = wrap_balanced(text)
    longest = max(a, b, key=lambda x: w(x, size))
    wdt = w(longest, size)
    if wdt > maxw:
        size = max(min_size, int(size * maxw / wdt))
        wdt = min(maxw, w(longest, size))
    return a + "\\N" + b, size, 2, wdt


def rect_hit(a, b) -> bool:
    return not (a[2] < b[0] or a[0] > b[2] or a[3] < b[1] or a[1] > b[3])


def head_union(faces_edit: list[dict], s: float, e: float):
    boxes = [head_box(f) for f in faces_edit if s - 0.3 <= f["t"] <= e + 0.3]
    if not boxes:
        return None
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def avoid_overlays(cue: dict, cx: float, cy: float, w: float, h: float, overlays: list[dict], hb, lay: dict) -> float:
    """Bir vaqtda ko'rinadigan boshqa elementlar bilan to'qnashmaslik: cy ni yuqoriga/pastga suradi."""
    others = [o for o in overlays if not (o["t1"] <= cue["s"] + 0.1 or o["t0"] >= cue["e"] - 0.1)]  # 0.1 s gacha vaqt kesishuvi hisobga olinmaydi
    def box(y):
        return [cx - w / 2, y - h / 2, cx + w / 2, y + h / 2]
    def ok(y):
        bx = box(y)
        if bx[1] < lay["safe"]["y0"] or bx[3] > lay["safe"]["y1"]:
            return False
        if hb and rect_hit(bx, hb):
            return False
        return not any(rect_hit(bx, o["box"]) for o in others)
    if ok(cy):
        return cy
    cands = []
    for o in others:
        if rect_hit(box(cy), o["box"]):
            cands += [o["box"][3] + 24 + h / 2, o["box"][1] - 24 - h / 2]
    cands = sorted(set(round(c) for c in cands), key=lambda y: abs(y - cy))
    for y in cands:
        if ok(y):
            return y
    return cy


def cmd_captions(args) -> None:
    prj = Project(Path(args.project))
    prj.need("transcribe", "transcribe yoki words-from-text")
    if not prj.is_done("cutlist"):
        log("Kesish ro'yxati yo'q → kesishsiz (--none) davom etiladi")
        an = prj.analysis
        d = an["probe"]["duration"]
        write_json(prj.p("04_edit", "kesish-royxati.json"), {"source_duration": d, "edit_duration": d, "removed": 0, "segments": [{"in": 0.0, "out": d, "edit_in": 0.0, "edit_out": d}]})
        prj.mark("cutlist", segments=1, removed=0, edit_duration=d)
    presets = load_presets()
    pmap = {p["id"]: p for p in presets}
    plan_path = prj.p("04_captions", "plan.json")
    if args.plan:
        plan = read_json(Path(args.plan))
    elif plan_path.exists() and not args.auto:
        plan = read_json(plan_path)
        log("Mavjud plan.json ishlatilmoqda (qayta avto-reja uchun --auto)")
    else:
        plan = auto_plan(prj, presets)
    write_json(plan_path, plan)
    brand = prj.brand
    cuts = prj.cuts
    an = prj.analysis
    faces_edit = []
    for f in an.get("faces_out", []):
        te = map_time(f["t"], cuts)
        if te is not None:
            faces_edit.append({**f, "t": te})
    fps = prj.state["fps_out"]
    b = AssBuilder(brand, fps)
    b.ensure_box_style()
    used_presets = set()
    lay = brand["layout"]
    order = {"hook": 0, "cta": 1, "subtitle": 2, "keyword": 3, "card": 3, "label": 3}  # majburiy elementlar avval, ixtiyoriylar joy bo'lsa
    cues_sorted = sorted(plan["cues"], key=lambda c: (order.get(c["kind"], 2), c["s"]))
    collisions = 0
    close_up = 0
    dropped = []
    for cue in cues_sorted:
        preset = pmap.get(cue.get("preset")) or pmap.get("sub-plaque-karaoke") or presets[0]
        used_presets.add(preset["id"])
        kind = cue["kind"]
        cue_text = normalize_uz(cue["text"])
        default_y = lay["subtitle_y"] if kind == "subtitle" else (lay["hook_y"] if kind == "hook" else 1380 if kind == "cta" else 520)
        pad_x, pad_y = preset.get("pad_x", 0), preset.get("pad_y", 0)
        maxw = lay["text_max_width"] - 2 * pad_x
        text, size, lines, wdt = fit_text(cue_text, preset, maxw, kind)
        # minimal shrift matnni maxw dan kengroq qilsa, plakat chetlari (pad_x) qisqaradi — safe zonadan chiqmaydi
        real_w = max(text_width_est(part, size, preset.get("font", ""), preset.get("weight", 700), preset.get("tracking", 0)) for part in text.split("\\N"))
        if real_w + 2 * pad_x > lay["text_max_width"]:
            pad_x = max(12, int((lay["text_max_width"] - real_w) / 2))
            wdt = min(real_w, lay["text_max_width"] - 2 * pad_x)
        preset = {**preset, "size": size, "pad_x": pad_x}
        split = bool(preset.get("split_plaque") and " " in cue_text)
        place_preset = {**preset, "place_height_mult": 2.1 if split else lines}
        cx, cy, kshr, pmode = place_cue({**cue, "text": cue_text}, place_preset, brand, faces_edit, default_y)
        if pmode != "ok":
            close_up += 1
            log(f"  yaqin plan: {cue['id']} ({preset['id']}) — bosh qutisi safe zonani egallagan, soch/peshona chegarasi ishlatildi (yuzning o'zi {'yopilmaydi' if pmode == 'hair' else 'qisman yopiladi!'})")
        if kshr < 1.0:
            size = int(size * kshr); pad_x = int(pad_x * kshr); pad_y = int(pad_y * kshr)
            preset = {**preset, "size": size, "pad_x": pad_x, "pad_y": pad_y}
            wdt = wdt * kshr
        h_total = (size * 1.2 + 2 * pad_y) * 2 if split else size * 1.25 * lines + 2 * pad_y
        w_total = min(lay["text_max_width"], wdt + 2 * pad_x)
        near_faces = [f for f in faces_edit if cue["s"] - 0.3 <= f["t"] <= cue["e"] + 0.3]
        hb = head_union(faces_edit, cue["s"], cue["e"]) if pmode == "ok" else union_boxes([face_rect(f) for f in near_faces])
        cy2 = avoid_overlays(cue, cx, cy, w_total, h_total, b.overlays, hb, lay)
        if cy2 != cy:
            cy = cy2
        still_hits = any(not (o["t1"] <= cue["s"] + 0.1 or o["t0"] >= cue["e"] - 0.1) and rect_hit([cx - w_total / 2, cy - h_total / 2, cx + w_total / 2, cy + h_total / 2], o["box"]) for o in b.overlays)
        if still_hits and kind in ("keyword", "label", "card"):
            # ixtiyoriy element: joy yo'q bo'lsa qo'yilmaydi (yopish variant emas)
            dropped.append(cue["id"])
            log(f"  olib tashlandi (joy yo'q): {cue['id']} ({preset['id']}) t={cue['s']}-{cue['e']}")
            continue
        if still_hits:
            collisions += 1
            log(f"  to'qnashuv qoldi: {cue['id']} ({preset['id']}) t={cue['s']}-{cue['e']}")
        anim_in = f"\\fad({min(int(preset.get('in_ms', 240)), 140)},{int(preset.get('out_ms', 160))})"
        box = preset.get("box", "none")
        if split:
            top, bottom = wrap_balanced(cue_text)
            if preset.get("uppercase"):
                top, bottom = top.upper(), bottom.upper()
            s1 = {**preset, "fill": preset.get("fill", "white"), "box": "none"}
            s2 = {**preset, "id": preset["id"] + "-b", "fill": preset.get("fill2", "red"), "box": "none"}
            bw = min(lay["text_max_width"], max(text_width_est(top, size, preset.get("font", "")), text_width_est(bottom, size, preset.get("font", ""))) + 2 * pad_x)
            bh = size * 1.2 + 2 * pad_y
            b.box_event(cue["s"], cue["e"], cx - bw / 2, cy - bh, cx + bw / 2, cy, resolve_color(preset.get("box_color", "red"), brand["palette"]), 0.0, 18, anim_in, layer=1)
            b.box_event(cue["s"], cue["e"], cx - bw / 2, cy, cx + bw / 2, cy + bh, resolve_color(preset.get("box_color2", "white"), brand["palette"]), 0.0, 18, anim_in, layer=1)
            b.add_text({**cue, "id": cue["id"] + "-top"}, s1, cx, cy - bh / 2, top)
            b.add_text({**cue, "id": cue["id"] + "-bot"}, s2, cx, cy + bh / 2, bottom)
            continue
        if box in ("plaque", "glass", "pill", "bar", "lowerthird"):
            bw = wdt + 2 * pad_x
            bh = size * 1.22 * lines + 2 * pad_y
            x0, x1 = cx - bw / 2, cx + bw / 2
            if box == "bar":
                x0, x1 = 0, W
            if box == "lowerthird":
                x0, x1 = lay["safe"]["x0"] - 20, cx + bw / 2
            y0, y1 = cy - bh / 2, cy + bh / 2
            col = resolve_color(preset.get("box_color", "plaque"), brand["palette"])
            alpha = preset.get("box_alpha", 0.03)
            radius = bh / 2 if box == "pill" else (0 if box == "bar" else preset.get("radius", 18))
            b.box_event(cue["s"], cue["e"], x0, y0, x1, y1, col, alpha, radius, anim_in, layer=1,
                        border=resolve_color(preset["border_color"], brand["palette"]) if preset.get("border_color") else None, blur=preset.get("box_blur", 0))
            if box == "lowerthird":
                acc = resolve_color(preset.get("accent", "red"), brand["palette"])
                b.box_event(cue["s"], cue["e"], x0, y0, x0 + 8, y1, acc, 0.0, 0, anim_in, layer=1)
        words = cue.get("words")
        if words:
            words = [{**w, "w": normalize_uz(w["w"])} for w in words]
        b.add_text({**cue, "text": cue_text}, preset, cx, cy, text, words=words, lines=lines)
    ass_text = b.render(prj.name)
    write_text(prj.p("04_captions", "captions.ass"), ass_text)
    write_json(prj.p("04_captions", "overlays.json"), b.overlays)
    srt, n = [], 1
    for cue in plan["cues"]:
        if cue["kind"] != "subtitle":
            continue
        srt.append(f"{n}\n{srt_time(cue['s'])} --> {srt_time(cue['e'])}\n{normalize_uz(cue['text'])}\n")
        n += 1
    write_text(prj.p("04_captions", f"{prj.name}.srt"), "\n".join(srt))
    inter = 0  # yuzning o'zi (+24 px) — 0 bo'lishi SHART
    inter_head = 0  # bosh qutisi (soch/peshona +45%) — yaqin planda ruxsat etiladi
    for ov in b.overlays:
        hit_face = hit_head = False
        for f in faces_edit:
            if ov["t0"] - 0.2 <= f["t"] <= ov["t1"] + 0.2:
                hit_face = hit_face or rect_hit(ov["box"], face_rect(f))
                hit_head = hit_head or rect_hit(ov["box"], head_box(f))
                if hit_face and hit_head:
                    break
        if hit_face:
            inter += 1
            log(f"  YUZ kesishuvi: {ov['id']} ({ov['preset']}) t={ov['t0']}-{ov['t1']} box={ov['box']}")
        elif hit_head:
            inter_head += 1
    prj.mark("captions", cues=len(plan["cues"]), presets_used=len(used_presets), face_intersections=inter, head_margin_intersections=inter_head, close_up_cues=close_up, collisions=collisions, dropped=dropped)
    log(f"captions.ass: {len(b.events)} event, {len(plan['cues'])} cue, {len(used_presets)} ta dizayn, yuz kesishuvi: {inter}, element to'qnashuvi: {collisions} (ikkalasi 0 bo'lishi kerak); bosh chegarasi (soch) kesishuvi: {inter_head}, yaqin plan: {close_up}")
    if inter or collisions:
        log("DIQQAT: plan.json da y/vaqtni o'zgartiring yoki elementni kichraytiring/olib tashlang.")


# ----------------------------------------------------------------------------- sfx
def sfx_roles_available() -> dict:
    """Rol → fayl. assets/sfx va (bo'lsa) kutubxona 07_SOUND_EFFECTS. Nomi rolni bildiradi."""
    roles = {}
    cands = {
        "tick": ["tick", "ticks", "keyboard", "klav"],
        "pop": ["pop"],
        "click": ["click", "ui-click"],
        "check": ["check", "ping2", "ping"],
        "chime": ["chime"],
        "cut-swoosh": ["cut-swoosh", "swoosh-bass", "bass-swoosh", "cut"],
        "whoosh": ["whoosh"],
        "impact": ["impact", "hit", "boom"],
        "riser": ["riser", "rise"],
    }
    dirs = [SFX_DIR]
    extra = os.environ.get("SIDQ_SFX_DIR")
    if extra:
        dirs.append(Path(extra))
    for d in dirs:
        if not d.exists():
            continue
        rj = d / "roles.json"
        if rj.exists():
            for role, fname in (read_json(rj) or {}).items():
                if role.startswith("_") or not fname:
                    continue
                fp = d / fname
                if fp.exists():
                    roles[role] = fp
        for f in sorted(d.rglob("*")):
            if f.suffix.lower() not in (
                ".wav",
                ".mp3",
                ".aac",
                ".m4a",
                ".flac",
                ".ogg",
            ):
                continue
            nm = f.stem.lower()
            for role, keys in cands.items():
                if role not in roles and any(nm == k or nm.startswith(k) for k in keys):
                    roles[role] = f
    return roles


def load_audio_48k(path: Path):
    import numpy as np
    import soundfile as sf

    tmp = path.with_suffix(".48k.tmp.wav") if path.suffix.lower() != ".wav" else None
    src = path
    if tmp:
        run(
            ["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "2", "-ar", "48000", tmp]
        )
        src = tmp
    y, sr = sf.read(str(src), dtype="float32", always_2d=True)
    if sr != 48000:
        run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-i",
                src,
                "-ac",
                "2",
                "-ar",
                "48000",
                path.with_suffix(".48k.tmp2.wav"),
            ]
        )
        y, sr = sf.read(
            str(path.with_suffix(".48k.tmp2.wav")), dtype="float32", always_2d=True
        )
    if y.shape[1] == 1:
        y = np.repeat(y, 2, axis=1)
    return y


def cmd_sfx(args) -> None:
    import numpy as np
    import soundfile as sf

    prj = Project(Path(args.project))
    prj.need("captions", "captions")
    plan = read_json(prj.p("04_captions", "plan.json"))
    cuts = prj.cuts
    an = prj.analysis
    roles = sfx_roles_available()
    if os.environ.get("SIDQ_SFX_DIR") is None and prj.state.get("library"):
        lib_sfx = Path(prj.state["library"]) / "07_SOUND_EFFECTS"
        if lib_sfx.exists():
            os.environ["SIDQ_SFX_DIR"] = str(lib_sfx)
            roles = sfx_roles_available()
    dur = plan["edit_duration"]
    sr = 48000
    track = np.zeros((int((dur + 1.0) * sr), 2), dtype="float32")
    cache = {}
    events, skipped = [], []

    def put(t, role, gain_db, label, anchor="start", max_dur=None, fade_in=0.0):
        if t < 0 or t > dur:
            return
        f = roles.get(role)
        if not f:
            skipped.append(
                {
                    "t": round(t, 3),
                    "role": role,
                    "label": label,
                    "reason": "kutubxonada yo'q → jim",
                }
            )
            return
        if f not in cache:
            y = load_audio_48k(f)
            cache[f] = y
        y = cache[f].copy()
        if max_dur:
            y = y[: int(max_dur * sr)]
        if fade_in > 0:
            n = min(len(y), int(fade_in * sr))
            y[:n] *= np.linspace(0, 1, n)[:, None]
        # oxiri 0.12 s fade (faqat birinchi to'lqin)
        n = min(len(y), int(0.12 * sr))
        y[-n:] *= np.linspace(1, 0, n)[:, None]
        g = 10 ** (gain_db / 20)
        if anchor == "peak":
            pk = int(np.argmax(np.abs(y).max(axis=1)))
            start = int(t * sr) - pk
        elif anchor == "end":
            start = int(t * sr) - len(y)
        else:
            start = int(t * sr)
        if start < 0:
            y = y[-start:]
            start = 0
        end = min(len(track), start + len(y))
        if end <= start:
            return
        track[start:end] += y[: end - start] * g
        events.append(
            {
                "t": round(t, 3),
                "role": role,
                "file": f.name,
                "gain_db": gain_db,
                "label": label,
                "anchor": anchor,
            }
        )

    # 1) kesim swoosh: sahna almashishlarida (edit vaqt), oraliq ≥ 1.5 s, IMPACT yonida emas
    big_t = plan.get("big_moment", {}).get("t")
    cut_times = []
    for c in cuts[1:]:
        cut_times.append(c["edit_in"])
    for sc in an.get("scene_changes", []):
        te = map_time(sc, cuts)
        if te is not None:
            cut_times.append(te)
    cut_times = sorted(set(round(t, 2) for t in cut_times))
    last = -10
    for t in cut_times:
        if t - last < 1.5 or t < 0.3 or (big_t and abs(t - big_t) < 0.5):
            continue
        put(t, "cut-swoosh", -8, "kesim", anchor="peak")
        last = t
    # 2) yozuv chiqishi: klaviatura tiklari (har so'zga ceil(harf/2) ≤4 tik, 0.06 s)
    tick_n = 0
    for cue in plan["cues"]:
        if cue["kind"] in ("hook", "keyword", "cta"):
            toks = cue["text"].split()
            t = cue["s"] - 0.02
            for w in toks:
                n = min(4, math.ceil(len(w) / 2))
                for k in range(n):
                    put(
                        t + 0.06 * k,
                        "tick",
                        -18 + (0.0 if tick_n % 2 == 0 else -1.0),
                        f"tik {w}",
                    )
                    tick_n += 1
                t += 0.06 * n + 0.08
        elif cue["kind"] == "card":
            put(cue["s"], "pop", -16, "chip/karta")
        elif cue["kind"] == "check":
            put(cue["s"], "click", -16, "belgi")
    # 3) zoom punch → qisqa whoosh (kesimga 0.15 s dan yaqin bo'lsa tashlanadi)
    for z in plan.get("zooms", []):
        if z["type"] == "punch" and not any(abs(z["t"] - c) < 0.15 for c in cut_times):
            put(z["t"], "whoosh", -14, "zoom punch", max_dur=0.5)
    # 4) bitta katta moment: riser (oxiri momentga) → IMPACT (cho'qqi momentga)
    if big_t and big_t > 2:
        put(big_t, "riser", -11, "riser", anchor="end", max_dur=1.3, fade_in=0.5)
        put(big_t, "impact", -3, "IMPACT", anchor="peak")
    # 5) CTA chime
    cta = next((c for c in plan["cues"] if c["kind"] == "cta"), None)
    if cta:
        put(cta["s"], "chime", -16, "CTA")
    # darajani ≈ -30 LUFS ga keltirish (faqat eventlar bo'lsa)
    out = prj.p("04_edit", "sfx.wav")
    if events:
        try:
            import pyloudnorm as pyln

            meter = pyln.Meter(sr)
            l = meter.integrated_loudness(track)
            if math.isfinite(l):
                track *= 10 ** ((SFX_TRACK_LUFS - l) / 20)
        except Exception:
            pass
        pk = float(np.abs(track).max())
        if pk > 0.89:
            track *= 0.89 / pk
    sf.write(str(out), track, sr, subtype="PCM_16")
    write_json(
        prj.p("04_edit", "sfx-events.json"),
        {
            "events": events,
            "skipped": skipped,
            "roles": {k: str(v) for k, v in roles.items()},
        },
    )
    prj.mark("sfx", events=len(events), skipped=len(skipped))
    log(
        f"SFX trek: {len(events)} ta hodisa, {len(skipped)} ta tovushsiz (kutubxonada yo'q) → {out}"
    )
    if skipped:
        miss = sorted(set(s["role"] for s in skipped))
        log(
            "Yetishmaydigan rollar (07_SOUND_EFFECTS ga haqiqiy yozuv qo'ying): "
            + ", ".join(miss)
        )


# ----------------------------------------------------------------------------- render
def pick_encoder(prefer: str = "auto") -> tuple[str, list[str]]:
    cands = (
        [prefer]
        if prefer != "auto"
        else ["h264_nvenc", "h264_qsv", "h264_amf", "libx264"]
    )
    for enc in cands:
        if not ff_has("encoder", enc):
            continue
        cp = run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-f",
                "lavfi",
                "-i",
                "color=c=black:s=256x256:r=30",
                "-frames:v",
                "5",
                "-c:v",
                enc,
                "-f",
                "null",
                "-",
            ],
            check=False,
        )
        if cp.returncode == 0:
            if enc == "libx264":
                return enc, ["-preset", "slow", "-profile:v", "high", "-level", "4.2"]
            if enc == "h264_nvenc":
                return enc, [
                    "-preset",
                    "p5",
                    "-rc",
                    "vbr",
                    "-cq",
                    "19",
                    "-profile:v",
                    "high",
                ]
            if enc == "h264_qsv":
                return enc, ["-preset", "slower", "-global_quality", "20"]
            if enc == "h264_amf":
                return enc, ["-quality", "quality", "-rc", "vbr_peak"]
    return "libx264", ["-preset", "medium"]


def make_gradient_png(
    path: Path,
    top_alpha: float = 0.38,
    top_px: int = 640,
    bottom_alpha: float = 0.32,
    bottom_from: int = 940,
) -> Path:
    import numpy as np
    from PIL import Image

    a = np.zeros((H, W), dtype=np.float32)
    ys = np.arange(H)
    top = np.clip(1 - ys / top_px, 0, 1) * top_alpha
    bot = np.clip((ys - bottom_from) / (H - bottom_from), 0, 1) * bottom_alpha
    a[:] = np.maximum(top, bot)[:, None]
    img = np.zeros((H, W, 4), dtype=np.uint8)
    img[..., 3] = (a * 255).astype(np.uint8)
    Image.fromarray(img, "RGBA").save(path)
    return path


def zoom_expr(zooms: list[dict], fps: int) -> str:
    """zoompan uchun z ifodasi (in = kadr raqami, d=1). ease-out ko'tarilish, hold, keyin 1."""
    terms = []
    for z in zooms:
        t0 = z["t"]
        amt = z.get("amount", 1.15)
        d = max(1 / fps, z.get("dur", 0.33))
        if z["type"] == "openOut":
            # 1.5 → 1.0, ease-out
            terms.append(
                f"if(between(T,{t0:.3f},{t0 + d:.3f}),1+({amt}-1)*pow(1-(T-{t0:.3f})/{d:.3f},2),"
            )
        elif z["type"] == "punch":
            hold = z.get("hold", 1.6)
            terms.append(
                f"if(between(T,{t0:.3f},{t0 + d:.3f}),1+({amt}-1)*(1-pow(1-(T-{t0:.3f})/{d:.3f},2)),"
            )
            terms.append(f"if(between(T,{t0 + d:.3f},{t0 + d + hold:.3f}),{amt},")
        elif z["type"] == "push":
            terms.append(
                f"if(between(T,{t0:.3f},{t0 + d:.3f}),1+({amt}-1)*(0.5-0.5*cos(PI*(T-{t0:.3f})/{d:.3f})),"
            )
            terms.append(f"if(between(T,{t0 + d:.3f},{t0 + d + 1.0:.3f}),{amt},")
    expr = "".join(terms) + "1" + ")" * sum(1 for _ in terms)
    return expr.replace("T", f"(in/{fps})")


def build_select(cuts: list[dict]) -> str:
    return "+".join(f"between(t,{c['in']:.3f},{c['out']:.3f})" for c in cuts)


def two_pass_loudnorm_measure(audio_filter_graph_cmd: list[str]) -> dict | None:
    cp = run(audio_filter_graph_cmd, check=False)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", cp.stderr or "", re.DOTALL)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except Exception:
        return None


def cmd_render(args) -> None:
    prj = Project(Path(args.project))
    prj.need("captions", "captions")
    if not prj.is_done("sfx"):
        log("SFX treki yo'q → avval `sfx` tavsiya etiladi; SFXsiz davom etiladi")
    st = prj.state
    probe = st["source"]
    an = prj.analysis
    cuts = prj.cuts
    plan = read_json(prj.p("04_captions", "plan.json"))
    brand = prj.brand
    fps = st["fps_out"]
    dur = edit_duration(cuts)
    rf = an["reframe"]
    draft = args.draft
    st["version_no"] = st.get("version_no", 1)
    ver = st["version_no"]
    prefix = brand.get("output_prefix", "")
    out = prj.p(
        "05_render", f"{prefix}{prj.name}_{'xom' if draft else 'montaj'}_v{ver}.mp4"
    )
    tmp = prj.p("tmp", "x").parent
    grad = make_gradient_png(tmp / "gradient.png")
    inputs = ["-i", str(prj.source)]
    idx = 1
    music = (
        read_json(prj.p("04_edit", "music.json"))
        if prj.p("04_edit", "music.json").exists() and not args.no_music
        else None
    )
    sfx = (
        prj.p("04_edit", "sfx.wav")
        if prj.p("04_edit", "sfx.wav").exists() and not args.no_sfx
        else None
    )
    if music:
        inputs += ["-i", music["file"]]
        m_idx = idx
        idx += 1
    if sfx:
        inputs += ["-i", str(sfx)]
        s_idx = idx
        idx += 1
    inputs += ["-loop", "1", "-i", str(grad)]
    g_idx = idx
    idx += 1
    logo = None
    if plan.get("logo") and brand.get("logo", {}).get("file"):
        lf = Path(brand["logo"]["file"])
        if not lf.is_absolute() and st.get("library"):
            lf = Path(st["library"]) / lf
        if lf.exists():
            inputs += ["-loop", "1", "-i", str(lf)]
            l_idx = idx
            idx += 1
            logo = lf
    # ---------------- video
    sel = build_select(cuts)
    vf = [f"fps={fps}", f"select='{sel}'", f"setpts=N/({fps}*TB)"]
    if probe["hdr"] != "none":
        if ff_has("filter", "zscale") and ff_has("filter", "tonemap"):
            vf += [
                "zscale=t=linear:npl=100",
                "format=gbrpf32le",
                "zscale=p=bt709",
                "tonemap=tonemap=hable:desat=0",
                "zscale=t=bt709:m=bt709:r=tv",
                "format=yuv420p",
            ]
        else:
            vf += ["colorspace=all=bt709:iall=bt2020:fast=1"]  # yumshoq fallback
    # reframe: scale → crop (yuzga markaz)
    vf += [
        f"scale={rf['scaled_w']}:{rf['scaled_h']}:flags=lanczos",
        f"crop={W}:{H}:{rf['crop_x']}:{rf['crop_y']}",
    ]
    zooms = [z for z in plan.get("zooms", []) if z["t"] < dur]
    if zooms and not args.no_zoom:
        # yuz markazi (edit vaqt) → zoompan x,y
        faces = an.get("faces_out", [])
        fx, fy = 540, 810
        if faces:
            fx = sum(f["x"] + f["w"] / 2 for f in faces) / len(faces)
            fy = sum(f["y"] + f["h"] / 2 for f in faces) / len(faces)
        fxr, fyr = fx / W, fy / H
        zexpr = zoom_expr(zooms, fps)
        vf += [
            f"scale={W * 2}:{H * 2}:flags=lanczos",
            f"zoompan=z='{zexpr}':x='clip({fxr:.4f}*iw-iw/zoom/2,0,iw-iw/zoom)':y='clip({fyr:.4f}*ih-ih/zoom/2,0,ih-ih/zoom)':d=1:s={W}x{H}:fps={fps}",
        ]
    if plan.get("gradients", {}).get("top", True) or plan.get("gradients", {}).get(
        "bottom", True
    ):
        pass
    vchain = ",".join(vf)
    fc = [
        f"[0:v]{vchain}[v0]",
        f"[v0][{g_idx}:v]overlay=0:0:shortest=1:format=auto[v1]",
    ]
    last = "v1"
    if logo:
        lg = brand["logo"]
        lw = int(lg.get("width", 150))
        fc.append(
            f"[{l_idx}:v]scale={lw}:-1,format=rgba,colorchannelmixer=aa={lg.get('opacity', 0.92)}[lg]"
        )
        fc.append(
            f"[{last}][lg]overlay={int(lg.get('x', 930)) - lw}:{int(lg.get('y', 260))}:shortest=1[v2]"
        )
        last = "v2"
    ass_path = prj.p("04_captions", "captions.ass")
    ass_esc = str(ass_path).replace("\\", "/").replace(":", "\\:")
    fonts_esc = str(FONTS_DIR).replace("\\", "/").replace(":", "\\:")
    draft_scale = "scale=720:1280," if draft else ""
    fc.append(f"[{last}]ass='{ass_esc}':fontsdir='{fonts_esc}',{draft_scale}format=yuv420p[vout]")
    # ---------------- audio
    speech = an.get("speech", {})
    strong = (speech.get("snr_db") or 30) < 22
    voice_chain = [
        "aselect='" + sel + "'",
        "asetpts=N/SR/TB",
        "aresample=48000",
        "highpass=f=80",
        f"afftdn=nf={-30 if strong else -22}:nr={14 if strong else 8}",
        "equalizer=f=320:t=q:w=1.2:g=-2.5",
        "equalizer=f=2200:t=q:w=1.0:g=2",
        "equalizer=f=4500:t=q:w=1.0:g=2",
        "deesser=i=0.5",
        "acompressor=threshold=-22dB:ratio=2.5:attack=5:release=90:makeup=2",
    ]
    fc.append(f"[0:a]{','.join(voice_chain)}[voice]")
    mix_inputs = ["[voice]"]
    if music:
        m_start = float(music.get("start") or 0)
        hook_gain = music.get("level_db_hook", MUSIC_UNDER_VOICE_DB + 6)
        under = music.get("level_db_under_voice", MUSIC_UNDER_VOICE_DB)
        # hook (0-4 s) balandroq, keyin nutq ostida; drop → payoff ga to'g'rilash: boshlanish siljitiladi
        drop = music.get("drop")
        big = plan.get("big_moment", {}).get("t")
        if drop and big and drop > big:
            m_start = max(0.0, drop - big)
        vol = f"volume='if(lt(t,4),{10 ** (hook_gain / 20):.3f},if(lt(t,5),{10 ** (hook_gain / 20):.3f}+({10 ** (under / 20):.3f}-{10 ** (hook_gain / 20):.3f})*(t-4),{10 ** (under / 20):.3f}))':eval=frame"
        fc.append(
            f"[{m_idx}:a]atrim=start={m_start:.3f},asetpts=PTS-STARTPTS,aresample=48000,apad,atrim=0:{dur:.3f},afade=t=in:d=0.6,afade=t=out:st={max(0, dur - 2.5):.3f}:d=2.5,{vol}[m0]"
        )
        fc.append("[voice]asplit=2[vA][vB]")
        fc.append(
            "[m0][vB]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=320:makeup=1[mduck]"
        )
        mix_inputs = ["[vA]", "[mduck]"]
    if sfx:
        fc.append(f"[{s_idx}:a]aresample=48000,apad,atrim=0:{dur:.3f}[sfx]")
        mix_inputs.append("[sfx]")
    fc.append(
        f"{''.join(mix_inputs)}amix=inputs={len(mix_inputs)}:normalize=0:dropout_transition=0[mix]"
    )
    # loudnorm 2 bosqich: 1) o'lchash
    a_fc = [f for f in fc if (re.match(r"^\[\d+:a\]", f) or f.startswith("[voice]") or f.startswith("[m0]") or f.startswith("[vA]") or f.startswith("[vB]") or f.endswith("[mix]"))]
    a_inputs, i = [], 0
    while i < len(inputs):
        if inputs[i] == "-loop":
            i += 4
            continue
        a_inputs.append(inputs[i])
        i += 1
    measure_cmd = ["ffmpeg", "-v", "info", "-y", *a_inputs, "-filter_complex",
                   ";".join(a_fc) + f";[mix]loudnorm=I={TARGET_LUFS}:TP={LOUDNORM_TP}:LRA=11:print_format=json[ln]",
                   "-map", "[ln]", "-f", "null", "-"]
    meas = two_pass_loudnorm_measure(measure_cmd)
    if meas:
        ln = (
            f"loudnorm=I={TARGET_LUFS}:TP={LOUDNORM_TP}:LRA=11:measured_I={meas['input_i']}:measured_TP={meas['input_tp']}:measured_LRA={meas['input_lra']}"
            f":measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}:linear=true:print_format=summary"
        )
    else:
        ln = f"loudnorm=I={TARGET_LUFS}:TP={LOUDNORM_TP}:LRA=11"
    fc.append(
        f"[mix]{ln},alimiter=limit=0.85:attack=2:release=50:level=false,aresample=48000[aout]"
    )
    enc, enc_opts = pick_encoder(args.encoder)
    if draft:
        vopts = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "23"]
        aopts = ["-c:a", "aac", "-b:a", "160k"]
    else:
        vopts = [
            "-c:v",
            enc,
            *enc_opts,
            *(["-crf", "17"] if enc == "libx264" else []), "-maxrate", "20M", "-bufsize", "32M",
            "-pix_fmt",
            "yuv420p",
            "-g",
            str(fps * 2),
            "-colorspace",
            "bt709",
            "-color_primaries",
            "bt709",
            "-color_trc",
            "bt709",
        ]
        aopts = ["-c:a", "aac", "-b:a", "256k", "-ar", "48000"]
    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-stats",
        "-y",
        *inputs,
        "-filter_complex",
        ";".join(fc),
        "-map",
        "[vout]",
        "-map",
        "[aout]",
        *vopts,
        *aopts,
        "-movflags",
        "+faststart",
        "-t",
        f"{dur:.3f}",
        str(out),
    ]
    write_text(
        prj.p("05_render", f"render_v{ver}.cmd.txt"),
        " ".join(f'"{c}"' if " " in c else c for c in cmd),
    )
    log(f"Render boshlandi: {enc}, {W}x{H}@{fps}, {dur:.1f} s → {out.name}")
    t0 = time.time()
    cp = subprocess.run(
        cmd, capture_output=True, text=True, encoding="utf-8", errors="replace"
    )
    if cp.returncode != 0:
        write_text(prj.p("05_render", f"render_v{ver}.err.txt"), cp.stderr or "")
        prj.mark("render", done=False, error=(cp.stderr or "")[-800:])
        raise SystemExit(f"XATO render: {(cp.stderr or '')[-1800:]}")
    secs = round(time.time() - t0, 1)
    info = probe_source(out)
    write_json(
        prj.p("05_render", f"render_v{ver}.json"),
        {
            "out": str(out),
            "encoder": enc,
            "seconds": secs,
            "draft": draft,
            "probe": info,
            "music": bool(music),
            "sfx": bool(sfx),
            "zooms": len(zooms),
            "cuts": len(cuts),
        },
    )
    prj.mark("render", out=str(out), encoder=enc, seconds=secs, draft=draft)
    log(
        f"Render tayyor ({secs} s): {out} — {info['width']}x{info['height']} @ {info['fps']} fps, {info['duration']} s, {info['size_mb']} MB"
    )


# ----------------------------------------------------------------------------- QC
def detect_black_freeze(video: Path) -> dict:
    cp = run(
        [
            "ffmpeg",
            "-v",
            "info",
            "-i",
            video,
            "-vf",
            "blackdetect=d=0.3:pix_th=0.10,freezedetect=n=0.001:d=2.0",
            "-an",
            "-f",
            "null",
            "-",
        ],
        check=False,
    )
    txt = cp.stderr or ""
    blacks = [
        {"start": float(m.group(1)), "end": float(m.group(2))}
        for m in re.finditer(r"black_start:([0-9.]+) black_end:([0-9.]+)", txt)
    ]
    freezes = [float(m.group(1)) for m in re.finditer(r"freeze_start: ([0-9.]+)", txt)]
    return {"black": blacks, "freeze_starts": freezes}


def faststart_ok(video: Path) -> bool:
    with open(video, "rb") as f:
        head = f.read(2_000_000)
    im, id_ = head.find(b"moov"), head.find(b"mdat")
    return im != -1 and (id_ == -1 or im < id_)


def cmd_qc(args) -> None:
    target = Path(args.target)
    prj = None
    if (target / "state.json").exists():
        prj = Project(target)
        rend = prj.state.get("stages", {}).get("render", {}).get("out")
        if not rend:
            raise SystemExit("XATO: render qilinmagan")
        video = Path(rend)
    else:
        video = target
    probe = probe_source(video)
    loud = measure_loudness(video)
    bf = detect_black_freeze(video)
    checks = []

    def chk(group, name, ok, detail=""):
        checks.append({"group": group, "name": name, "ok": bool(ok), "detail": detail})

    # 3-blok: VIDEO ENGINEER (texnik)
    chk(
        "engineer",
        "1080x1920",
        probe["width"] == W and probe["height"] == H,
        f"{probe['width']}x{probe['height']}",
    )
    chk(
        "engineer",
        "H.264 yuv420p",
        probe["codec"] == "h264" and probe["pix_fmt"] == "yuv420p",
        f"{probe['codec']} {probe['pix_fmt']}",
    )
    chk("engineer", "FPS 30/60", round(probe["fps"]) in (30, 60), str(probe["fps"]))
    chk("engineer", "faststart (moov oldinda)", faststart_ok(video))
    chk("engineer", "qora kadr yo'q", not bf["black"], str(bf["black"][:3]))
    chk(
        "engineer",
        "muzlagan kadr yo'q (≥2 s)",
        not bf["freeze_starts"],
        str(bf["freeze_starts"][:3]),
    )
    bitrate = probe["size_mb"] * 8 / max(0.1, probe["duration"])
    chk("engineer", "bitrate ≥ 8 Mbps (real kamera manbasi uchun; sintetik/oddiy kadrda past bo'lishi normal)", bitrate >= 8, f"{bitrate:.1f} Mbps")
    chk(
        "engineer",
        "davomiylik 15–90 s",
        15 <= probe["duration"] <= 90,
        f"{probe['duration']} s",
    )
    # 4-blok: SOUND
    I = loud.get("integrated_lufs")
    TP = loud.get("true_peak_dbtp")
    chk(
        "sound",
        "integral -14 ±1 LUFS",
        I is not None and abs(I - TARGET_LUFS) <= 1.0,
        f"{I} LUFS",
    )
    chk(
        "sound",
        "true peak ≤ -1 dBTP",
        TP is not None and TP <= TARGET_TP + 0.1,
        f"{TP} dBTP",
    )
    chk("sound", "LRA ≤ 12", (loud.get("lra") or 0) <= 12, f"{loud.get('lra')}")
    # ovoz yo'q joylar (final)
    tmpw = video.parent / (video.stem + "_qc16.wav")
    extract_audio(video, tmpw, 16000, 1)
    sp = rms_speech_segments(tmpw)
    long_p = [p for p in sp.get("pauses", []) if p["dur"] > 2.5]
    chk("sound", "2.5 s dan uzun bo'sh oraliq yo'q", not long_p, str(long_p[:3]))
    try:
        tmpw.unlink()
    except Exception:
        pass
    # 2-blok: DESIGNER (overlays)
    if prj:
        ov = read_json(prj.p("04_captions", "overlays.json"), [])
        plan = read_json(prj.p("04_captions", "plan.json"), {})
        out_safe = [
            o
            for o in ov
            if not (
                SAFE["x0"] - 2 <= o["box"][0]
                and o["box"][2] <= SAFE["x1"] + 2
                and SAFE["y0"] - 2 <= o["box"][1]
                and o["box"][3] <= SAFE["y1"] + 2
            )
        ]
        chk(
            "designer",
            "hamma yozuv safe zonada (x150–930, y230–1595)",
            not out_safe,
            f"{len(out_safe)} ta tashqarida: "
            + ", ".join(o["id"] for o in out_safe[:5]),
        )
        subs = [c for c in plan.get("cues", []) if c["kind"] == "subtitle"]
        bad = [c for c in subs if len(c["text"]) > 22 or len(c["text"].split()) > 3]
        chk("designer", "subtitr ≤3 so'z va ≤22 belgi", not bad, f"{len(bad)} ta uzun")
        short = [c for c in subs if c["e"] - c["s"] < 0.17]
        chk("designer", "subtitr ≥ 5 kadr", not short, f"{len(short)}")
        hook = next((c for c in plan.get("cues", []) if c["kind"] == "hook"), None)
        chk(
            "creative",
            "hook 1-kadrdan, ≤12 so'z",
            hook is not None and hook["s"] <= 0.05 and len(hook["text"].split()) <= 12,
            hook["text"] if hook else "yo'q",
        )
        cta = next((c for c in plan.get("cues", []) if c["kind"] == "cta"), None)
        chk(
            "creative",
            "CTA oxirgi 3–5 s da bitta qator",
            cta is not None and probe["duration"] - cta["s"] <= 5.5,
            cta["text"] if cta else "yo'q",
        )
        zooms = plan.get("zooms", [])
        gaps_ok = all(
            b["t"] - a["t"] >= 8
            for a, b in zip(zooms, zooms[1:])
            if a["type"] != "openOut"
        )
        chk(
            "creative",
            "zoom ≤5 va oraliq ≥8 s",
            len(zooms) <= 5 and gaps_ok,
            f"{len(zooms)} ta",
        )
        presets_used = len(set(c.get("preset") for c in plan.get("cues", [])))
        need = 20 if probe["duration"] >= 45 else max(6, int(probe["duration"] / 3))
        chk(
            "designer",
            f"dizayn xilma-xilligi ≥ {need}",
            presets_used >= need,
            f"{presets_used} ta preset",
        )
        fi = (
            prj.state.get("stages", {}).get("captions", {}).get("face_intersections", 0)
        )
        chk("designer", "yuz bilan kesishuv 0", fi == 0, str(fi))
        cap_stage = prj.state.get("stages", {}).get("captions", {})
        hm, cu = cap_stage.get("head_margin_intersections", 0), cap_stage.get("close_up_cues", 0)
        chk("designer", "bosh qutisi (soch/peshona +45%) ham bo'sh (yaqin planda istisno)", hm == 0 or cu > 0, f"{hm} ta; yaqin plan: {cu}")
        ass_path = prj.p("04_captions", "captions.ass")
        sizes = [int(m) for m in re.findall(r"^Style: S_(?!box)[^,]*,[^,]+,(\d+)", ass_path.read_text(encoding="utf-8"), re.M)] if ass_path.exists() else []
        chk("designer", "matn shrifti ≥ 44 px (01-standartlar)", bool(sizes) and min(sizes) >= 44, f"eng kichik {min(sizes) if sizes else '-'} px")
        col = prj.state.get("stages", {}).get("captions", {}).get("collisions", 0)
        chk("designer", "elementlar bir-birini yopmaydi (to'qnashuv 0)", col == 0, str(col))
        sk = read_json(prj.p("04_edit", "sfx-events.json"), {})
        chk(
            "sound",
            "SFX kutubxonada yetishmagan rollar",
            not sk.get("skipped"),
            ", ".join(sorted(set(s["role"] for s in sk.get("skipped", [])))),
        )
        chk(
            "sound",
            "taqiqlangan SFX (suv, shisha) yo'q",
            not any(
                k in (e.get("file", "").lower())
                for e in sk.get("events", [])
                for k in ("water", "bubble", "glass", "shatter")
            ),
        )
    # kontakt varaq (1 fps)
    sheet_dir = prj.p("06_qc", "x").parent if prj else video.parent
    sheet = contact_sheet(
        video, sheet_dir / f"{video.stem}_qc-varaq.png", every=1.0, cols=8, thumb_w=180
    )
    total = len(checks)
    passed = sum(1 for c in checks if c["ok"])
    score_auto = round(100 * passed / max(1, total))
    md = [
        f"# QC hisobot — {video.name}",
        f"Vaqt: {now()}",
        "",
        f"Avtomatik tekshiruv: {passed}/{total} ✓  (texnik ball {score_auto}/100)",
        "",
        "| Blok | Tekshiruv | Natija | Tafsilot |",
        "|---|---|---|---|",
    ]
    md += [
        f"| {c['group']} | {c['name']} | {'✓' if c['ok'] else '✗'} | {c['detail']} |"
        for c in checks
    ]
    md += [
        "",
        f"Kontakt-varaq (1 fps): {sheet}",
        "",
        "## 5 ta to'liq ko'rish (Claude kontakt-varaq + kadrlar bo'yicha to'ldiradi; har o'tishda ≥10 kamchilik vaqt kodi bilan, topilmasa to'qima)",
        "### 1 — Creative Director: hook, 1-kadr, qiziqish, hikoya, zerikarli joy, B-roll mosligi, hissiyot, professional ko'rinish, yakun, qayta ko'rish sababi",
        "### 2 — Designer: shrift, rang, caption dizayni, animatsiya, hizalanish, bo'shliq, kompozitsiya, safe zona, brend, premium estetika",
        "### 3 — Video Engineer: yuqoridagi jadval + dropped frames, HDR konvertatsiya, A/V sinxron",
        "### 4 — Sound Designer: nutq ravshanligi, musiqa balansi, shovqin, SFX, bass, kesilish, telefonda/quloqchinda (QULOQ BILAN TINGLANMAGAN deb yozing, agar shunday bo'lsa)",
        "### 5 — Tomoshabin/Marketolog: ko'rarmidim, 1-soniyada o'tib ketarmidim, oxirigacha, ulasharmidim, saqlarmidim, obuna, ishonch, xizmat, raqobat, keyingi video",
        "",
        "## 100 ballik baho (halol): Hook 15 | B-roll 15 | Storytelling 10 | Caption 10 | Animation 10 | Color 10 | Sound 10 | Retention 5 | Technical 5 | Brand 5 | Emotion 5",
        "",
        "## Tekshirilgan / taxmin qilingan",
        "- Tekshirildi: ffprobe, ebur128, blackdetect, freezedetect, safe zona (overlays.json), kontakt-varaq",
        "- Taxmin: subtitr matni mantiqiy tuzatilganmi (odam tekshiradi), B-roll mosligi, ovoz sifati quloq bilan",
    ]
    rep = sheet_dir / f"{video.stem}_qc-hisobot.md"
    write_text(rep, "\n".join(md))
    write_json(
        sheet_dir / f"{video.stem}_qc.json",
        {
            "video": str(video),
            "probe": probe,
            "loudness": loud,
            "checks": checks,
            "score_auto": score_auto,
            "sheet": str(sheet),
        },
    )
    if prj:
        prj.mark(
            "qc", passed=passed, total=total, score_auto=score_auto, report=str(rep)
        )
    log("\n".join(md[: 8 + len(checks)]))
    log(f"\nHisobot: {rep}")


# ----------------------------------------------------------------------------- deliver
POST_TEMPLATE = """# Post materiallari — {name} ({brand})

## 3 ta sarlavha
1.
2.
3.

## Instagram caption
{hook}

(3 ta qisqa foydali qator)

Saqlab qo'ying 📌
👉 {cta}

#teglar (eng mos 10–15 ta; SEO kalit so'zlar)

## Telegram post
🏛 {hook}
...
📲 {{telefon}}
✈️ {{telegram}}
📍 {{manzil}}

## Story matni (3 ekran: moment → xulosa → so'rovnoma)
1.
2.
3.

## YouTube Shorts
Title:
Description:
Keywords:

## Birinchi izoh
...

## Musiqa
{music}

## Eslatma
Faktlar tekshirilgan manbalar: ...  Kafolat so'zlari yo'q. Nashr faqat Bobur aka tasdig'i bilan.
"""


def cmd_deliver(args) -> None:
    prj = Project(Path(args.project))
    prj.need("render", "render")
    st = prj.state
    rend = Path(st["stages"]["render"]["out"])
    if st["stages"]["render"].get("draft"):
        raise SystemExit(
            "XATO: oxirgi render xom (draft). `render` ni --draft siz bajaring."
        )
    brand = prj.brand
    prefix = brand.get("output_prefix", "")
    ver = st.get("version_no", 1)
    ddir = prj.p("07_deliver", "x").parent
    final = ddir / f"{prefix}{prj.name}_montaj_v{ver}.mp4"
    shutil.copy2(rend, final)
    # mobil preview
    mobile = ddir / f"{prefix}{prj.name}_mobil_v{ver}.mp4"
    run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            final,
            "-vf",
            "scale=720:1280",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "26",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-movflags",
            "+faststart",
            mobile,
        ]
    )
    # 3 muqova: hook (0.6 s), payoff (big moment), oxiri (CTA oldi)
    plan = read_json(prj.p("04_captions", "plan.json"), {})
    dur = probe_source(final)["duration"]
    times = [0.6, plan.get("big_moment", {}).get("t", dur * 0.5), max(0.5, dur - 5.0)]
    covers = []
    for i, t in enumerate(times, 1):
        c = ddir / f"{prefix}{prj.name}_muqova_{i}.jpg"
        run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-ss",
                f"{min(t, dur - 0.1):.2f}",
                "-i",
                final,
                "-frames:v",
                "1",
                "-q:v",
                "2",
                c,
            ]
        )
        covers.append(str(c))
        c45 = ddir / f"{prefix}{prj.name}_post_{i}.jpg"  # 1080x1350 (4:5) crop
        run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-ss",
                f"{min(t, dur - 0.1):.2f}",
                "-i",
                final,
                "-frames:v",
                "1",
                "-vf",
                "crop=1080:1350:0:285",
                "-q:v",
                "2",
                c45,
            ]
        )
    srt_src = prj.p("04_captions", f"{prj.name}.srt")
    if srt_src.exists():
        shutil.copy2(srt_src, ddir / f"{prefix}{prj.name}.srt")
    music = read_json(prj.p("04_edit", "music.json"), {})
    hook = next((c["text"] for c in plan.get("cues", []) if c["kind"] == "hook"), "")
    cta = next(
        (c["text"] for c in plan.get("cues", []) if c["kind"] == "cta"),
        brand["cta_examples"][0],
    )
    write_text(
        ddir / "post-matn.md",
        POST_TEMPLATE.format(
            name=prj.name,
            brand=brand["name"],
            hook=hook,
            cta=cta,
            music=f"{Path(music.get('original', '')).name} — {music.get('license', '')}"
            if music
            else "musiqa yo'q",
        ),
    )
    qc = st.get("stages", {}).get("qc", {})
    rep = [
        f"✅ VIDEO TAYYOR — {prj.name} ({brand['name']})",
        "",
        f"🎬 Tayyor Reels: {final}",
        f"📱 Mobil preview: {mobile}",
        f"🖼 Muqovalar: {len(covers)} ta (1080x1920) + 3 ta 4:5",
        f"📝 Post matni: {ddir / 'post-matn.md'}",
        f"🎵 Musiqa: {Path(music.get('original', '')).name if music else 'yo‘q'}",
        f"📊 QC: {qc.get('passed')}/{qc.get('total')} avtomatik, hisobot {qc.get('report')}",
        "",
        f"Davomiylik: {dur} s | Resolution: 1080x1920 | FPS: {st['fps_out']} | Hajm: {round(final.stat().st_size / 1e6, 1)} MB | Versiya: v{ver}",
        "",
        "Taxminlar / tekshirilmaganlar:",
        "- Ovoz quloq bilan tinglanmagan (faqat o'lchov)",
        "- Subtitr matni: Whisper + mantiqiy tuzatish (shubhali so'zlar 03_transcript/sozlar-tekshirish.md)",
        "- Faktlar: manbalar ro'yxati post-matn.md da to'ldiriladi",
    ]
    write_text(ddir / "hisobot.md", "\n".join(rep))
    # kutubxonaga eksport
    if st.get("library"):
        lib = Path(st["library"])
        for f in [final, mobile]:
            shutil.copy2(f, lib / "17_EXPORTS" / f.name)
        shutil.copy2(mobile, lib / "30_MOBILE_DELIVERY" / mobile.name)
        for c in covers:
            shutil.copy2(c, lib / "21_THUMBNAILS" / Path(c).name)
    prj.mark("deliver", final=str(final), mobile=str(mobile), covers=covers)
    st["version_no"] = ver + 1
    prj.save()
    log("\n".join(rep))


# ----------------------------------------------------------------------------- status / brandkit
def cmd_status(args) -> None:
    prj = Project(Path(args.project))
    st = prj.state
    log(f"Loyiha: {prj.name} | brend: {st['brand']} | manba: {st['source']['path']}")
    for s in STAGES:
        info = st.get("stages", {}).get(s)
        mark = (
            "✓"
            if info and info.get("done")
            else (
                "⏳ kutilmoqda"
                if info and info.get("waiting")
                else ("✗ xato" if info and info.get("error") else "·")
            )
        )
        extra = {
            k: v for k, v in (info or {}).items() if k not in ("done", "at", "waiting")
        }
        log(
            f"  {s:11s} {mark}  {json.dumps(extra, ensure_ascii=False)[:120] if extra else ''}"
        )
    nxt = next(
        (s for s in STAGES if not st.get("stages", {}).get(s, {}).get("done")), None
    )
    log(f"Keyingi bosqich: {nxt or 'hammasi tayyor'}")


def cmd_brandkit(args) -> None:
    from PIL import Image

    img = Image.open(args.logo).convert("RGBA")
    px = [
        p
        for p in img.getdata()
        if p[3] > 200 and not (p[0] > 240 and p[1] > 240 and p[2] > 240)
    ]
    if not px:
        raise SystemExit("XATO: logoda rangli piksel topilmadi")
    small = Image.new("RGB", (len(px), 1))
    small.putdata([(r, g, b) for r, g, b, a in px])
    q = small.quantize(colors=6, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[:18]
    counts = sorted(q.getcolors(), reverse=True)
    out = []
    for cnt, i in counts:
        r, g, b = pal[i * 3 : i * 3 + 3]
        out.append({"hex": f"#{r:02X}{g:02X}{b:02X}", "share": round(cnt / len(px), 3)})
    b = load_brand(args.brand)
    b["palette_candidates"] = out
    b["palette_candidates_note"] = (
        f"logodan ({Path(args.logo).name}) olingan; tasdiqlangach palette ga ko'chiring"
    )
    write_json(BRANDS_DIR / f"{args.brand}.json", b)
    log(json.dumps(out, indent=1))


# ----------------------------------------------------------------------------- main
def main(argv=None) -> None:
    ap = argparse.ArgumentParser(
        prog="sidq_montaj.py",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("doctor")
    s.add_argument("--json")
    s.set_defaults(fn=cmd_doctor)
    s = sp.add_parser("init-library")
    s.add_argument("root")
    s.set_defaults(fn=cmd_init_library)
    s = sp.add_parser("probe")
    s.add_argument("video")
    s.set_defaults(fn=cmd_probe)
    s = sp.add_parser("init")
    s.add_argument("video")
    s.add_argument("--name", required=True)
    s.add_argument("--brand", choices=["sidq", "bobur"], required=True)
    s.add_argument("--lib")
    s.add_argument("--lang", default="uz")
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_init)
    s = sp.add_parser("analyze")
    s.add_argument("project")
    s.set_defaults(fn=cmd_analyze)
    s = sp.add_parser("transcribe")
    s.add_argument("project")
    s.add_argument("--model", default="medium")
    s.add_argument("--lang", default="uz")
    s.add_argument("--prompt")
    s.add_argument("--offline", action="store_true")
    s.set_defaults(fn=cmd_transcribe)
    s = sp.add_parser("words-from-text")
    s.add_argument("project")
    s.add_argument("--text", required=True)
    s.set_defaults(fn=cmd_words_from_text)
    s = sp.add_parser("cutlist")
    s.add_argument("project")
    s.add_argument("--pause", type=float, default=0.5)
    s.add_argument("--keep", type=float, default=0.25)
    s.add_argument("--keep-head", action="store_true")
    s.add_argument("--keep-tail", action="store_true")
    s.add_argument("--manual")
    s.add_argument("--none", action="store_true")
    s.set_defaults(fn=cmd_cutlist)
    s = sp.add_parser("music-brief")
    s.add_argument("project")
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_music_brief)
    s = sp.add_parser("music-set")
    s.add_argument("project")
    s.add_argument("file")
    s.add_argument("--start", type=float)
    s.add_argument("--drop", type=float)
    s.add_argument("--license")
    s.set_defaults(fn=cmd_music_set)
    s = sp.add_parser("captions")
    s.add_argument("project")
    s.add_argument("--plan")
    s.add_argument("--auto", action="store_true")
    s.set_defaults(fn=cmd_captions)
    s = sp.add_parser("sfx")
    s.add_argument("project")
    s.set_defaults(fn=cmd_sfx)
    s = sp.add_parser("render")
    s.add_argument("project")
    s.add_argument("--draft", action="store_true")
    s.add_argument("--no-music", action="store_true")
    s.add_argument("--no-sfx", action="store_true")
    s.add_argument("--no-zoom", action="store_true")
    s.add_argument("--encoder", default="auto")
    s.set_defaults(fn=cmd_render)
    s = sp.add_parser("qc")
    s.add_argument("target")
    s.set_defaults(fn=cmd_qc)
    s = sp.add_parser("deliver")
    s.add_argument("project")
    s.set_defaults(fn=cmd_deliver)
    s = sp.add_parser("status")
    s.add_argument("project")
    s.set_defaults(fn=cmd_status)
    s = sp.add_parser("brandkit")
    s.add_argument("--logo", required=True)
    s.add_argument("--brand", choices=["sidq", "bobur"], required=True)
    s.set_defaults(fn=cmd_brandkit)
    args = ap.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    if IS_WIN:
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    main()
