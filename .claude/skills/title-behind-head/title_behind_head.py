"""Plug-and-play: put Kurt's two-font title BEHIND Coach Vee's head on any vertical video.

    PYTHONUTF8=1 S:/yt-shorts/venv/Scripts/python.exe title_behind_head.py <in.mp4> "HER FIRST-DATE\nRULE:" "white tablecloth only" [--out out.mp4] [--start 0] [--hold 6] [--y 170]

Look comes from the talking-reel house style (styles/house.json "title"), so there is one home for it.
Audio is copied untouched. Works on any size; output keeps the input size.
"""
import argparse, json, os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "talking-reel")); from titlefit import fit_size
HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.environ.get("YTS_ENGINE", "S:/yt-shorts")
FONTS = os.path.join(ENGINE, "cache", "fonts"); MP = os.path.join(ENGINE, "cache", "mediapipe")
HOUSE = os.path.join(HERE, "..", "talking-reel", "styles", "house.json")

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("line1"); ap.add_argument("line2", nargs="?", default="")
ap.add_argument("--out"); ap.add_argument("--start", type=float, default=0.0)
ap.add_argument("--hold", type=float); ap.add_argument("--y", type=int)
ap.add_argument("--front", action="store_true", help="title in front of her (no cut-out)")
a = ap.parse_args()
T = json.load(open(HOUSE, encoding="utf8"))["title"]
if a.hold: T["hold"] = a.hold
if a.y: T["y"] = a.y

def probe(p):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height,r_frame_rate:format=duration", "-of", "json", p],
                                  capture_output=True, text=True).stdout)
    s = j["streams"][0]; n, d = s["r_frame_rate"].split("/")
    return s["width"], s["height"], float(n) / float(d), float(j["format"]["duration"])
def fpath(p): return p.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
def col(h, al=0): h = h.lstrip("#"); return f"&H{al:02X}{h[4:6]}{h[2:4]}{h[0:2]}&".upper()
def ts(x): x = max(0, x); return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"

W, H, FPS, DUR = probe(a.video)
k = H / 1920.0                                     # house sizes are for 1920 tall
out = a.out or os.path.splitext(a.video)[0] + "_title.mp4"
work = os.path.splitext(out)[0] + "_work"; os.makedirs(work, exist_ok=True)

# ---- the title as subtitles (same maths as make_reel.py) ----
t0 = a.start; t1 = a.start + T["hold"]; fi = int(T["fade"] * 1000); fo = int(T["fade_out"] * 1000)
sz, s2 = int(T["size"] * k), int(T["line2_size"] * k); y = int(T["y"] * k); r = int(T["rise"] * k)
blur = f"\\blur{T['halo_blur'] * k:.0f}"
lines = [x.strip().upper() for x in a.line1.replace("\\n", "\n").split("\n") if x.strip()]
if T.get("font_file"): sz = fit_size(lines, os.path.join(FONTS, T["font_file"]), sz, T["squeeze"], W, T.get("fit_share", 0.84))
if T.get("line2_file") and a.line2: s2 = fit_size([a.line2], os.path.join(FONTS, T["line2_file"]), s2, 100, W, T.get("line2_fit_share", 0.8))
gap = int(sz * T["line_gap"])
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Title,{T['font']},{sz},{col(T['color'])},&H000000FF,{col('#000000', T['halo_alpha'])},&HFF000000,0,0,0,0,{T['squeeze']},100,{T['spacing']},0,1,{T['halo'] * k:.1f},0,8,20,20,0,1
Style: Script,{T['line2_font']},{s2},{col(T['line2_color'])},&H000000FF,{col('#000000', T['halo_alpha'])},&HFF000000,0,0,0,0,100,100,0,0,1,{T['halo'] * k:.1f},0,8,20,20,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
for j, ln in enumerate(lines):
    yj = y + j * gap
    ass += f"Dialogue: 2,{ts(t0)},{ts(t1)},Title,,0,0,0,,{{\\move({W//2},{yj+r},{W//2},{yj},0,{fi})\\fad({fi},{fo}){blur}}}{ln}\n"
if a.line2:
    y2 = y + len(lines) * gap - int(s2 * T["line2_overlap"])
    ass += f"Dialogue: 3,{ts(t0+0.15)},{ts(t1)},Script,,0,0,0,,{{\\move({W//2},{y2+r},{W//2},{y2},0,{fi})\\fad({fi},{fo}){blur}\\1a&H{T.get('line2_alpha', 0):02X}&}}{a.line2}\n"
assf = os.path.join(work, "title.ass"); open(assf, "w", encoding="utf8").write(ass)

# ---- person matte for the title's life only ----
if not a.front:
    import cv2, numpy as np, mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    bh = T.get("behind_head") or {}; ema = bh.get("smooth", 0.6); fe = bh.get("feather", 4); gr = bh.get("grow", 2)
    seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
        base_options=BaseOptions(model_asset_path=os.path.join(MP, "selfie_multiclass_256x256.tflite")),
        running_mode=vision.RunningMode.VIDEO, output_confidence_masks=True))
    matte = os.path.join(work, "matte.mp4")
    enc = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray",
                            "-s", f"{W}x{H}", "-r", f"{FPS:.6f}", "-i", "-", "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", matte],
                           stdin=subprocess.PIPE)
    cap = cv2.VideoCapture(a.video); i = 0; prev = None; n = int((t1 + 0.3) * FPS) + 1
    while i < n:
        ok, f = cap.read()
        if not ok: break
        if i < int(t0 * FPS) - 2: m = np.zeros((H, W), np.float32)   # before the title: nothing needed
        else:
            sm = cv2.cvtColor(cv2.resize(f, (W // 2, H // 2)), cv2.COLOR_BGR2RGB)
            m = 1.0 - seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=sm), int(i * 1000 / FPS)).confidence_masks[0].numpy_view()
            m = cv2.resize(m.astype(np.float32), (W, H))
            if gr: m = cv2.dilate(m, np.ones((gr * 2 + 1, gr * 2 + 1), np.uint8))
            m = cv2.GaussianBlur(m, (fe * 2 + 1, fe * 2 + 1), 0)
            prev = m if prev is None else ema * prev + (1 - ema) * m; m = prev
        enc.stdin.write((np.clip((m - 0.15) / 0.7, 0, 1) * 255).astype(np.uint8).tobytes()); i += 1
    enc.stdin.close(); enc.wait(); cap.release()
    graph = (f"[0:v]format=yuv420p,split[b1][b2];[b1]ass='{fpath(assf)}':fontsdir='{fpath(FONTS)}'[tl];"
             f"[1:v]scale={W}:{H},format=gray[mt];[b2][mt]alphamerge[ps];[tl][ps]overlay=eof_action=pass,format=yuv420p[v]")
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", a.video, "-i", matte, "-filter_complex", graph]
else:
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", a.video, "-filter_complex",
           f"[0:v]ass='{fpath(assf)}':fontsdir='{fpath(FONTS)}',format=yuv420p[v]"]
subprocess.run(cmd + ["-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                      "-c:a", "copy", "-movflags", "+faststart", out], check=True)
for f in os.listdir(work): os.remove(os.path.join(work, f))
os.rmdir(work)
print(f"done: {out}")
