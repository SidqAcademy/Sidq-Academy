# -*- coding: utf-8 -*-
"""
brandkit.py - Instagram storis (1080x1920) va karusel (1080x1440) rasmlari uchun
qayta ishlatiladigan dizayn kutubxonasi. Brend ma'lumotlari brand.json dan olinadi.

Foydalanish:
    from brandkit import Kit, load_brand
    kit = Kit(load_brand("brand.json"), fmt="carousel")   # yoki fmt="story"
    img = kit.new_slide(cont=True)
    kit.title(img, ["YAXSHI ESSE", "NIMADAN BOSHLANADI?"], y=225, accent_last=True)
    kit.save(img, "out/slide1.png")
"""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "..", "fonts")

DEFAULT_BRAND = {
    "name": "BRAND", "sub": "consulting",
    "phone": "+998 00 000 00 00", "slogan": "Always with you",
    "telegram": "", "address": "",
    "colors": {
        "dark": [6, 30, 66], "mid": [0, 92, 214], "bright": [0, 128, 235],
        "glow": [185, 218, 255], "accent": [255, 184, 0],
        "soft": [200, 220, 245], "heart": [70, 150, 255], "button_text": [0, 92, 214],
    },
}

def load_brand(path=None):
    b = json.loads(json.dumps(DEFAULT_BRAND))
    if path and os.path.exists(path):
        u = json.load(open(path, encoding="utf-8"))
        for k, v in u.items():
            if k == "colors": b["colors"].update(v)
            else: b[k] = v
    return b

# ---------------------------------------------------------------- fonts
def bebas(s): return ImageFont.truetype(os.path.join(FONT_DIR, "BebasNeue-Regular.ttf"), s)
def quick(s, w=400):
    f = ImageFont.truetype(os.path.join(FONT_DIR, "Quicksand-VF.ttf"), s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
def lora(s, w=700):
    f = ImageFont.truetype(os.path.join(FONT_DIR, "Lora-Variable.ttf"), s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f

def tsize(d, t, f):
    b = d.textbbox((0, 0), t, font=f); return b[2] - b[0], b[3] - b[1]

def rotated(layer, angle):
    return layer.rotate(angle, expand=True, resample=Image.BICUBIC)

# ---------------------------------------------------------------- icons (RGBA layers)
def flag_layer(w=240, h=160, wave=10, ragged=True, seed=3):
    """AQSH bayrog'i: to'lqinsimon, chap cheti bijir-bijir (ragged)."""
    fl = Image.new("RGBA", (w, h), (0, 0, 0, 0)); fd = ImageDraw.Draw(fl)
    sh = h / 13
    for i in range(13):
        fd.rectangle([0, int(i * sh), w, int((i + 1) * sh) + 1], fill=(190, 25, 50) if i % 2 == 0 else (255, 255, 255))
    cw, ch = int(w * 0.42), int(sh * 7)
    fd.rectangle([0, 0, cw, ch], fill=(40, 52, 120))
    for r in range(5):
        for c in range(6):
            cx = c * cw / 6 + cw / 12; cy = r * ch / 5 + ch / 10
            fd.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill="white")
    a = np.array(fl)
    out = np.zeros((h + 2 * wave, w, 4), dtype=np.uint8)
    for x in range(w):
        off = int(wave + wave * math.sin(x / w * 2 * math.pi * 1.1))
        out[off:off + h, x] = a[:, x]
    res = Image.fromarray(out, "RGBA")
    if ragged:
        arr = np.array(res); rnd = random.Random(seed)
        for y in range(arr.shape[0]):
            cut = rnd.randint(0, 60)
            if cut:
                arr[y, :cut, 3] = (arr[y, :cut, 3] * np.linspace(0, 1, cut)).astype(np.uint8)
        res = Image.fromarray(arr, "RGBA").filter(ImageFilter.BoxBlur(1))
    return res

def paper_layer(w=240, h=304, label="ARIZA", check=True, mid=(0, 92, 214)):
    """Ariza (hujjat) ikoni: ko'k sarlavha, chiziqlar, yashil tasdiq belgisi."""
    S = 2
    lay = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    k = w / 360
    d.rounded_rectangle([0, 0, w * S - 1, h * S - 1], radius=int(22 * k * S), fill=(255, 255, 255, 255))
    hh = int(112 * k * S)
    d.rounded_rectangle([0, 0, w * S - 1, hh], radius=int(22 * k * S), fill=mid + (255,))
    d.rectangle([0, int(60 * k * S), w * S - 1, hh], fill=mid + (255,))
    f = bebas(int(84 * k * S)); tw_, th_ = tsize(d, label, f)
    d.text(((w * S - tw_) // 2, int(10 * k * S)), label, font=f, fill="white")
    for i, yy in enumerate(range(150, 330, 40)):
        if yy * k * S > h * S - 80 * k * S: break
        d.rounded_rectangle([int(40 * k * S), int(yy * k * S), int((360 - 40 - (i % 3) * 30) * k * S), int((yy + 12) * k * S)], radius=int(6 * k * S), fill=(205, 218, 238, 255))
    if check:
        cx, cy, r = int((360 - 100) * k * S), int(h * S - 70 * k * S), int(44 * k * S)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(46, 190, 110, 255))
        d.line([(cx - 20 * k * S, cy + 2 * k * S), (cx - 6 * k * S, cy + 18 * k * S), (cx + 24 * k * S, cy - 16 * k * S)], fill="white", width=int(10 * k * S), joint="curve")
    return lay.resize((w, h), Image.LANCZOS)

def calendar_layer(w=220, h=240, mid=(0, 92, 214), accent=(255, 184, 0)):
    """Kalendar ikoni. Har qanday (w,h) berilsa ham 220x240 da chizilib, keyin kichraytiriladi."""
    S = 2; W0, H0 = 220, 240
    lay = Image.new("RGBA", (W0 * S, H0 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([0, 0, W0 * S - 1, H0 * S - 1], radius=24 * S, fill=(255, 255, 255, 255))
    d.rounded_rectangle([0, 0, W0 * S - 1, 70 * S], radius=24 * S, fill=mid + (255,))
    d.rectangle([0, 40 * S, W0 * S - 1, 70 * S], fill=mid + (255,))
    for x in (55, W0 - 55):
        d.rounded_rectangle([(x - 8) * S, -6 * S, (x + 8) * S, 30 * S], radius=8 * S, fill=(205, 218, 238, 255))
    for r in range(3):
        for c in range(4):
            x0 = 24 + c * 44; y0 = 90 + r * 44
            col = accent + (255,) if (r, c) == (1, 2) else (205, 218, 238, 255)
            d.rounded_rectangle([x0 * S, y0 * S, (x0 + 30) * S, (y0 + 30) * S], radius=7 * S, fill=col)
    return lay.resize((w, h), Image.LANCZOS)

def clock_layer(s=250, mid=(0, 92, 214), accent=(255, 184, 0)):
    S = 2; n = s * S
    lay = Image.new("RGBA", (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.ellipse([0, 0, n - 1, n - 1], fill=(255, 255, 255, 255))
    d.ellipse([n * 0.06, n * 0.06, n * 0.94, n * 0.94], outline=mid + (255,), width=int(n * 0.045))
    c = n / 2
    for k in range(12):
        a = math.radians(k * 30); r0, r1 = n * 0.36, n * 0.41
        d.line([(c + r0 * math.sin(a), c - r0 * math.cos(a)), (c + r1 * math.sin(a), c - r1 * math.cos(a))], fill=(120, 150, 200, 255), width=int(n * 0.02))
    d.line([(c, c), (c, c - n * 0.28)], fill=mid + (255,), width=int(n * 0.05))
    d.line([(c, c), (c + n * 0.20, c + n * 0.08)], fill=mid + (255,), width=int(n * 0.05))
    d.ellipse([c - n * 0.035, c - n * 0.035, c + n * 0.035, c + n * 0.035], fill=accent + (255,))
    return lay.resize((s, s), Image.LANCZOS)

def bookmark_layer(w=96, h=128):
    """Instagram 'saqlash' ikoni: oq kontur (to'ldirilgan shakl strelkaga o'xshab qoladi)."""
    S = 4
    def shape(inset):
        m = Image.new("L", (w * S, h * S), 0); d = ImageDraw.Draw(m)
        i = inset * S; r = int(w * 0.10) * S
        d.rounded_rectangle([i, i, w * S - 1 - i, int(h * 0.7) * S], radius=max(r - i // 2, 2), fill=255)
        d.polygon([(i, int(h * 0.5) * S), (w * S - 1 - i, int(h * 0.5) * S), (w * S - 1 - i, (h - inset) * S),
                   (w * S / 2, int(h * 0.76 - inset * 0.8) * S), (i, (h - inset) * S)], fill=255)
        return m
    outer = np.array(shape(0)).astype(int); inner = np.array(shape(int(w * 0.14))).astype(int)
    alpha = np.clip(outer - inner, 0, 255).astype(np.uint8)
    lay = Image.fromarray(np.dstack([np.full(alpha.shape + (3,), 255, np.uint8), alpha]), "RGBA")
    return lay.resize((w, h), Image.LANCZOS)

def university_layer(w=440, h=356, mid=(0, 70, 170)):
    """Universitet binosi (ustunli) ikoni."""
    W0, H0 = 520, 420; S = 2
    lay = Image.new("RGBA", (W0 * S, H0 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    cream = (255, 255, 255, 255); stone = (228, 236, 248, 255); dark = mid + (255,)
    d.polygon([(W0 * S * 0.5, 30 * S), (30 * S, 150 * S), ((W0 - 30) * S, 150 * S)], fill=cream)
    d.polygon([(W0 * S * 0.5, 62 * S), (92 * S, 134 * S), ((W0 - 92) * S, 134 * S)], fill=stone)
    d.ellipse([W0 * S * 0.5 - 16 * S, 92 * S, W0 * S * 0.5 + 16 * S, 124 * S], fill=dark)
    d.rectangle([20 * S, 150 * S, (W0 - 20) * S, 184 * S], fill=cream)
    n = 6; cw_ = 40; gap = (W0 - 80 - n * cw_) / (n - 1)
    for i in range(n):
        x = 40 + i * (cw_ + gap)
        d.rectangle([x * S, 184 * S, (x + cw_) * S, 340 * S], fill=cream)
        for k in (10, 20, 30):
            d.line([((x + k) * S, 190 * S), ((x + k) * S, 336 * S)], fill=stone, width=3 * S)
        d.rectangle([(x - 5) * S, 184 * S, (x + cw_ + 5) * S, 196 * S], fill=cream)
        d.rectangle([(x - 5) * S, 328 * S, (x + cw_ + 5) * S, 340 * S], fill=cream)
    for i, (x0, y0, y1) in enumerate([(20, 340, 362), (6, 362, 386), (0, 386, 412)]):
        d.rectangle([x0 * S, y0 * S, (W0 - x0) * S, y1 * S], fill=cream if i % 2 == 0 else stone)
    return lay.resize((w, h), Image.LANCZOS)

# ---------------------------------------------------------------- the Kit
class Kit:
    def __init__(self, brand, fmt="carousel"):
        assert fmt in ("carousel", "story")
        self.b = brand; self.c = {k: tuple(v) for k, v in brand["colors"].items()}
        self.fmt = fmt
        self.W, self.H = (1080, 1440) if fmt == "carousel" else (1080, 1920)
        # Instagram storis xavfsiz zonasi: tepada ~250px va pastda ~250px UI bilan yopiladi
        self.safe_top, self.safe_bottom = (0, self.H) if fmt == "carousel" else (250, self.H - 250)

    # ---- background
    def new_slide(self, cont=False, logo=True):
        img = self._bg()
        if logo: self.logo(img)
        if cont: self.cont(img)
        return img

    def _bg(self):
        W, H = self.W, self.H
        yy, xx = np.mgrid[0:H, 0:W].astype(float)
        t = np.clip((xx / W) * 0.45 + (yy / H) * 0.75, 0, 1)[..., None]
        c0, c1, c2 = (np.array(self.c[k]) for k in ("dark", "mid", "bright"))
        base = np.where(t < 0.6, c0 + (c1 - c0) * (t / 0.6), c1 + (c2 - c1) * ((t - 0.6) / 0.4))
        d = np.sqrt(((W - xx) / W) ** 2 + ((H - yy) / H) ** 2)
        g = np.clip(1 - d / 0.45, 0, 1) ** 2
        img = base * (1 - g[..., None]) + np.array(self.c["glow"]) * g[..., None]
        return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB").convert("RGBA")

    # ---- logo (matnli). Storisda: CHAPDA, pastroq (y=240). Karuselda: chap tepada.
    def logo(self, img):
        d = ImageDraw.Draw(img)
        if self.fmt == "story":
            x, y = 80, 240
        else:
            x, y = 86, 52
        d.text((x, y), self.b["name"], font=lora(76), fill="white")
        d.text((x + 6, y + 76), self.b.get("sub", ""), font=quick(34, 700), fill="white")

    def cont(self, img, text="Davomi bor"):
        d = ImageDraw.Draw(img); f = quick(40, 400); w, h = tsize(d, text, f)
        x1 = self.W - 70; soft = self.c["soft"]
        d.line([(x1 - 46, 106), (x1, 106)], fill=soft, width=3)
        d.line([(x1 - 14, 94), (x1, 106), (x1 - 14, 118)], fill=soft, width=3)
        d.text((x1 - 46 - 18 - w, 76), text, font=f, fill=soft)

    # ---- text
    def text(self, img, t, font, y, fill="white", cx=None):
        d = ImageDraw.Draw(img); w, h = tsize(d, t, font)
        d.text(((cx or self.W // 2) - w // 2, y), t, font=font, fill=fill)
        return y + int(font.size * 1.0)

    def grad_text(self, img, t, font, y, cx=None, c0=(255, 255, 255), c1=(185, 215, 255)):
        """Sarlavha uchun oqdan och ko'kka o'tuvchi matn."""
        d = ImageDraw.Draw(img); w, h = tsize(d, t, font)
        m = Image.new("L", (w + 20, int(font.size * 1.3)), 0)
        ImageDraw.Draw(m).text((10, 0), t, font=font, fill=255)
        gx = np.linspace(0, 1, m.width)[None, :]; gy = np.linspace(0, 1, m.height)[:, None]
        tt = np.clip(gx * 0.6 + gy * 0.4, 0, 1)[..., None]
        col = (np.array(c0) * (1 - tt) + np.array(c1) * tt).astype(np.uint8)
        layer = Image.fromarray(np.dstack([col, np.array(m)]).astype(np.uint8), "RGBA")
        img.alpha_composite(layer, ((cx or self.W // 2) - m.width // 2, y))
        return y + int(font.size * 0.98)

    def title(self, img, lines, y, size=104, accent_last=False, gap=0):
        acc = self.c["accent"]
        for i, ln in enumerate(lines):
            last = accent_last and i == len(lines) - 1
            kw = dict(c0=tuple(min(255, v + 20) for v in acc), c1=acc) if last else {}
            y = self.grad_text(img, ln, bebas(size), y, **kw) + gap
        return y

    def wrap(self, d, text, f, maxw):
        out, cur = [], ""
        for w in text.split():
            t = (cur + " " + w).strip()
            if tsize(d, t, f)[0] <= maxw or not cur: cur = t
            else: out.append(cur); cur = w
        if cur: out.append(cur)
        return out

    # ---- shapes
    def shadow_paste(self, img, layer, pos, blur=14, off=(8, 12), alpha=100):
        W, H = self.W, self.H; pad = blur * 3
        sh = Image.new("RGBA", (layer.width + 2 * pad, layer.height + 2 * pad), (0, 0, 0, 0))
        sh.paste((0, 0, 20, alpha), (pad, pad), mask=layer.split()[3])
        sh = sh.filter(ImageFilter.GaussianBlur(blur))
        sx, sy = pos[0] + off[0] - pad, pos[1] + off[1] - pad
        cx0, cy0 = max(0, -sx), max(0, -sy); cx1, cy1 = min(sh.width, W - sx), min(sh.height, H - sy)
        if cx1 > cx0 and cy1 > cy0: img.alpha_composite(sh.crop((cx0, cy0, cx1, cy1)), (sx + cx0, sy + cy0))
        lx0, ly0 = max(0, -pos[0]), max(0, -pos[1]); lx1, ly1 = min(layer.width, W - pos[0]), min(layer.height, H - pos[1])
        if lx1 > lx0 and ly1 > ly0: img.alpha_composite(layer.crop((lx0, ly0, lx1, ly1)), (pos[0] + lx0, pos[1] + ly0))

    def card(self, img, box, fill=(255, 255, 255, 36), r=28):
        ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle(list(box), radius=r, fill=fill, outline=(255, 255, 255, 90), width=2)
        img.alpha_composite(ov)

    def number_card(self, img, top, n, head, sub=None, x0=110, h=140):
        """Raqamli karta: chapda OQ doira (sariq EMAS), matn kartaning o'rtasida."""
        x1 = self.W - x0
        self.card(img, (x0, top, x1, top + h))
        d = ImageDraw.Draw(img)
        d.ellipse([x0 + 22, top + h // 2 - 30, x0 + 82, top + h // 2 + 30], fill="white")
        f = bebas(54); w, hh = tsize(d, str(n), f)
        d.text((x0 + 52 - w // 2, top + h // 2 - hh // 2 - 12), str(n), font=f, fill=self.c["button_text"])
        tx = (x0 + 90 + x1) // 2
        lines = sub.split("\n") if sub else []
        hy = top + (8 if len(lines) > 1 else 14 if lines else h // 2 - 22)
        self.text(img, head, bebas(48), hy, cx=tx)
        ty = top + (62 if len(lines) > 1 else 76)
        for ln in lines:
            self.text(img, ln, quick(26, 500), ty, fill=self.c["soft"], cx=tx); ty += 30

    def check(self, img, x, y, s=54):
        d = ImageDraw.Draw(img)
        d.ellipse([x, y, x + s, y + s], fill=(70, 200, 120))
        d.line([(x + s * .25, y + s * .52), (x + s * .43, y + s * .70), (x + s * .76, y + s * .32)], fill="white", width=8, joint="curve")

    def button(self, img, label, y, size=54):
        d = ImageDraw.Draw(img); f = quick(size, 700) if False else bebas(size + 20)
        w, h = tsize(d, label, f); bx0 = (self.W - w) // 2 - 70
        d.rounded_rectangle([bx0, y, bx0 + w + 140, y + 120], radius=60, fill="white")
        d.text((bx0 + 70, y + 60 - h // 2 - 8), label, font=f, fill=self.c["button_text"])
        return y + 120

    def plus_circle(self, img, cy, r=55):
        d = ImageDraw.Draw(img); cx = self.W // 2; bt = self.c["button_text"]
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill="white")
        d.rectangle([cx - r // 2, cy - 6, cx + r // 2, cy + 6], fill=bt)
        d.rectangle([cx - 6, cy - r // 2, cx + 6, cy + r // 2], fill=bt)

    def chevron(self, img, y, text="Siljiting"):
        d = ImageDraw.Draw(img); f = quick(40, 400)
        d.text((self.W // 2 - 100, y), text, font=f, fill=self.c["soft"])
        cx = self.W // 2 + 55
        d.line([(cx, y + 6), (cx + 28, y + 28), (cx, y + 50)], fill="white", width=9, joint="curve")

    def heart(self, d, cx, cy, s):
        pts = []
        for i in range(0, 360, 4):
            t = math.radians(i)
            x = 16 * math.sin(t) ** 3
            y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            pts.append((cx + x * s / 16, cy - y * s / 16))
        d.polygon(pts, fill=self.c["heart"], outline=(190, 220, 255))

    def footer(self, img, y, show_phone=True, show_slogan=True):
        """OXIRGI slayd uchun: kichik telefon + slogan(yurak bilan). Manzil va TG username YO'Q."""
        d = ImageDraw.Draw(img)
        if show_phone and self.b.get("phone"):
            self.text(img, self.b["phone"], quick(34, 500), y, fill=(190, 208, 235)); y += 52
        if show_slogan and self.b.get("slogan"):
            t = self.b["slogan"]; f = quick(38, 700); w, h = tsize(d, t, f)
            hs = 34; total = w + 22 + hs; x0 = (self.W - total) // 2
            d.text((x0, y), t, font=f, fill="white")
            self.heart(d, x0 + w + 22 + hs / 2, y + 24, hs / 2 * 1.0 * 2 / 2)
        return y + 60

    def save(self, img, path):
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        img.convert("RGB").save(path); return path
