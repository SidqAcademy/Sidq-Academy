#!/usr/bin/env python3
"""
Sintetik test videosi: 1920x1080 landshaft "talking head" o'rnini bosuvchi (gradient fon + portret shakli)
+ espeak-ng nutqi (ruscha ovoz, kirill o'zbek matni) pauzalar bilan. Maqsad: dvigatelning hamma
bosqichlarini (analyze → words-from-text → cutlist → captions → sfx → render → qc → deliver) sinash.
Real video o'rnini bosmaydi; Whisper bu muhitda ishlamaydi (model yuklab bo'lmaydi), shuning uchun
words-from-text ishlatiladi.
Foydalanish: python make_test_video.py OUT_DIR
"""

import subprocess
import sys
from pathlib import Path

SENTENCES_LAT = [
    "Italiyada bepul o'qish mumkinmi?",
    "Ko'pchilik yo'q deb o'ylaydi.",
    "Lekin bitta muammo bor.",
    "Hujjatlar muddati universitetga qarab farq qiladi.",
    "Biz har bir talabaga alohida reja tuzamiz.",
    "Natija: o'n beshta talaba grant yutdi.",
    "Bepul konsultatsiya uchun komentda plyus qoldiring.",
]
SENTENCES_CYR = [
    "Италияда бепул ўқиш мумкинми?",
    "Кўпчилик йўқ деб ўйлайди.",
    "Лекин битта муаммо бор.",
    "Ҳужжатлар муддати университетга қараб фарқ қилади.",
    "Биз ҳар бир талабага алоҳида режа тузамиз.",
    "Натижа: ўн бешта талаба грант ютди.",
    "Бепул консультация учун комментда плюс қолдиринг.",
]


def run(cmd):
    subprocess.run([str(c) for c in cmd], check=True, capture_output=True)


def main():
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "test-out").resolve()
    out.mkdir(parents=True, exist_ok=True)
    # 1) nutq bo'laklari (espeak-ng) + orasida 0.9–1.4 s pauza
    parts = []
    for i, s in enumerate(SENTENCES_CYR):
        w = out / f"s{i}.wav"
        subprocess.run(
            ["espeak-ng", "-v", "ru", "-s", "150", "-a", "170", "-w", str(w), s],
            check=True,
            capture_output=True,
        )
        parts.append(w)
    lst = out / "concat.txt"
    sil = out / "sil.wav"
    run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "lavfi",
            "-i",
            "anullsrc=r=22050:cl=mono",
            "-t",
            "1.2",
            sil,
        ]
    )
    lines = []
    lines.append(f"file '{sil}'")
    for p in parts:
        lines.append(f"file '{p}'")
        lines.append(f"file '{sil}'")
    lst.write_text("\n".join(lines), encoding="utf-8")
    speech = out / "speech.wav"
    run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            lst,
            "-ar",
            "48000",
            "-ac",
            "1",
            speech,
        ]
    )
    # yengil shovqin qo'shamiz (realistik SNR)
    speech_n = out / "speech_noisy.wav"
    run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            speech,
            "-f",
            "lavfi",
            "-i",
            "anoisesrc=r=48000:a=0.004:c=pink",
            "-filter_complex",
            "[1:a]atrim=0:60[n];[0:a][n]amix=inputs=2:duration=first:normalize=0[a]",
            "-map",
            "[a]",
            speech_n,
        ]
    )
    dur = float(
        subprocess.run(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "csv=p=0",
                str(speech_n),
            ],
            capture_output=True,
            text=True,
        ).stdout.strip()
    )
    # 2) portret shakli (PIL) — kamera oldidagi odam o'rnida
    from PIL import Image, ImageDraw

    W, H = 1920, 1080
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = 960, 520
    d.ellipse([cx - 260, 700, cx + 260, 1300], fill=(40, 60, 120, 255))  # yelka
    d.ellipse(
        [cx - 120, cy - 160, cx + 120, cy + 160], fill=(222, 184, 150, 255)
    )  # bosh
    d.ellipse([cx - 55, cy - 40, cx - 25, cy - 10], fill=(40, 30, 30, 255))  # ko'zlar
    d.ellipse([cx + 25, cy - 40, cx + 55, cy - 10], fill=(40, 30, 30, 255))
    d.arc(
        [cx - 50, cy + 30, cx + 50, cy + 100], 10, 170, fill=(120, 60, 60, 255), width=6
    )
    port = out / "portrait.png"
    img.save(port)
    # 3) video: harakatli fon + portret, 30 fps, 1920x1080, nutq uzunligida
    video = out / "test_source.mp4"
    run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"gradients=s={W}x{H}:c0=0x1a2a4a:c1=0x5a2a3a:speed=0.02:r=30",
            "-loop",
            "1",
            "-i",
            port,
            "-i",
            speech_n,
            "-filter_complex",
            "[0:v][1:v]overlay=0:0:shortest=1,format=yuv420p[v]",
            "-map",
            "[v]",
            "-map",
            "2:a",
            "-t",
            f"{dur:.2f}",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "20",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            video,
        ]
    )
    (out / "matn.txt").write_text(" ".join(SENTENCES_LAT), encoding="utf-8")
    print(f"TEST VIDEO: {video} ({dur:.1f} s)\nMATN: {out / 'matn.txt'}")


if __name__ == "__main__":
    main()
