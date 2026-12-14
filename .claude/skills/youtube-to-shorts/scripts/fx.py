#!/usr/bin/env python3
"""Effects engine for vertical Shorts (1080x1920). Applies timed effects to a clean (caption-free)
vertical clip, mixes synthesized sound effects, and reports when the hook/captions should hide.

usage: fx.py IN.mp4 OUT.mp4 --spec effects.json [--sidecar hide.json]
effects.json: {"accent": "#FFE100", "effects": [{"type": "snap_zoom", "t": 3.2, "dur": 1.6, ...}, ...]}
  t   = start, in seconds of THIS clip;  dur = length in seconds. All other times are local to the effect.
render.py builds this file from clips.json (where you may give "at" in source seconds instead of "t").

Effect types and parameters: see EFFECTS.md next to SKILL.md (or `fx.py --list`).
Person cut-outs use Robust Video Matting (GitHub release, downloaded by setup.sh) via onnxruntime.
"""
import argparse, json, math, os, random, subprocess, sys, tempfile, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance, ImageOps, ImageChops

W, H = 1080, 1920
CACHE = os.environ.get("YTS_CACHE", os.path.expanduser("~/.cache/yt-shorts"))
RVM = os.path.join(CACHE, "rvm_mobilenetv3_fp32.onnx")

# ------------------------------------------------------------------ fonts
FONT_FILES = {"display": ["Anton-Regular.ttf"], "condensed": ["BarlowCondensed-ExtraBold.ttf"],
              "bold": ["Lato-Black.ttf"], "semibold": ["Lato-Bold.ttf"], "ui": ["Inter.ttf"],
              "serif": ["PlayfairDisplay.ttf"], "serif2": ["InstrumentSerif-Regular.ttf"]}
FC = {"display": "Anton:style=Regular", "condensed": "DejaVu Sans:style=Bold", "bold": "Lato:style=Black",
      "semibold": "Lato:style=Bold", "ui": "DejaVu Sans", "serif": "DejaVu Serif:style=Bold", "serif2": "DejaVu Serif"}
_fonts = {}
def font(kind, size, weight=None):
    k = (kind, size, weight)
    if k in _fonts: return _fonts[k]
    path = next((os.path.join(CACHE, "fonts", f) for f in FONT_FILES.get(kind, []) if os.path.exists(os.path.join(CACHE, "fonts", f))), None)
    if not path:
        try: path = subprocess.run(["fc-match", "-f", "%{file}", FC.get(kind, "DejaVu Sans:style=Bold")], capture_output=True, text=True).stdout.strip() or None
        except Exception: path = None
    f = ImageFont.truetype(path, size) if path else ImageFont.load_default(size)
    if weight:
        try:
            axes = f.get_variation_axes(); vals = []
            for a in axes:
                nm = a.get("name", b""); nm = nm.decode() if isinstance(nm, bytes) else str(nm)
                vals.append(weight if "eight" in nm else (size if "ptical" in nm and a["minimum"] <= size <= a["maximum"] else a.get("default", a["minimum"])))
            f.set_variation_by_axes(vals)
        except Exception: pass
    _fonts[k] = f; return f

# ------------------------------------------------------------------ easing / helpers
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ei(x): x = cl(x); return x ** 3
def eio(x): x = cl(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def eback(x, s=1.7): x = cl(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2
def lerp(a, b, t): return a + (b - a) * t
def env(u, dur, a=.3, r=.3): return min(eo(u / a) if a > 0 else 1, eo((dur - u) / r) if r > 0 else 1)
def hexrgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def affine(img, s=1.0, cx=W / 2, cy=H / 2, tx=0.0, ty=0.0, rot=0.0, fill=(0, 0, 0)):
    """Scale by s and rotate by rot (deg) about (cx,cy), then move by (tx,ty)."""
    if abs(s - 1) < 1e-4 and abs(tx) < .01 and abs(ty) < .01 and abs(rot) < 1e-3: return img
    r = math.radians(rot); c, si = math.cos(r), math.sin(r); ox, oy = cx + tx, cy + ty
    data = (c / s, si / s, cx - (c * ox + si * oy) / s, -si / s, c / s, cy - (-si * ox + c * oy) / s)
    return img.transform(img.size, Image.AFFINE, data, resample=Image.BILINEAR, fillcolor=fill)

def fast_blur(img, r, k=4):
    w, h = img.size; sm = img.resize((max(1, w // k), max(1, h // k)), Image.BILINEAR)
    return sm.filter(ImageFilter.GaussianBlur(max(.5, r / k))).resize((w, h), Image.BILINEAR)

def darken(img, a): return Image.blend(img, Image.new(img.mode, img.size, 0), a) if a > 0 else img

def rmask(w, h, r, ss=2):
    m = Image.new("L", (w * ss, h * ss), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], r * ss, fill=255)
    return m.resize((w, h), Image.LANCZOS)

def comp(base, layer, x, y, opacity=1.0):
    """alpha-composite RGBA layer onto RGBA base at (x,y); clips at edges."""
    x, y = int(round(x)), int(round(y)); lw, lh = layer.size
    x0, y0, x1, y1 = max(0, x), max(0, y), min(base.width, x + lw), min(base.height, y + lh)
    if x1 <= x0 or y1 <= y0: return base
    crop = layer.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    if opacity < .999:
        a = crop.getchannel("A").point(lambda v: int(v * opacity)); crop = crop.copy(); crop.putalpha(a)
    base.alpha_composite(crop, (x0, y0)); return base

def shadow_layer(mask, blur=24, alpha=.45, pad=60):
    w, h = mask.size; L = Image.new("L", (w + 2 * pad, h + 2 * pad), 0); L.paste(mask, (pad, pad))
    L = L.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * alpha))
    s = Image.new("RGBA", L.size, (0, 0, 0, 0)); s.putalpha(L); return s

def text_size(txt, f):
    b = f.getbbox(txt); return b[2] - b[0], b[3] - b[1]

def fit_font(kind, txt, max_w, start, minimum=24, weight=None):
    s = start
    while s > minimum and text_size(txt, font(kind, s, weight))[0] > max_w: s -= 4
    return font(kind, s, weight)

def wrap(txt, f, max_w):
    words, lines, cur = txt.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_size(t, f)[0] <= max_w or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text_layer(txt, f, fill=(255, 255, 255), stroke=0, stroke_fill=(0, 0, 0), shadow=0, spacing=8, align="center", max_w=None):
    lines = wrap(txt, f, max_w) if max_w else txt.split("\n")
    asc, desc = f.getmetrics(); lh = asc + desc + spacing
    ws = [text_size(l, f)[0] for l in lines]; w = max(ws) + 2 * stroke + 4; h = lh * len(lines) + 2 * stroke
    pad = shadow * 2 + 6; L = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i, l in enumerate(lines):
        x = pad + stroke + (0 if align == "left" else (w - 2 * stroke - ws[i]) // (2 if align == "center" else 1))
        d.text((x, pad + stroke + i * lh), l, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    if shadow:
        sh = Image.new("RGBA", L.size, (0, 0, 0, 0)); sa = L.getchannel("A").filter(ImageFilter.GaussianBlur(shadow)).point(lambda v: int(v * .75))
        sh.putalpha(sa); out = Image.new("RGBA", L.size, (0, 0, 0, 0)); out.alpha_composite(sh, (0, shadow // 2 + 2)); out.alpha_composite(L); L = out
    return L

def as_np(img): return np.asarray(img, dtype=np.float32)
def from_np(a): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def mix(a_img, b_img, m):
    """per-pixel mix: result = a*(1-m) + b*m ; m float HxW in 0..1"""
    a, b = as_np(a_img), as_np(b_img); return from_np(a + (b - a) * m[..., None])

def perspective_coeffs(dst, src):
    """PIL PERSPECTIVE data mapping output(dst quad) -> input(src quad)."""
    A, B = [], []
    for (x, y), (X, Y) in zip(dst, src):
        A += [[x, y, 1, 0, 0, 0, -X * x, -X * y], [0, 0, 0, x, y, 1, -Y * x, -Y * y]]; B += [X, Y]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

# ------------------------------------------------------------------ matting
class Matter:
    """Robust Video Matting (recurrent). Call sequentially on consecutive frames."""
    def __init__(self):
        import onnxruntime as ort
        o = ort.SessionOptions(); o.intra_op_num_threads = int(os.environ.get("YTS_FX_THREADS") or os.cpu_count() or 2)  # YTS_FX_THREADS: benchmark knob (unset = all cores, the kit default)
        self.s = ort.InferenceSession(RVM, o, providers=["CPUExecutionProvider"]); self.reset(); self.last_t = None
    def reset(self): self.rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
    def __call__(self, img, iters=1):
        small = np.asarray(img.resize((540, 960), Image.BILINEAR), np.float32).transpose(2, 0, 1)[None] / 255.
        for _ in range(iters):
            out = self.s.run(None, {"src": small, "r1i": self.rec[0], "r2i": self.rec[1], "r3i": self.rec[2], "r4i": self.rec[3],
                                    "downsample_ratio": np.array([0.4], np.float32)})
            self.rec = out[2:]
        pha = Image.fromarray((out[1][0, 0] * 255).clip(0, 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)
        return pha  # L image

def still_matte(matter, img):
    matter.reset(); m = matter(img, iters=6); matter.reset(); return m

def subject_info(m):
    """Rough head/face geometry from a matte (L image)."""
    a = np.asarray(m) > 127; rows = np.where(a.any(1))[0]
    if len(rows) < 50: return dict(top=300, neck=650, fx=540, fy=480, hh=350, cx=540, x0=200, x1=880)
    top = int(rows[0]); widths = a.sum(1)
    seg = widths[top:top + 700].astype(float)
    k = np.convolve(seg, np.ones(15) / 15, mode="same")
    neck = top + 260 + int(np.argmin(k[260:640])) if len(k) > 640 else top + 420
    hh = int(np.clip(neck - top, 320, 620)); neck = top + hh; cols = np.where(a[top:neck].any(0))[0]
    fx = int(np.mean(np.where(a[top:neck])[1])) if cols.size else 540
    allc = np.where(a.any(0))[0]
    return dict(top=top, neck=neck, fx=fx, fy=int(top + .55 * hh), hh=hh, cx=int(allc.mean()), x0=int(allc[0]), x1=int(allc[-1]))

# ------------------------------------------------------------------ media
class Media:
    """Image or video as a frame source, cover-fitted to size. Video loops."""
    def __init__(self, path, size, fps, start=0.0):
        self.size, self.fps, self.start, self.path = size, fps, start, path; self.p = None; self.cur = None
        ext = os.path.splitext(path)[1].lower()
        self.still = ImageOps.fit(Image.open(path).convert("RGB"), size, Image.LANCZOS) if ext in (".jpg", ".jpeg", ".png", ".webp") else None
    def _open(self):
        w, h = self.size
        self.p = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{self.start:.3f}", "-i", self.path, "-an", "-vf",
                                   f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps={self.fps}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                  stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    def next(self):
        if self.still is not None: return self.still
        if self.p is None: self._open()
        w, h = self.size; b = self.p.stdout.read(w * h * 3)
        if len(b) < w * h * 3:
            self.p = None; self._open(); b = self.p.stdout.read(w * h * 3)
            if len(b) < w * h * 3: return self.cur or Image.new("RGB", self.size)
        self.cur = Image.frombytes("RGB", (w, h), b); return self.cur

# ------------------------------------------------------------------ effects
class Effect:
    matte = False      # needs per-frame person matte
    hide_hook = False  # hide the top hook box while active
    hide_caps = False  # hide burned captions while active
    def __init__(self, spec, ctx):
        self.s, self.ctx = spec, ctx; self.t, self.dur = float(spec["t"]), float(spec["dur"])
        self.accent = hexrgb(spec.get("accent", ctx["accent"]))
        self.hide_hook = spec.get("hide_hook", self.hide_hook); self.hide_caps = spec.get("hide_caps", self.hide_caps)
        self.state = {}
    def get(self, k, d=None): return self.s.get(k, d)
    def sfx(self): return []        # [(local_time, kind)]
    def media(self, size, key="media"):
        if key not in self.state:
            m = self.get(key)
            if not m: raise SystemExit(f"{self.s['type']} needs '{key}': an image or video path")
            self.state[key] = Media(m, size, self.ctx["fps"], float(self.get(key + "_start", 0)))
        return self.state[key]
    def info(self, frame):
        if "info" not in self.state:
            c = self.get("center")
            if c: self.state["info"] = dict(fx=c[0], fy=c[1], top=c[1] - 200, neck=c[1] + 160, hh=360, cx=c[0], x0=c[0] - 300, x1=c[0] + 300)
            elif self.ctx.get("matter"): self.state["info"] = subject_info(still_matte(self.ctx["matter"], frame))
            else: self.state["info"] = dict(fx=540, fy=640, top=420, neck=800, hh=380, cx=540, x0=240, x1=840)
        return self.state["info"]
    def apply(self, frame, u, m): return frame

# 1 ---- Snap Zoom: punch-ins that land on words
class SnapZoom(Effect):
    def sfx(self): return [(max(0, h - .05), "whoosh_short") for h in self.get("hits", [0.0])] if self.get("sfx", True) else []
    def scale(self, u):
        hits = self.get("hits", [0.0]); z = self.get("zoom", 1.28)
        scales = self.get("scales") or [1 + (z - 1) * (1 + .45 * i) for i in range(len(hits))]
        val, prev = 1.0, 1.0
        for h, sc in zip(hits, scales):
            if u >= h: val = prev + (sc - prev) * eo((u - h) / .12); prev = sc
        rel = self.get("release", .3)
        if rel and u > self.dur - rel: val = 1 + (val - 1) * (1 - eio((u - (self.dur - rel)) / rel))
        return val
    def apply(self, frame, u, m):
        i = self.info(frame); s = self.scale(u); sh = 0
        for h in self.get("hits", [0.0]):
            if 0 <= u - h < .4: sh += 7 * math.exp(-(u - h) * 14) * math.sin((u - h) * 70)
        return affine(frame, s, i["fx"], i["fy"], tx=sh, rot=sh * .08)

# 2 ---- Digital Zoom: slow push-in
class DigitalZoom(Effect):
    def apply(self, frame, u, m):
        i = self.info(frame); z = self.get("zoom", 1.18); rel = self.get("release", .4)
        s = 1 + (z - 1) * eio(u / max(.1, self.dur - rel))
        if rel and u > self.dur - rel: s = 1 + (z - 1) * (1 - eio((u - (self.dur - rel)) / rel))
        return affine(frame, s, i["fx"], i["fy"])

# 3 ---- Zoom Through Cut: rush into the frame, burst out on the next shot
class ZoomThrough(Effect):
    def sfx(self): return [(max(0, self.get("cut", self.dur / 2) - .3), "whoosh")] if self.get("sfx", True) else []
    def apply(self, frame, u, m):
        i = self.info(frame); c = self.get("cut", self.dur / 2); mz = self.get("zoom", 3.0)
        if u < c: q = ei(u / c); s = 1 + (mz - 1) * q
        else: q = 1 - eo((u - c) / (self.dur - c)); s = 1 + (mz * .7 - 1) * q
        if q < .02: return frame
        acc = np.zeros((H, W, 3), np.float32); n = 4
        for k in range(n): acc += as_np(affine(frame, s * (1 + .035 * k * q), i["fx"], i["fy"]))
        out = acc / n; fl = max(0, 1 - abs(u - c) / .07) * .55
        return from_np(out + (255 - out) * fl)

# 4 ---- Dolly Zoom: subject holds, world stretches
class DollyZoom(Effect):
    matte = True
    def sfx(self): return [(0, "whoosh")] if self.get("sfx", True) else []
    def apply(self, frame, u, m):
        i = self.info(frame); amt = self.get("amount", 1.5); e = eio(u / max(.1, self.dur - .35)) * eo((self.dur - u) / .35)
        if self.get("media"): bg = self.media((W, H)).next()
        else:  # cheap inpaint: fill the person area from its surroundings
            k = 3; f = as_np(frame.resize((W // k, H // k))); mm = np.asarray(m.resize((W // k, H // k)).filter(ImageFilter.MaxFilter(9)), np.float32)[..., None] / 255
            inv = 1 - mm; num = as_np(from_np(f * inv).filter(ImageFilter.GaussianBlur(22))); den = np.asarray(Image.fromarray((inv[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(22)), np.float32)[..., None] / 255
            fill = num / np.maximum(den, .03); bg = from_np(f * inv + fill * mm).resize((W, H), Image.BILINEAR)
        bg = affine(bg, 1 + (amt - 1) * e, i["fx"], i["fy"]); bg = darken(bg, .18 * e)
        subj = affine(frame, 1 - .05 * e, i["fx"], i["fy"] + 200); ms = affine(m, 1 - .05 * e, i["fx"], i["fy"] + 200, fill=0)
        return Image.composite(subj, bg, ms)

# 5 ---- Zoom Portal: an iris opens onto another view
class ZoomPortal(Effect):
    def sfx(self): return [(0, "whoosh_short"), (self.get("expand_at", .55), "whoosh")] if self.get("sfx", True) else []
    def apply(self, frame, u, m):
        cx, cy = self.get("center", [540, 1060]); ea = self.get("expand_at", .55); R = 1250
        r = 230 * eback(u / .35, 1.2)
        if u > ea: r = lerp(230, R, eio((u - ea) / .55))
        if self.get("close", True) and u > self.dur - .45: r = r * (1 - eio((u - (self.dur - .45)) / .45))
        if r < 2: return frame
        med = self.media((W, H)).next(); med = affine(med, 1 + .25 * (1 - cl((u - ea) / .7)), cx, cy)
        mk = Image.new("L", (W // 2, H // 2), 0); ImageDraw.Draw(mk).ellipse([(cx - r) / 2, (cy - r) / 2, (cx + r) / 2, (cy + r) / 2], fill=255)
        out = Image.composite(med, frame, mk.resize((W, H), Image.BILINEAR)).convert("RGBA")
        if r < R * .95:
            ring = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ring)
            for k, a in ((26, 40), (16, 70), (8, 140)): d.ellipse([cx - r - k / 2, cy - r - k / 2, cx + r + k / 2, cy + r + k / 2], outline=self.accent + (a,), width=k)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 255, 255, 235), width=6); out.alpha_composite(ring)
        return out.convert("RGB")

# 6 ---- Green Screen: swap the background behind the speaker
class GreenScreen(Effect):
    matte = True
    def apply(self, frame, u, m):
        e = env(u, self.dur, .3, .3); bg = self.media((W, H)).next()
        if self.get("bg_blur", 0): bg = fast_blur(bg, self.get("bg_blur"))
        bg = darken(bg, self.get("dim", .12)); bg = Image.blend(frame, bg, e)
        return Image.composite(frame, bg, m)

# 7 ---- B-roll Overlay: floating window with supporting footage
class BRoll(Effect):
    hide_hook = True
    def sfx(self): return [(0, "whoosh_short")] if self.get("sfx", True) else []
    def apply(self, frame, u, m):
        x, y, w, h = self.get("box", [80, 250, 920, 518]); r = 40
        if "card" not in self.state:
            self.state["mask"] = rmask(w, h, r); self.state["sh"] = shadow_layer(self.state["mask"], 28, .5)
        e_in = eback(u / .45); e_out = eo((self.dur - u) / .3); e = min(e_in, e_out)
        if e <= .01: return frame
        card = self.media((w, h)).next().convert("RGBA"); card.putalpha(self.state["mask"])
        d = ImageDraw.Draw(card); d.rounded_rectangle([1, 1, w - 2, h - 2], r, outline=(255, 255, 255, 235), width=5)
        s = .86 + .14 * e; cw, ch = int(w * s), int(h * s); card = card.resize((cw, ch), Image.BILINEAR)
        out = frame.convert("RGBA"); ox, oy = x + (w - cw) / 2, y + (h - ch) / 2 - 70 * (1 - e)
        comp(out, self.state["sh"].resize((int(self.state["sh"].width * s), int(self.state["sh"].height * s))), ox - 60 * s, oy - 60 * s + 22, min(1, e))
        comp(out, card, ox, oy, min(1, e))
        if self.get("label"):
            f = font("condensed", 44); tl = text_size(self.get("label").upper(), f)
            chip = Image.new("RGBA", (tl[0] + 44, 70), (0, 0, 0, 0)); ImageDraw.Draw(chip).rounded_rectangle([0, 0, tl[0] + 43, 69], 35, fill=self.accent + (255,))
            ImageDraw.Draw(chip).text((22, 8), self.get("label").upper(), font=f, fill=(20, 20, 20)); comp(out, chip, ox + 30, oy + ch - 35, min(1, e))
        return out.convert("RGB")

# 8 ---- Phone Mockup: the clip (or media) inside a tilting phone
class PhoneMockup(Effect):
    hide_hook = True
    def sfx(self): return [(0, "whoosh")] if self.get("sfx", True) else []
    def phone(self, screen):
        pw, ph, bz = 600, 1240, 18
        if "body" not in self.state:
            body = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(body)
            d.rounded_rectangle([0, 0, pw - 1, ph - 1], 92, fill=(18, 18, 20, 255), outline=(120, 124, 130, 255), width=4)
            self.state["body"] = body; self.state["smask"] = rmask(pw - 2 * bz, ph - 2 * bz, 74)
        p = self.state["body"].copy(); sc = ImageOps.fit(screen, (pw - 2 * bz, ph - 2 * bz)).convert("RGBA"); sc.putalpha(self.state["smask"])
        p.alpha_composite(sc, (bz, bz)); d = ImageDraw.Draw(p); d.rounded_rectangle([pw / 2 - 85, bz + 22, pw / 2 + 85, bz + 70], 24, fill=(0, 0, 0, 255))
        g = Image.new("L", (pw, ph), 0); ImageDraw.Draw(g).polygon([(0, 0), (pw * .55, 0), (0, ph * .45)], fill=40); g = g.filter(ImageFilter.GaussianBlur(30))
        p.alpha_composite(Image.merge("RGBA", (Image.new("L", (pw, ph), 255),) * 3 + (ImageChops.multiply(g, p.getchannel("A")),)))
        return p
    def apply(self, frame, u, m):
        e_in = eback(u / .55, 1.3); e_out = eo((self.dur - u) / .35); e = min(e_in, e_out)
        bg = darken(fast_blur(frame, 28), .5 * min(1, e * 1.4)); bg = Image.blend(frame, bg, cl(e * 1.5)).convert("RGBA")
        screen = self.media((564, 1204)).next() if self.get("media") else frame
        p = self.phone(screen); pw, ph = p.size
        th = math.radians(self.get("tilt", 16) * math.sin(2 * math.pi * .32 * u + .6)); cx, cy = 540, 1040 + 900 * (1 - e)
        hw = pw / 2 * math.cos(th) * .92; lh, rh = ph / 2 * (1 + .12 * math.sin(th)), ph / 2 * (1 - .12 * math.sin(th))
        dst = [(cx - hw, cy - lh), (cx + hw, cy - rh), (cx + hw, cy + rh), (cx - hw, cy + lh)]
        big = p.transform((W, H), Image.PERSPECTIVE, perspective_coeffs(dst, [(0, 0), (pw, 0), (pw, ph), (0, ph)]), Image.BILINEAR)
        sh = Image.new("L", (W, H), 0); ImageDraw.Draw(sh).ellipse([cx - 260, cy + max(lh, rh) - 30, cx + 260, cy + max(lh, rh) + 50], fill=150)
        bg.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 0),) * 3 + (sh.filter(ImageFilter.GaussianBlur(30)),)))
        bg.alpha_composite(big)
        if self.get("title"):
            tl = text_layer(self.get("title").upper(), fit_font("display", self.get("title").upper(), 900, 96), shadow=10)
            comp(bg, tl, 540 - tl.width / 2, 210 - 40 * (1 - e), cl(e))
        return bg.convert("RGB")

# 9 ---- Orbit: cards circling the speaker, passing behind and in front
class Orbit(Effect):
    matte = True
    def sfx(self): return [(0, "whoosh")] if self.get("sfx", True) else []
    def cards(self):
        if "cards" in self.state: return self.state["cards"]
        out = []
        for it in self.get("items", [])[:6]:
            cw, ch = 360, 200; c = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
            if isinstance(it, str) and os.path.exists(it):
                img = ImageOps.fit(Image.open(it).convert("RGB"), (cw, ch)).convert("RGBA"); img.putalpha(rmask(cw, ch, 28)); c = img; d = ImageDraw.Draw(c)
                d.rounded_rectangle([1, 1, cw - 2, ch - 2], 28, outline=(255, 255, 255, 230), width=4)
            else:
                d.rounded_rectangle([0, 0, cw - 1, ch - 1], 28, fill=(22, 28, 34, 235), outline=self.accent + (255,), width=4)
                f = fit_font("condensed", str(it).upper(), cw - 40, 64); tl = text_layer(str(it).upper(), f, max_w=cw - 30)
                if tl.height > ch - 10: tl = text_layer(str(it).upper(), font("condensed", 42), max_w=cw - 30)
                c.alpha_composite(tl, (int((cw - tl.width) / 2), int((ch - tl.height) / 2)))
            out.append(c)
        self.state["cards"] = out; return out
    def apply(self, frame, u, m):
        i = self.info(frame); cards = self.cards(); n = len(cards) or 1; e = env(u, self.dur, .6, .35)
        cx, cy = self.get("orbit_center", [540, i["neck"] + int(i["hh"] * .75)]); rx, ry = self.get("rx", 470) * e, self.get("ry", 150) * e
        base = darken(frame, .15 * e).convert("RGBA"); front = Image.new("RGBA", (W, H), (0, 0, 0, 0)); back = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for k, c in enumerate(cards):
            th = 2 * math.pi * (k / n + self.get("speed", .2) * u); x, y = cx + rx * math.cos(th), cy + ry * math.sin(th); dep = (math.sin(th) + 1) / 2
            sc = .75 + .45 * dep; cc = c.resize((int(c.width * sc), int(c.height * sc)), Image.BILINEAR)
            comp(front if math.sin(th) > 0 else back, cc, x - cc.width / 2, y - cc.height / 2, cl(e * (.55 + .45 * dep)))
        base.alpha_composite(back); person = frame.convert("RGBA"); person.putalpha(m); base.alpha_composite(person); base.alpha_composite(front)
        return base.convert("RGB")

# 10 ---- Frame Escape: the shot shrinks to a card and the speaker's head pops out of it
class FrameEscape(Effect):
    matte = True
    def sfx(self): return [(0, "pop")] if self.get("sfx", True) else []
    def apply(self, frame, u, m):
        i = self.info(frame); e = env(u, self.dur, .4, .35); sc = 1 - (1 - self.get("scale", .82)) * e; ty = 70 * e
        bg = darken(fast_blur(frame, 40), .55).convert("RGBA")
        if self.get("bg_media"): bg = darken(self.media((W, H), "bg_media").next(), .3).convert("RGBA")
        f2 = affine(frame, sc, 540, 960, ty=ty); m2 = affine(m, sc, 540, 960, ty=ty, fill=0)
        top_full = 960 + ty - 960 * sc; head_cut = 960 + ty + (i["top"] + self.get("cut", .88) * i["hh"] - 960) * sc
        x0, x1 = lerp(540 - 540 * sc, 100, e), lerp(540 + 540 * sc, 980, e); y0 = lerp(top_full, head_cut, e); y1 = min(H - 140 * e, 960 + ty + 960 * sc)
        cw, ch = int(x1 - x0), int(y1 - y0); r = int(30 * e)
        card = f2.crop((int(x0), int(y0), int(x0) + cw, int(y0) + ch)).convert("RGBA"); card.putalpha(rmask(cw, ch, max(1, r)))
        comp(bg, shadow_layer(rmask(cw, ch, max(1, r)), 30, .6 * e), x0 - 60, y0 - 60 + 24); comp(bg, card, x0, y0)
        bd = ImageDraw.Draw(bg); bw = int(9 * e)
        if bw: bd.rounded_rectangle([x0 - bw / 2, y0 - bw / 2, x0 + cw + bw / 2, y0 + ch + bw / 2], r + bw // 2, outline=(255, 255, 255, 255), width=bw)
        person = f2.convert("RGBA"); person.putalpha(m2)  # whole person on top: identical inside the card, breaks out past its edges
        out_card = Image.new("L", (W, H), 255); ImageDraw.Draw(out_card).rectangle([x0, y0, x0 + cw, y0 + ch], fill=0)
        sh = shadow_layer(ImageChops.multiply(m2, out_card), 16, .45 * e, pad=0); bg.alpha_composite(sh, (12, 18)); bg.alpha_composite(person)
        if self.get("label"):
            tl = text_layer(self.get("label").upper(), fit_font("display", self.get("label").upper(), 860, 92), fill=self.accent, shadow=10)
            comp(bg, tl, 540 - tl.width / 2, y1 + 8, cl(e)) if y1 + tl.height < H - 20 else None
        return bg.convert("RGB")

# 11 ---- Frame Break: the framed shot shatters and the speaker bursts through
class FrameBreak(Effect):
    matte = True
    def sfx(self): return [(self.get("break_at", .45), "glass")] if self.get("sfx", True) else []
    def setup_shards(self, card_img, x0, y0, cw, ch, ip):
        rnd = random.Random(7); shards = []; angs = sorted(rnd.uniform(0, 2 * math.pi) for _ in range(13)); rings = [0, 150, 380, 2400]
        cm = Image.new("L", (W, H), 0); cm.paste(rmask(cw, ch, 30), (int(x0), int(y0)))
        full = Image.new("RGBA", (W, H), (0, 0, 0, 0)); full.paste(card_img, (int(x0), int(y0)))
        for ri in range(3):
            for k in range(len(angs)):
                a0, a1 = angs[k], angs[(k + 1) % len(angs)] + (2 * math.pi if k == len(angs) - 1 else 0)
                r0, r1 = rings[ri] * rnd.uniform(.85, 1.15), rings[ri + 1] * rnd.uniform(.85, 1.15)
                poly = [(ip[0] + r0 * math.cos(a0), ip[1] + r0 * math.sin(a0)), (ip[0] + r1 * math.cos(a0), ip[1] + r1 * math.sin(a0)),
                        (ip[0] + r1 * math.cos(a1), ip[1] + r1 * math.sin(a1)), (ip[0] + r0 * math.cos(a1), ip[1] + r0 * math.sin(a1))]
                pm = Image.new("L", (W, H), 0); ImageDraw.Draw(pm).polygon(poly, fill=255); pm = ImageChops.multiply(pm, cm); bb = pm.getbbox()
                if not bb: continue
                piece = full.crop(bb); piece.putalpha(ImageChops.multiply(piece.getchannel("A"), pm.crop(bb)))
                ImageDraw.Draw(piece).polygon([(x - bb[0], y - bb[1]) for x, y in poly], outline=(255, 255, 255, 200), width=3)
                mid = (a0 + a1) / 2; sp = rnd.uniform(500, 1100) * (1 + .5 * ri)
                shards.append(dict(img=piece, c=((bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2), v=(math.cos(mid) * sp, math.sin(mid) * sp - 250), w=rnd.uniform(-260, 260)))
        self.state["shards"] = shards
    def apply(self, frame, u, m):
        ba = self.get("break_at", .45); e_in = eo(u / .3); sc = 1 - .12 * e_in; out_e = eo((self.dur - u) / .35)
        bg = Image.new("RGB", (W, H), (10, 12, 16)); glow = Image.new("L", (W // 4, H // 4), 0)
        ImageDraw.Draw(glow).ellipse([W / 8 - 140, H / 8 - 200, W / 8 + 140, H / 8 + 60], fill=170)
        bg = Image.composite(Image.new("RGB", (W, H), tuple(int(c * .55) for c in self.accent)), bg, glow.filter(ImageFilter.GaussianBlur(40)).resize((W, H)).point(lambda v: int(v * .6))).convert("RGBA")
        f2 = affine(frame, sc, 540, 960); x0, y0, cw, ch = 540 - 540 * sc + 30 * e_in, 960 - 960 * sc + 40 * e_in, int(1080 * sc - 60 * e_in), int(1920 * sc - 80 * e_in)
        if u < ba:
            card = f2.crop((int(x0), int(y0), int(x0) + cw, int(y0) + ch)).convert("RGBA"); card.putalpha(rmask(cw, ch, max(1, int(30 * e_in))))
            comp(bg, card, x0, y0); bw = int(9 * e_in)
            if bw: ImageDraw.Draw(bg).rounded_rectangle([x0, y0, x0 + cw, y0 + ch], 30, outline=(255, 255, 255, 255), width=bw)
            self.state["last"] = (card, x0, y0, cw, ch)
            return bg.convert("RGB")
        if "shards" not in self.state:
            card, x0_, y0_, cw_, ch_ = self.state.get("last", (f2.convert("RGBA"), 0, 0, W, H)); i = self.info(frame)
            self.setup_shards(card, x0_, y0_, cw_, ch_, (i["fx"], i["fy"] + 120))
        tau = u - ba
        for s in self.state["shards"]:
            x = s["c"][0] + s["v"][0] * tau; y = s["c"][1] + s["v"][1] * tau + .5 * 2200 * tau * tau
            im = s["img"].rotate(s["w"] * tau, expand=True, resample=Image.BILINEAR); comp(bg, im, x - im.width / 2, y - im.height / 2, cl(1 - tau / .9))
        if tau < .08: ImageDraw.Draw(bg).rectangle([0, 0, W, H], fill=(255, 255, 255, int(120 * (1 - tau / .08))))
        ps = lerp(.88, 1.0, eback(tau / .3)); person = affine(frame, ps, 540, 960).convert("RGBA"); person.putalpha(affine(m, ps, 540, 960, fill=0)); bg.alpha_composite(person)
        res = bg.convert("RGB")
        return Image.blend(frame, res, out_e) if out_e < 1 else res

# 12 ---- Studio Reveal: a light sweep turns the room into a lit studio set
class StudioReveal(Effect):
    matte = True
    def sfx(self): return [(self.get("reveal_at", .2), "whoosh")] if self.get("sfx", True) else []
    def backdrop(self, i):
        if "bd" in self.state: return self.state["bd"]
        a = self.accent; top = np.array(hexrgb(self.get("bg_top", "#0B0E1A")), np.float32); bot = np.array(hexrgb(self.get("bg_bottom", "#2B1446")), np.float32)
        y = np.linspace(0, 1, H)[:, None, None]; base = top * (1 - y) + bot * y
        img = np.broadcast_to(base, (H, W, 3)).copy(); xx, yy = np.meshgrid(np.arange(W), np.arange(H))
        g = np.exp(-(((xx - i["fx"]) / 430) ** 2 + ((yy - (i["fy"] + 160)) / 560) ** 2)); img += np.array(hexrgb(self.get("key", "#FFC89A")), np.float32)[None, None] * .42 * g[..., None]
        fl = np.exp(-(((xx - 540) / 520) ** 2 + ((yy - 1820) / 120) ** 2)); img += 90 * fl[..., None]
        self.state["bd"] = from_np(img); return self.state["bd"]
    def apply(self, frame, u, m):
        i = self.info(frame); ra = self.get("reveal_at", .2); bd = self.backdrop(i).convert("RGBA")
        beams = Image.new("L", (W // 4, H // 4), 0); d = ImageDraw.Draw(beams)
        for k, base_x in enumerate((70, 135, 200)):
            sw = 18 * math.sin(u * 1.3 + k * 2); d.polygon([(base_x, -10), (base_x - 55 + sw, H // 4), (base_x + 55 + sw, H // 4)], fill=46)
        beams = beams.filter(ImageFilter.GaussianBlur(10)).resize((W, H)); bd.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 255),) * 3 + (beams,)))
        studio = bd.convert("RGB"); xw = lerp(-200, W + 200, eio((u - ra) / .65)); out_e = eo((self.dur - u) / .4)
        wipe = Image.new("L", (W // 8, H // 8), 0); ImageDraw.Draw(wipe).rectangle([0, 0, max(0, xw / 8), H], fill=255); wipe = wipe.filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BILINEAR)
        bg = Image.composite(studio, frame, wipe)
        lit = ImageEnhance.Contrast(ImageEnhance.Brightness(frame).enhance(1.05)).enhance(1.08)
        mh = m.resize((W // 2, H // 2)); edge = ImageChops.subtract(mh, mh.filter(ImageFilter.MinFilter(5))).filter(ImageFilter.GaussianBlur(2)).resize((W, H), Image.BILINEAR); rim = Image.new("RGB", (W, H), self.accent)
        lit = Image.composite(rim, lit, ImageChops.multiply(edge, wipe).point(lambda v: int(v * .7)))
        res = Image.composite(lit, bg, m)
        bar = Image.new("L", (W // 8, H // 8), 0); ImageDraw.Draw(bar).rectangle([(xw - 26) / 8, 0, (xw + 26) / 8, H], fill=200); bar = bar.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)
        res = Image.composite(Image.new("RGB", (W, H), (255, 250, 230)), res, bar)
        return Image.blend(frame, res, out_e) if out_e < 1 else res

# 13 ---- Paper Cutout: speaker becomes a sticker on paper, stop-motion jitter
class PaperCutout(Effect):
    matte = True; hide_hook = True
    def sfx(self): return [(0, "pop")] if self.get("sfx", True) else []
    def paper(self):
        if "paper" in self.state: return self.state["paper"]
        rnd = np.random.default_rng(3); col = np.array(hexrgb(self.get("paper", "#EFE6D2")), np.float32)
        n = rnd.normal(0, 7, (H // 2, W // 2, 1)).astype(np.float32); img = from_np(col + n).resize((W, H), Image.BILINEAR)
        d = ImageDraw.Draw(img)
        for _ in range(260):
            x, y = rnd.uniform(0, W), rnd.uniform(0, H); a = rnd.uniform(0, 6.28); l = rnd.uniform(8, 30)
            d.line([(x, y), (x + l * math.cos(a), y + l * math.sin(a))], fill=tuple(int(v * .9) for v in col), width=1)
        self.state["paper"] = img; return img
    def letters(self, txt):
        if "letters" in self.state: return self.state["letters"]
        rnd = random.Random(5); out = []; kinds = ["display", "serif", "bold", "condensed"]; cols = [(245, 240, 225), (215, 40, 50), (25, 25, 25), self.accent, (40, 120, 140)]
        for ch in txt.upper():
            if ch == " ": out.append(None); continue
            f = font(rnd.choice(kinds), rnd.choice([100, 112, 124])); tw, th = text_size(ch, f); bgc = rnd.choice(cols)
            fg = (20, 20, 20) if sum(bgc) > 380 else (250, 248, 240); L = Image.new("RGBA", (tw + 40, th + 50), bgc + (255,))
            ImageDraw.Draw(L).text((20 - f.getbbox(ch)[0], 18 - f.getbbox(ch)[1]), ch, font=f, fill=fg)
            out.append(L.rotate(rnd.uniform(-9, 9), expand=True, resample=Image.BICUBIC))
        self.state["letters"] = out; return out
    def apply(self, frame, u, m):
        e = env(u, self.dur, .3, .3); step = int(u * 8); rnd = random.Random(step)
        rot, jx, jy = -2 + rnd.uniform(-1.2, 1.2), rnd.uniform(-6, 6), rnd.uniform(-6, 6); sc = .93 + .05 * (1 - eo(u / .3))
        k = 4; mm = m.resize((W // k, H // k)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1)).resize((W, H), Image.BILINEAR).point(lambda v: 255 if v > 110 else int(v * 2.3))
        person = ImageEnhance.Color(ImageOps.posterize(frame, 5)).enhance(1.2).convert("RGBA"); person.putalpha(m)
        sticker = Image.new("RGBA", (W, H), (255, 255, 255, 0)); sticker.putalpha(mm); sticker.alpha_composite(person)
        st = affine(sticker.convert("RGBA"), sc, 540, 1100, tx=jx, ty=jy + 40, rot=rot, fill=(0, 0, 0, 0))
        canvas = self.paper().convert("RGBA"); sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sh.putalpha(st.getchannel("A").resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR).point(lambda v: int(v * .38)))
        canvas.alpha_composite(sh, (14, 20)); canvas.alpha_composite(st)
        if self.get("title"):
            ls = self.letters(self.get("title")); x = 540 - sum(l.width * .82 if l else 40 for l in ls) / 2; y = 230
            for n, l in enumerate(ls):
                if l is None: x += 40; continue
                if u > .25 + n * .07: comp(canvas, l, x, y + (n % 2) * 18)
                x += l.width * .82
        res = canvas.convert("RGB"); return Image.blend(frame, res, e) if e < 1 else res

# 14 ---- Magazine Cover: freeze on a pose and dress it as a cover (masthead behind the head)
class MagazineCover(Effect):
    matte = False; hide_hook = True; hide_caps = True
    def sfx(self): return [(0, "shutter")] if self.get("sfx", True) else []
    def build(self, frame):
        mt = self.ctx.get("matter"); mask = still_matte(mt, frame) if mt else Image.new("L", (W, H), 0); i = subject_info(mask) if mt else dict(top=420)
        title = self.get("title", "COVER").upper(); f = fit_font("serif", title, 1000, 330, weight=900)
        mast = text_layer(title, f, fill=self.get("title_color") and hexrgb(self.get("title_color")) or (255, 255, 255), shadow=6, spacing=0)
        self.state.update(frame=frame, mask=mask, mast=mast, top=i["top"])
    def apply(self, frame, u, m):
        if "frame" not in self.state: self.build(frame)
        F = self.state["frame"]; e_out = eo((self.dur - u) / .3); z = 1 + .05 * u / self.dur
        out = F.convert("RGBA"); mast = self.state["mast"]; my = 120 - 140 * (1 - eo(u / .4))
        comp(out, mast, 540 - mast.width / 2, my)
        person = F.convert("RGBA"); person.putalpha(self.state["mask"]); out.alpha_composite(person)  # head sits in front of the masthead
        sub = self.get("issue", "ISSUE 44  ·  " + __import__("datetime").date.today().strftime("%B %Y").upper())
        comp(out, text_layer(sub, font("ui", 30, 700), shadow=4), 60, my + mast.height - 30, cl(u / .4))
        y = 1000
        for n, line in enumerate(self.get("items", [])[:4]):
            a = eo((u - .35 - .12 * n) / .3)
            if a <= 0: continue
            tl = text_layer(line.upper(), font("condensed", 58), shadow=8, align="left", max_w=520, spacing=0)
            bar = Image.new("RGBA", (10, tl.height - 20), self.accent + (255,)); comp(out, bar, 60 - 160 * (1 - a), y + 10, a); comp(out, tl, 78 - 160 * (1 - a), y, a); y += tl.height + 26
        bc = Image.new("RGBA", (210, 130), (255, 255, 255, 255)); d = ImageDraw.Draw(bc); rnd = random.Random(44); x = 14
        while x < 196: w = rnd.choice([2, 2, 3, 5]); d.rectangle([x, 12, x + w - 1, 96], fill=(0, 0, 0)); x += w + rnd.choice([2, 3, 4])
        d.text((16, 100), "4 800044 202612", font=font("ui", 20, 600), fill=(0, 0, 0)); comp(out, bc, 830, 1620, cl(u / .5))
        res = affine(out.convert("RGB"), z, 540, 900)
        fl = max(0, 1 - u / .14)
        if fl: res = Image.blend(res, Image.new("RGB", (W, H), (255, 255, 255)), fl * .85)
        return Image.blend(frame, res, e_out) if e_out < 1 else res

# 15 ---- Liquid Glass: a frosted, refracting glass panel with a short message
class LiquidGlass(Effect):
    def sfx(self): return [(0, "pop")] if self.get("sfx", True) else []
    def apply(self, frame, u, m):
        x, y, w, h = self.get("box", [70, 930, 940, 300]); r = 70; e_in = eback(u / .5, 1.4); e_out = eo((self.dur - u) / .3); e = min(e_in, e_out)
        if e <= .01: return frame
        wob = 1 + .012 * math.sin(u * 7) * (1 - cl(u / 1.5)); sc = (.9 + .1 * e) * wob; cw, ch = int(w * sc), int(h * sc)
        ox, oy = x + (w - cw) / 2, y + (h - ch) / 2 + 50 * (1 - e)
        reg = frame.crop((int(ox) - 40, int(oy) - 40, int(ox) + cw + 40, int(oy) + ch + 40)).filter(ImageFilter.GaussianBlur(20))
        reg = ImageEnhance.Brightness(ImageEnhance.Color(reg).enhance(1.35)).enhance(1.12)
        a = as_np(reg); hh_, ww_ = a.shape[:2]; yy, xx = np.mgrid[0:hh_, 0:ww_].astype(np.float32)
        dx = np.minimum(xx - 40, (ww_ - 40) - xx); dy = np.minimum(yy - 40, (hh_ - 40) - yy); dd = np.clip(np.minimum(dx, dy), 0, 60) / 60
        k = (1 - dd) ** 2 * 26; cxr, cyr = ww_ / 2, hh_ / 2
        sx = np.clip(xx + (cxr - xx) / cxr * k, 0, ww_ - 1).astype(int); sy = np.clip(yy + (cyr - yy) / cyr * k, 0, hh_ - 1).astype(int)
        glass = from_np(a[sy, sx]).crop((40, 40, 40 + cw, 40 + ch)).convert("RGBA")
        g = Image.new("L", (cw, ch)); ImageDraw.Draw(g).rectangle([0, 0, cw, ch], fill=0)
        grad = Image.linear_gradient("L").resize((cw, ch)).point(lambda v: int((255 - v) * .30)); white = Image.new("RGBA", (cw, ch), (255, 255, 255, 0)); white.putalpha(grad); glass.alpha_composite(white)
        spec = Image.new("L", (cw, ch), 0); ImageDraw.Draw(spec).ellipse([-cw * .2, -ch * .9, cw * .7, ch * .45], fill=70); spec = spec.filter(ImageFilter.GaussianBlur(30))
        sl = Image.new("RGBA", (cw, ch), (255, 255, 255, 0)); sl.putalpha(spec); glass.alpha_composite(sl)
        d = ImageDraw.Draw(glass); d.rounded_rectangle([1, 1, cw - 2, ch - 2], r, outline=(255, 255, 255, 220), width=3)
        d.rounded_rectangle([8, 8, cw - 9, ch - 9], r - 7, outline=(255, 255, 255, 70), width=1)
        d.rounded_rectangle([3, 6, cw - 4, ch - 3], r, outline=(40, 60, 80, 60), width=2)
        mask = rmask(cw, ch, r); glass.putalpha(ImageChops.multiply(glass.getchannel("A").point(lambda v: 255), mask))
        lum = float(np.asarray(glass.convert("L")).mean()); dark = lum > 150; tc = (16, 32, 42) if dark else (255, 255, 255)
        if self.get("title"):
            tl = text_layer(self.get("title"), fit_font("bold", self.get("title"), cw - 80, 92), fill=tc, shadow=0 if dark else 6)
            glass.alpha_composite(tl, (int((cw - tl.width) / 2), int(ch * (.18 if self.get("subtitle") else .5) - (0 if self.get("subtitle") else tl.height / 2))))
        if self.get("subtitle"):
            sl2 = text_layer(self.get("subtitle"), font("ui", 44, 600), fill=tc, max_w=cw - 90)
            glass.alpha_composite(sl2, (int((cw - sl2.width) / 2), int(ch * .58)))
        out = frame.convert("RGBA"); comp(out, shadow_layer(mask, 26, .4), ox - 60, oy - 60 + 26, e); comp(out, glass, ox, oy, cl(e))
        return out.convert("RGB")

# 16 ---- Headline Storm: headlines slam in, then resolve into one payoff
class HeadlineStorm(Effect):
    hide_hook = True; hide_caps = True
    def times(self):
        n = len(self.get("items", [])); gap = self.get("gap", .45); res = self.get("resolve_at", .15 + n * gap + .35)
        return [.12 + k * gap for k in range(n)], res
    def sfx(self):
        if not self.get("sfx", True): return []
        ts, res = self.times(); return [(t, "thump") for t in ts] + [(res, "pop")]
    def apply(self, frame, u, m):
        ts, res = self.times(); e = env(u, self.dur, .2, .3); out = darken(frame, .45 * e).convert("RGBA"); shake = 0
        rnd = random.Random(11); ys = [600, 860, 1120]
        if "cards" not in self.state:
            cards = []
            for k, it in enumerate(self.get("items", [])[:3]):
                f = fit_font("display", it.upper(), 760, 96); tl = text_layer(it.upper(), f, fill=(18, 18, 18), max_w=780, spacing=2)
                c = Image.new("RGBA", (tl.width + 60, tl.height + 30), (244, 241, 232, 255)); c.alpha_composite(tl, (30, 15))
                cards.append(c.rotate(rnd.uniform(-7, 7), expand=True, resample=Image.BICUBIC))
            self.state["cards"] = cards
        for k, c in enumerate(self.state["cards"]):
            t0 = ts[k]
            if u < t0: continue
            q = cl((u - t0) / .14); s = lerp(1.8, 1.0, q * q); a = q
            if 0 < u - t0 - .14 < .3: shake += 16 * math.exp(-(u - t0 - .14) * 12) * math.sin((u - t0) * 80)
            fly = 0
            if u > res: fly = ei((u - res) / .3) * (1300 if k % 2 else -1300)
            cc = c.resize((int(c.width * s), int(c.height * s)), Image.BILINEAR); comp(out, cc, 540 - cc.width / 2 + (k % 2 * 2 - 1) * 40 + fly, ys[k] - cc.height / 2, a * (1 - cl((u - res) / .3)) if u > res else a)
        if u >= res and self.get("payoff"):
            q = eback((u - res) / .35, 2.0); pt = self.get("payoff").upper(); f = fit_font("display", pt, 900, 150)
            tl = text_layer(pt, f, fill=(18, 18, 18), max_w=920, spacing=0); bar = Image.new("RGBA", (tl.width + 60, tl.height + 30), self.accent + (255,)); bar.alpha_composite(tl, (30, 15))
            bar = bar.rotate(-3, expand=True, resample=Image.BICUBIC); s = max(.05, q); bb = bar.resize((max(1, int(bar.width * s)), max(1, int(bar.height * s))), Image.BILINEAR)
            comp(out, bb, 540 - bb.width / 2, 860 - bb.height / 2)
        res_img = affine(out.convert("RGB"), 1.0, tx=shake, ty=shake * .4); return res_img

# 17 ---- Checklist: a panel whose items tick off one by one
class Checklist(Effect):
    hide_hook = True; hide_caps = True
    def sfx(self): return [(t, "tick") for t in self.ticks()] if self.get("sfx", True) else []
    def ticks(self):
        n = max(1, len(self.get("items", []))); a, b = .55, self.dur - .5; return self.get("tick_times") or [a + (b - a) * k / max(1, n - 1) * (n > 1) for k in range(n)]
    def apply(self, frame, u, m):
        items = self.get("items", [])[:4]; e = env(u, self.dur, .35, .3); x, w = 70, 940; rowh = 132; th = 160 if self.get("title") else 40; h = th + rowh * len(items) + 40; y = self.get("bottom", 1660) - h + 60 * (1 - e)
        out = frame.convert("RGBA"); panel = darken(fast_blur(frame.crop((x, int(y), x + w, int(y) + h)), 26), .55).convert("RGBA"); mk = rmask(w, h, 46); panel.putalpha(mk)
        d = ImageDraw.Draw(panel); d.rounded_rectangle([1, 1, w - 2, h - 2], 46, outline=(255, 255, 255, 110), width=3)
        if self.get("title"): panel.alpha_composite(text_layer(self.get("title").upper(), fit_font("condensed", self.get("title").upper(), w - 100, 84), fill=self.accent), (44, 26))
        for k, it in enumerate(items):
            ry = th + k * rowh + 10; tt = self.ticks()[k]; q = cl((u - tt) / .25)
            d.rounded_rectangle([48, ry + 22, 120, ry + 94], 18, outline=(255, 255, 255, 230), width=5, fill=self.accent + (int(255 * q),) if q > 0 else None)
            if q > 0:
                pts = [(64, ry + 58), (80, ry + 76), (106, ry + 40)]; seg = q * 2
                p1 = pts[1] if seg >= 1 else (lerp(pts[0][0], pts[1][0], seg), lerp(pts[0][1], pts[1][1], seg)); line = [pts[0], p1]
                if seg > 1: line.append((lerp(pts[1][0], pts[2][0], seg - 1), lerp(pts[1][1], pts[2][1], seg - 1)))
                d.line(line, fill=(18, 18, 18, 255), width=10, joint="curve")
            tl = text_layer(it, fit_font("bold", it, w - 210, 62), fill=(255, 255, 255, 255 if q > 0 else 150)); panel.alpha_composite(tl, (148, ry + 58 - tl.height // 2))
        comp(out, shadow_layer(mk, 30, .45), x - 60, y - 60 + 24, e); comp(out, panel, x, y, e); return out.convert("RGB")

# 18 ---- Checklist Pop: quick ticked pills pop in one after another
class ChecklistPop(Effect):
    hide_caps = False
    def times(self):
        n = len(self.get("items", [])); gap = self.get("gap", min(.6, (self.dur - .6) / max(1, n))); return [.15 + k * gap for k in range(n)]
    def sfx(self): return [(t, "pop") for t in self.times()] if self.get("sfx", True) else []
    def apply(self, frame, u, m):
        out = frame.convert("RGBA"); e_out = eo((self.dur - u) / .25); y0 = self.get("y", 860)
        for k, (it, t0) in enumerate(zip(self.get("items", [])[:4], self.times())):
            if u < t0: continue
            q = eback((u - t0) / .32, 2.2); f = fit_font("bold", it, 720, 62); tw, th_ = text_size(it, f); pw, ph = tw + 180, 126
            pill = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(pill); d.rounded_rectangle([0, 0, pw - 1, ph - 1], 63, fill=(255, 255, 255, 245))
            d.ellipse([20, 20, 106, 106], fill=self.accent + (255,)); c = cl((u - t0 - .1) / .2)
            if c > 0: d.line([(40, 66), (58, 84), (58 + 28 * c, 84 - 38 * c)], fill=(18, 18, 18), width=11, joint="curve")
            d.text((134, ph / 2), it, font=f, fill=(20, 20, 24), anchor="lm")
            pill = pill.rotate((-2, 1.5, -1, 2)[k], expand=True, resample=Image.BICUBIC); s = max(.05, q); pp = pill.resize((max(1, int(pill.width * s)), max(1, int(pill.height * s))), Image.BILINEAR)
            comp(out, shadow_layer(pp.getchannel("A"), 14, .35), 540 - pp.width / 2 - 60, y0 + k * 150 - pp.height / 2 - 52, e_out)
            comp(out, pp, 540 - pp.width / 2, y0 + k * 150 - pp.height / 2, e_out)
        return out.convert("RGB")

# 19 ---- Chat Takeover: the screen becomes a chat thread
class ChatTakeover(Effect):
    hide_hook = True; hide_caps = True
    def msgs(self):
        it = self.get("items", []); out = []
        for k, x in enumerate(it):
            if isinstance(x, dict): out.append((x.get("from", "them"), x["text"]))
            elif ":" in x and x.split(":")[0].strip().lower() in ("me", "them"): out.append((x.split(":")[0].strip().lower(), x.split(":", 1)[1].strip()))
            else: out.append(("them" if k % 2 == 0 else "me", x))
        return out
    def times(self):
        n = len(self.msgs()); a, b = .55, self.dur - .9; return self.get("times") or [a + (b - a) * k / max(1, n - 1) * (n > 1) for k in range(n)]
    def sfx(self): return [(t, "pop") for t in self.times()] if self.get("sfx", True) else []
    def apply(self, frame, u, m):
        e = env(u, self.dur, .35, .3); bg = darken(fast_blur(frame, 34 * e + .5), .6 * e).convert("RGBA")
        hdr_y = 250 - 60 * (1 - e); name = self.get("title", "Chat")
        av = Image.new("RGBA", (120, 120), (0, 0, 0, 0)); ImageDraw.Draw(av).ellipse([0, 0, 119, 119], fill=self.accent + (255,))
        ImageDraw.Draw(av).text((60, 62), name[:1].upper(), font=font("bold", 64), fill=(20, 20, 20), anchor="mm"); comp(bg, av, 90, hdr_y, e)
        comp(bg, text_layer(name, font("bold", 60)), 228, hdr_y + 2, e); comp(bg, text_layer("online", font("ui", 36, 500), fill=(80, 220, 120)), 230, hdr_y + 72, e)
        ImageDraw.Draw(bg).line([(70, hdr_y + 150), (1010, hdr_y + 150)], fill=(255, 255, 255, int(60 * e)), width=2)
        f = font("ui", 58, 500); y = hdr_y + 200; items = []
        for (who, txt), t0 in zip(self.msgs(), self.times()):
            if u < t0 - (.5 if who == "them" else 0): break
            lines = wrap(txt, f, 740); asc, desc = f.getmetrics(); lh = asc + desc + 6; bw = max(text_size(l, f)[0] for l in lines) + 72; bh = lh * len(lines) + 40
            items.append((who, lines, bw, bh, t0, lh))
        total = sum(b[3] + 26 for b in items); shift = max(0, y + total - 1560)
        y -= shift
        for who, lines, bw, bh, t0, lh in items:
            typing = u < t0
            if typing: bw, bh = 180, 100
            col = (44, 44, 48) if who == "them" else hexrgb(self.get("me_color", "#0A84FF")); fg = (255, 255, 255)
            b = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); d = ImageDraw.Draw(b); d.rounded_rectangle([0, 0, bw - 1, bh - 1], 46, fill=col + (255,))
            if typing:
                for k in range(3): dy = 9 * math.sin(u * 12 - k * .9); d.ellipse([40 + k * 38, 40 + dy, 64 + k * 38, 64 + dy], fill=(200, 200, 205, 255))
            else:
                for n_, l in enumerate(lines): d.text((36, 18 + n_ * lh), l, font=f, fill=fg)
            q = 1 if typing else eback((u - t0) / .25, 2.0); s = max(.05, .6 + .4 * q); bb = b.resize((max(1, int(bw * s)), max(1, int(bh * s))), Image.BILINEAR)
            x = 70 if who == "them" else 1010 - bb.width
            if y > hdr_y + 140: comp(bg, bb, x, y, e)
            y += bh + 26
        return bg.convert("RGB")

# 20 ---- Growth Curve: an animated line chart with a counting number
class GrowthCurve(Effect):
    hide_hook = True; hide_caps = True
    def sfx(self): return [(0, "whoosh_short")] if self.get("sfx", True) else []
    def apply(self, frame, u, m):
        pts = [float(v) for v in self.get("points", [1, 2])]; e = env(u, self.dur, .35, .3); x, y, w, h = 70, 480 - 50 * (1 - e), 940, 800
        out = frame.convert("RGBA"); panel = darken(fast_blur(frame.crop((x, int(y), x + w, int(y) + h)), 26), .62).convert("RGBA"); mk = rmask(w, h, 48); panel.putalpha(mk)
        d = ImageDraw.Draw(panel); d.rounded_rectangle([1, 1, w - 2, h - 2], 48, outline=(255, 255, 255, 100), width=3)
        if self.get("title"): panel.alpha_composite(text_layer(self.get("title").upper(), fit_font("condensed", self.get("title").upper(), 560, 72), align="left"), (40, 30))
        cx0, cx1, cy0, cy1 = 70, w - 60, 300, h - 130; lo, hi = min(0, min(pts)), max(pts) * 1.08 or 1
        for k in range(5): yy = cy1 - (cy1 - cy0) * k / 4; d.line([(cx0, yy), (cx1, yy)], fill=(255, 255, 255, 34), width=2)
        P = [(cx0 + (cx1 - cx0) * k / (len(pts) - 1), cy1 - (cy1 - cy0) * (v - lo) / (hi - lo)) for k, v in enumerate(pts)]
        curve = []
        for k in range(len(P) - 1):
            p0, p1, p2, p3 = P[max(0, k - 1)], P[k], P[k + 1], P[min(len(P) - 1, k + 2)]
            for s in np.linspace(0, 1, 24, endpoint=False):
                s2, s3 = s * s, s * s * s
                curve.append(tuple(.5 * ((2 * p1[i]) + (-p0[i] + p2[i]) * s + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * s2 + (-p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]) * s3) for i in (0, 1)))
        curve.append(P[-1]); pr = eio((u - .3) / max(.3, self.dur * .55)); n = max(2, int(len(curve) * pr)); seg = curve[:n]
        if pr > 0:
            area = Image.new("L", (w, h), 0); ImageDraw.Draw(area).polygon(seg + [(seg[-1][0], cy1), (seg[0][0], cy1)], fill=255)
            grad = Image.linear_gradient("L").rotate(180).resize((w, h)).point(lambda v: int(v * .45)); fill = Image.new("RGBA", (w, h), self.accent + (0,)); fill.putalpha(ImageChops.multiply(area, grad)); panel.alpha_composite(fill)
            gl = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(gl).line(seg, fill=self.accent + (160,), width=22, joint="curve"); panel.alpha_composite(gl.filter(ImageFilter.GaussianBlur(10)))
            d.line(seg, fill=self.accent + (255,), width=9, joint="curve")
            for k, p in enumerate(P):
                if p[0] <= seg[-1][0] + 1: d.ellipse([p[0] - 11, p[1] - 11, p[0] + 11, p[1] + 11], fill=(255, 255, 255, 255), outline=self.accent + (255,), width=5)
            fx_ = (seg[-1][0] - cx0) / (cx1 - cx0) * (len(pts) - 1); k = min(len(pts) - 2, int(fx_)); val = lerp(pts[k], pts[k + 1], fx_ - k)
            dec = self.get("decimals", 0 if max(pts) >= 20 else 1); vt = f"{self.get('prefix', '')}{val:,.{dec}f}{self.get('suffix', '')}"
            tl = text_layer(vt, font("display", 112), fill=self.accent); panel.alpha_composite(tl, (w - tl.width - 40, 110))
        for k, lab in enumerate(self.get("labels", [])[:len(P)]):
            tl = text_layer(str(lab), font("ui", 28, 600), fill=(220, 220, 225)); panel.alpha_composite(tl, (int(P[k][0] - tl.width / 2), cy1 + 18))
        if self.get("source"): panel.alpha_composite(text_layer("Source: " + self.get("source"), font("ui", 24, 500), fill=(170, 175, 180)), (40, h - 54))
        comp(out, shadow_layer(mk, 30, .45), x - 60, y - 60 + 24, e); comp(out, panel, x, y, e); return out.convert("RGB")

TYPES = {"snap_zoom": SnapZoom, "digital_zoom": DigitalZoom, "zoom_through_cut": ZoomThrough, "dolly_zoom": DollyZoom, "zoom_portal": ZoomPortal,
         "green_screen": GreenScreen, "broll_overlay": BRoll, "phone_mockup": PhoneMockup, "orbit": Orbit, "frame_escape": FrameEscape,
         "frame_break": FrameBreak, "studio_reveal": StudioReveal, "paper_cutout": PaperCutout, "magazine_cover": MagazineCover,
         "liquid_glass": LiquidGlass, "headline_storm": HeadlineStorm, "checklist": Checklist, "checklist_pop": ChecklistPop,
         "chat_takeover": ChatTakeover, "growth_curve": GrowthCurve}

# ------------------------------------------------------------------ sound effects (synthesized, no assets)
SR = 48000
def synth(kind):
    rnd = np.random.default_rng(1); t = lambda d: np.arange(int(SR * d)) / SR
    if kind in ("whoosh", "whoosh_short"):
        d = .55 if kind == "whoosh" else .32; n = rnd.normal(0, 1, int(SR * d)); x = np.zeros_like(n); env_ = np.sin(np.pi * t(d) / d) ** 2
        fc = np.linspace(400, 3500, len(n)); a = 0.0
        for i in range(len(n)): k = 2 * np.pi * fc[i] / SR; a = a + k / (1 + k) * (n[i] - a); x[i] = a
        return x * env_ * .5
    if kind == "pop": tt = t(.09); return np.sin(2 * np.pi * (500 + 2600 * tt) * tt) * np.exp(-tt * 45) * .5
    if kind == "tick": tt = t(.05); return (np.sin(2 * np.pi * 2200 * tt) * np.exp(-tt * 120) + rnd.normal(0, .3, len(tt)) * np.exp(-tt * 300)) * .4
    if kind == "thump": tt = t(.25); return (np.sin(2 * np.pi * (110 - 60 * tt) * tt) * np.exp(-tt * 14) + rnd.normal(0, .25, len(tt)) * np.exp(-tt * 60)) * .8
    if kind == "shutter":
        tt = t(.16); x = rnd.normal(0, 1, len(tt)) * (np.exp(-tt * 90) + .7 * np.exp(-np.maximum(0, tt - .07) * 110) * (tt > .07)); return x * .35
    if kind == "glass":
        tt = t(.8); x = rnd.normal(0, 1, len(tt)) * np.exp(-tt * 9) * .35
        for f in (2900, 4100, 5300, 6700): x += np.sin(2 * np.pi * f * tt + rnd.uniform(0, 6)) * np.exp(-tt * rnd.uniform(5, 9)) * .12
        return x
    return np.zeros(10)

def write_wav(path, x):
    x = np.clip(x, -1, 1); w = wave.open(path, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()

# ------------------------------------------------------------------ driver
def probe(path):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,nb_frames:format=duration", "-of", "json", path], capture_output=True, text=True).stdout
    j = json.loads(o); s = j["streams"][0]; num, den = map(int, s["r_frame_rate"].split("/")); return s["width"], s["height"], num / den, float(j["format"]["duration"])

def run(inp, outp, spec, sidecar=None):
    w, h, fps, dur = probe(inp)
    if (w, h) != (W, H): raise SystemExit(f"fx expects a 1080x1920 clip, got {w}x{h}")
    ctx = {"accent": spec.get("accent", "#FFE100"), "fps": fps}
    fx = [TYPES[e["type"]](e, ctx) for e in spec.get("effects", []) if e["type"] in TYPES]
    unknown = [e["type"] for e in spec.get("effects", []) if e["type"] not in TYPES]
    if unknown: raise SystemExit(f"unknown effect types: {unknown}. Known: {sorted(TYPES)}")
    if any(f.matte for f in fx) or any(isinstance(f, (SnapZoom, DigitalZoom, ZoomThrough, Orbit, MagazineCover, FrameEscape, FrameBreak, StudioReveal, DollyZoom)) for f in fx):
        if os.path.exists(RVM):
            try: ctx["matter"] = Matter()
            except Exception as ex: print("WARNING: matting unavailable:", ex)
        if any(f.matte for f in fx) and "matter" not in ctx: raise SystemExit("These effects need the matting model; run setup.sh (downloads rvm_mobilenetv3_fp32.onnx).")
    tmpd = tempfile.mkdtemp(prefix="ytsfx_"); tmpv = os.path.join(tmpd, "video.mp4")  # scratch outside the user's folders (they may forbid deletes)
    dec = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", inp, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", f"{fps}", "-i", "-",
                            *(["-c:v", "h264_qsv", "-preset", "veryfast", "-global_quality", "17", "-pix_fmt", "nv12"] if os.environ.get("YTS_ENCODER") == "qsv" else ["-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p"]), tmpv], stdin=subprocess.PIPE)  # YTS_ENCODER=qsv: benchmark knob
    matte_windows = [(f.t - .6, f.t + f.dur) for f in fx if f.matte]; i = 0; matte = None; last_m = -10
    while True:
        b = dec.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        t = i / fps; img = Image.frombytes("RGB", (W, H), b)
        if any(a <= t <= z for a, z in matte_windows):
            if t - last_m > 1.5 / fps: ctx["matter"].reset()
            matte = ctx["matter"](img); last_m = t
        for f in fx:
            if f.t <= t < f.t + f.dur: img = f.apply(img, t - f.t, matte)
        enc.stdin.write(img.tobytes()); i += 1
        if i % 150 == 0: print(f"  fx frame {i}", flush=True)
    enc.stdin.close(); enc.wait(); dec.wait()
    # audio: original + synthesized sfx
    events = [(f.t + lt, k) for f in fx for lt, k in f.sfx()]; ins = ["-i", tmpv, "-i", inp]; fc = []; labels = []
    for n, (tt, k) in enumerate(events):
        p = os.path.join(tmpd, f"{n}_{k}.wav"); write_wav(p, synth(k)); ins += ["-i", p]
        fc.append(f"[{n + 2}:a]adelay={int(tt * 1000)}|{int(tt * 1000)},volume={spec.get('sfx_volume', 0.35)}[s{n}]"); labels.append(f"[s{n}]")
    if events:
        fc.append(f"[1:a]{''.join(labels)}amix=inputs={len(events) + 1}:duration=first:normalize=0[a]"); amap = ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]"]
    else: amap = ["-map", "0:v", "-map", "1:a"]
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *ins, *amap, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", outp], check=True)
    try: __import__("shutil").rmtree(tmpd)
    except OSError: pass
    side = {"hide_hook": [[f.t, f.t + f.dur] for f in fx if f.hide_hook], "hide_caps": [[f.t, f.t + f.dur] for f in fx if f.hide_caps]}
    if sidecar: json.dump(side, open(sidecar, "w"))
    print(f"OK fx: {len(fx)} effects, {len(events)} sfx -> {outp}"); return side

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("inp", nargs="?"); ap.add_argument("out", nargs="?"); ap.add_argument("--spec"); ap.add_argument("--sidecar"); ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    if a.list: print("\n".join(sorted(TYPES))); sys.exit()
    run(a.inp, a.out, json.load(open(a.spec)), a.sidecar)
