# SIDQ Premium Montaj skilli

Joylashuv: [`.claude/skills/sidq-premium-montaj/`](../.claude/skills/sidq-premium-montaj/README.md).

Bu skill SIDQ Academy va Bobur Mansuraliyev shaxsiy blogi uchun video montaj standartini bitta joyga yig'adi:
xom video tahlili, 20 raqobatchi + trend tadqiqoti, 5 musiqa taklifi (majburiy pauza), kesish, hook, 32 caption dizayni,
zoom jadvali, haqiqiy SFX, musiqa duck, −14 LUFS master, 5 marta QC, final/master/mobil/muqova/SRT/post matni.

Dvigatel `scripts/sidq_montaj.py` faqat bepul vositalarga tayanadi (ffmpeg, Python, faster-whisper; Remotion ixtiyoriy).
O'rnatish: `install/install.ps1` (Windows) yoki `install/install.sh`. Sinov: `tests/make_test_video.py` + `tests/README.md`.

Ushbu repo asosan ta'lim hujjatlari toolkiti; montaj skilli loyiha darajasida (`.claude/skills`) saqlanadi va Bobur akaning
kompyuterida global skill sifatida (`~/.claude/skills`) ko'chiriladi.
