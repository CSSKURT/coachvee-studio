"""Make the annotated screenshots for the handoff README (red boxes + numbered notes).

Re-run it after each trial run with a new spec file, so the README pictures stay current:
    python handoff/tools/make_screenshots.py handoff/tools/shots-J0003.json

A spec lists panels (a video + a time, or a still image), red boxes on each panel in
1080x1920 frame pixels, and a numbered note for every box. Only use footage that may be
shown company-wide: Coach Vee's public podcast appearances, never client talks.
Needs: ffmpeg on PATH, Python with Pillow.
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

RED = (229, 25, 35)
FONT = "C:/Windows/Fonts/segoeui.ttf"
BOLD = "C:/Windows/Fonts/segoeuib.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def grab(video, t, out):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", video, "-frames:v", "1",
                    "-vf", "scale=1080:1920", out], check=True)
    return out


def wrap(draw, text, f, width):
    lines, line = [], ""
    for w in text.split():
        test = (line + " " + w).strip()
        if draw.textlength(test, font=f) > width and line:
            lines.append(line); line = w
        else:
            line = test
    return lines + [line]


def make(spec_path):
    spec = json.load(open(spec_path, encoding="utf-8"))
    base = os.path.dirname(os.path.abspath(spec_path))
    tmp = tempfile.mkdtemp()
    for shot in spec["shots"]:
        S = shot.get("scale", 0.5); pw, ph = int(1080 * S), int(1920 * S); gap = 30
        n = len(shot["panels"]); W = n * pw + (n + 1) * gap
        f_head, f_note, f_num, f_title = font(BOLD, 30), font(FONT, 24), font(BOLD, 26), font(BOLD, 40)
        # notes under the panels
        tmpd = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        note_h = []
        for p in shot["panels"]:
            h = 0
            for b in p.get("boxes", []):
                h += 34 * len(wrap(tmpd, b["note"], f_note, pw - 50)) + 12
            note_h.append(h)
        top = 90 if shot.get("title") else 20
        H = top + 50 + ph + 20 + max(note_h + [0]) + 30
        img = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(img)
        if shot.get("title"):
            d.text((gap, 25), shot["title"], fill="black", font=f_title)
        k = 0
        for i, p in enumerate(shot["panels"]):
            x0 = gap + i * (pw + gap)
            src = p["image"] if "image" in p else grab(os.path.join(spec.get("root", ""), p["video"]), p["t"], os.path.join(tmp, f"{k}_{i}.png"))
            fr = Image.open(src).convert("RGB").resize((pw, ph))
            img.paste(fr, (x0, top + 50))
            d.text((x0, top + 5), p["label"], fill="black", font=f_head)
            y = top + 50 + ph + 20
            for b in p.get("boxes", []):
                k += 1
                x1, y1, x2, y2 = [int(v * S) for v in b["box"]]
                d.rectangle([x0 + x1, top + 50 + y1, x0 + x2, top + 50 + y2], outline=RED, width=5)
                cx, cy = max(x0 + 2, x0 + x1 - 40), top + 50 + y1 - 18   # badge just outside the box's top-left corner
                cy = max(cy, top + 52)
                d.ellipse([cx, cy, cx + 36, cy + 36], fill=RED)
                d.text((cx + 18, cy + 17), str(k), fill="white", font=f_num, anchor="mm")
                d.ellipse([x0, y + 2, x0 + 30, y + 32], fill=RED)
                d.text((x0 + 15, y + 17), str(k), fill="white", font=font(BOLD, 20), anchor="mm")
                for line in wrap(d, b["note"], f_note, pw - 50):
                    d.text((x0 + 42, y), line, fill="black", font=f_note); y += 34
                y += 12
        out = os.path.join(base, shot["out"])
        img.save(out, quality=88)
        print("wrote", out)


if __name__ == "__main__":
    make(sys.argv[1])
