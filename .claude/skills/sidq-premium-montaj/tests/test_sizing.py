"""Shrift o'lchami va joylashuv standartlari (01-standartlar): min_size, ikki qavatli plakat, yaqin plan fallback."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("sidq_montaj", ROOT / "scripts" / "sidq_montaj.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
BRAND = json.loads((ROOT / "assets" / "brands" / "sidq.json").read_text(encoding="utf-8"))
_pj = json.loads((ROOT / "assets" / "caption_presets.json").read_text(encoding="utf-8"))
PRESETS = {p["id"]: p for p in (_pj["presets"] if isinstance(_pj, dict) else _pj)}
MAXW = BRAND["layout"]["text_max_width"]


class FitTextTests(unittest.TestCase):
    def test_split_plaque_uses_longest_half(self):
        pr = PRESETS["hook-plaque-split"]
        text, size, lines, wdt = m.fit_text("Italiyada bepul o’qish mumkinmi?", pr, MAXW - 2 * pr["pad_x"], "hook")
        self.assertEqual(size, pr["size"], "ikki qavatli plakat bitta qator deb kichraymasligi kerak")
        self.assertGreaterEqual(size, m.MIN_SIZE["hook"])

    def test_cta_wraps_instead_of_shrinking_below_min(self):
        pr = PRESETS["cta-dynamic"]
        text, size, lines, wdt = m.fit_text("Bepul konsultatsiya uchun komentda plyus qoldiring", pr, MAXW - 2 * pr["pad_x"], "cta")
        self.assertEqual(lines, 2)
        self.assertGreaterEqual(size, m.MIN_SIZE["cta"])
        self.assertLessEqual(wdt, MAXW)

    def test_never_below_min_size(self):
        pr = {**PRESETS["cta-dynamic"], "size": 54}
        _, size, _, _ = m.fit_text("Juda uzun bitta so’z: Konstantinopolsofiyasobori", pr, 400, "cta")
        self.assertGreaterEqual(size, m.MIN_SIZE["cta"])


class PlaceCueTests(unittest.TestCase):
    big_face = [{"t": t / 2, "x": 258, "y": 657, "w": 561, "h": 561} for t in range(0, 50)]

    def test_close_up_keeps_min_size_and_avoids_face_itself(self):
        pr = {**PRESETS["cta-dynamic"], "size": 48, "place_height_mult": 2}
        cue = {"id": "cta", "kind": "cta", "s": 20.8, "e": 23.1, "text": "Bepul konsultatsiya uchun komentda plyus qoldiring"}
        cx, cy, k, mode = m.place_cue(cue, pr, BRAND, self.big_face, 1380)
        self.assertGreaterEqual(48 * k, m.MIN_SIZE["cta"])
        self.assertIn(mode, ("ok", "hair"))
        face = m.face_rect(self.big_face[0])
        self.assertGreater(cy - 48 * 1.3 * 2 / 2, face[3], "CTA yuzning o’zidan (iyak + 24 px) pastda bo’lishi kerak")

    def test_hook_above_face_full_size(self):
        pr = {**PRESETS["hook-plaque-split"], "place_height_mult": 2.1}
        cue = {"id": "hook", "kind": "hook", "s": 0.0, "e": 3.4, "text": "Italiyada bepul o’qish mumkinmi?"}
        cx, cy, k, mode = m.place_cue(cue, pr, BRAND, self.big_face, 420)
        self.assertEqual(k, 1.0)
        self.assertLess(cy + pr["size"] * 1.3 * 2.1 / 2, m.face_rect(self.big_face[0])[1])

    def test_no_face_is_ok_mode(self):
        pr = {**PRESETS["cta-dynamic"], "size": 48}
        cue = {"id": "c", "kind": "cta", "s": 1, "e": 2, "text": "Obuna bo’ling"}
        self.assertEqual(m.place_cue(cue, pr, BRAND, [], 1380)[2:], (1.0, "ok"))


if __name__ == "__main__":
    unittest.main()
