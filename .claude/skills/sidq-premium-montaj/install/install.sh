#!/usr/bin/env bash
# SIDQ Premium Montaj — macOS/Linux o'rnatish. Faqat bepul vositalar.
# Ishlatish: bash install.sh [LIBRARY_DIR]
set -u
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
LIB="${1:-$HOME/SIDQ-PREMIUM-MEDIA}"
DST="$HOME/.claude/skills/sidq-premium-montaj"
echo "== SIDQ Premium Montaj o'rnatish =="
if [ -d "$DST" ]; then
  BAK="$DST.bak-$(date +%Y%m%d-%H%M%S)"; echo "Eski skill zaxiralanmoqda: $BAK"; mv "$DST" "$BAK"
fi
mkdir -p "$DST"
rsync -a --exclude node_modules --exclude out "$SKILL/" "$DST/" 2>/dev/null || cp -R "$SKILL/." "$DST/"
echo "Skill ko'chirildi: $DST"
for t in ffmpeg ffprobe python3 node; do
  if command -v "$t" >/dev/null 2>&1; then echo "OK   $t"; else echo "YO'Q $t (brew install ffmpeg / python / node, yoki apt)"; fi
done
python3 -m pip install -q -r "$SKILL/install/requirements.txt" || python3 -m pip install -q --break-system-packages -r "$SKILL/install/requirements.txt"
python3 "$DST/scripts/sidq_montaj.py" init-library "$LIB"
python3 "$DST/scripts/sidq_montaj.py" doctor
echo
echo "Tayyor. Claude Code ni qayta oching. Buyruq: 'MANTAJ QIL' + video."
