"""Talking reel: story cut + polish in one go (Finisher A = styles/house.json).

    PYTHONUTF8=1 S:/yt-shorts/venv/Scripts/python.exe make_reel.py <recipe.json> [--only A] [--no-retouch]

Recipe = one idea. Each version has its own cuts (story order), title and style.
Writes "<job> v<round><version>.mp4" + a contact sheet into the recipe's out_dir.
Word timings come from words.py (run that first; recipe "words").
"""
import argparse, copy, difflib, json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from titlefit import fit_size
HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.environ.get("YTS_ENGINE", "S:/yt-shorts")
FONTS = os.environ.get("YTS_FONTS", os.path.join(ENGINE, "cache", "fonts"))
MP = os.path.join(ENGINE, "cache", "mediapipe")
MUSIC = os.environ.get("YTS_MUSIC", "S:/GDrive_Cache2027/My Drive/EDITOR   Coach Vee Content/4 BRAND KIT/Music")
MAX_LEN = 59.0   # Kurt's rule (Dec 15): finished reels are 59 s or less, end card included

ap = argparse.ArgumentParser()
ap.add_argument("recipe"); ap.add_argument("--only"); ap.add_argument("--no-retouch", action="store_true")
ap.add_argument("--keep", action="store_true", help="keep temp files")
a = ap.parse_args()
R = json.load(open(a.recipe, encoding="utf8"))
OUT = R.get("out_dir") or os.path.dirname(os.path.abspath(a.recipe)); os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(OUT, "_work" + (f"_{a.only}" if a.only else "")); os.makedirs(TMP, exist_ok=True)  # one per finisher, so A and B can render at the same time
WORDS = json.load(open(R["words"], encoding="utf8"))["words"]
OFF = json.load(open(os.path.join(HERE, "offers.json"), encoding="utf8"))

def run(cmd): subprocess.run(cmd, check=True)
def fpath(p): return p.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
def ass_color(h, alpha=0):
    h = h.lstrip("#"); return f"&H{alpha:02X}{h[4:6]}{h[2:4]}{h[0:2]}&".upper()
def probe(p):
    o = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:format=duration",
                        "-of", "json", p], capture_output=True, text=True).stdout
    j = json.loads(o); s = j["streams"][0]; return s["width"], s["height"], float(j["format"]["duration"])
def load_style(name, over):
    st = json.load(open(os.path.join(HERE, "styles", name + ".json"), encoding="utf8"))
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(st.get(k), dict): st[k].update(v)
        else: st[k] = v
    return st

# ---------- offer (strict) ----------
offer = R.get("offer")
if offer not in OFF["offers"]: sys.exit(f"STOP: offer '{offer}' is not in offers.json. One idea = one offer.")
ENDCARD = os.path.join(OFF["brand_kit"], OFF["offers"][offer]["endcard"])
GS = OFF["offers"][offer].get("transition"); GS = os.path.join(OFF["brand_kit"], GS) if GS else None
if GS and not os.path.exists(GS): GS = None
if not GS and not os.path.exists(ENDCARD):   # the hearts card alone is enough when the offer has one (Kurt, Dec 16)
    sys.exit(f"STOP: no end card for '{offer}'. Put it at {ENDCARD} (from Drive: 4 BRAND KIT/End cards). Never swap in another offer's card.")
COVER = OFF["offers"][offer].get("cover_at", 1.43); GKEY = OFF["offers"][offer].get("greenscreen_key", OFF.get("greenscreen_key", "0x00B040"))

SRC = R["source"]; SW, SH, SDUR = probe(SRC)
HIDE = R.get("hide_bottom", 0)   # source rows at the bottom never shown (e.g. a podcast's website watermark, Kurt Dec 18)
ZMIN = SH / (SH - HIDE) * 1.005 if HIDE else 1.0   # every zoom is scaled up just enough to keep those rows out

# ---------- face position (for punch-ins) ----------
def face_center():
    if R.get("face"): return R["face"]
    import numpy as np, mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    det = vision.FaceDetector.create_from_options(vision.FaceDetectorOptions(
        base_options=BaseOptions(model_asset_path=os.path.join(MP, "blaze_face_short_range.tflite"))))
    xs, ys = [], []
    for v in R["versions"].values():
        for c in v["cuts"]:
            t = (c["s"] + c["e"]) / 2; png = os.path.join(TMP, "face.png")
            run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", str(t), "-i", SRC, "-frames:v", "1", png])
            img = mp.Image.create_from_file(png); r = det.detect(img)
            if r.detections:   # biggest face = the speaker in frame
                b = max((d.bounding_box for d in r.detections), key=lambda b: b.width * b.height)
                c["_face"] = [b.origin_x + b.width / 2, b.origin_y + b.height * 0.42]
                xs.append(c["_face"][0]); ys.append(c["_face"][1])
    if not xs: return [SW / 2, SH * 0.35]
    return [float(np.median(xs)), float(np.median(ys))]

# ---------- captions: align the editor's text to Whisper word times ----------
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())
def cut_words(c):
    return [w for w in WORDS if c["s"] - 0.05 <= (w[1] + w[2]) / 2 <= c["e"] + 0.05]
def snap(c, breath=0.35):
    """Snap a cut to word edges so no word is chopped, and let the last word breathe (up to the next spoken word)."""
    if c.get("exact"): return c["s"], c["e"]   # cut exactly here (e.g. Whisper places a word late, or a host's voice sits right after)
    ws = cut_words(c)
    if not ws: return c["s"], c["e"]
    prv = [w for w in WORDS if w[2] <= ws[0][1] - 0.01]; nxt = [w for w in WORDS if w[1] >= ws[-1][2] + 0.01]
    s = max(ws[0][1] - 0.12, (prv[-1][2] + 0.03) if prv else 0)
    e = min(ws[-1][2] + breath, (nxt[0][1] - 0.04) if nxt else SDUR)
    return max(0, s), min(SDUR, max(e, ws[-1][2] + 0.1))
def tokens(text):
    """Split the editor's caption text; words between *stars* are key words."""
    toks, key = [], False
    for raw in text.split():
        if raw.startswith("*"): key = True
        toks.append([raw.replace("*", ""), key])
        if re.sub(r"[.,?!:;\"']+$", "", raw).endswith("*"): key = False
    return toks
def timed_tokens(c, s0):
    ws = cut_words(c); toks = tokens(c.get("text") or " ".join(w[0] for w in ws))
    A = [norm(t[0]) for t in toks]; B = [norm(w[0]) for w in ws]
    T = [None] * len(toks)
    for blk in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
        for i in range(blk.size): T[blk.a + i] = (ws[blk.b + i][1], ws[blk.b + i][2])
    # fill gaps by interpolation
    known = [i for i, t in enumerate(T) if t]
    for i in range(len(T)):
        if T[i]: continue
        prv = max([k for k in known if k < i], default=None); nxt = min([k for k in known if k > i], default=None)
        t0 = T[prv][1] if prv is not None else s0; t1 = T[nxt][0] if nxt is not None else c["e"]
        n = (nxt if nxt is not None else len(T)) - (prv if prv is not None else -1)
        k = i - (prv if prv is not None else -1); T[i] = (t0 + (t1 - t0) * (k - 1) / n, t0 + (t1 - t0) * k / n)
    return [(t[0], t[1], T[i][0], T[i][1]) for i, t in enumerate(toks)]

def timed_en(cut, s0):
    """English translation shown over the cut's speech: words share the time by their length."""
    ws = cut_words(cut)
    a0 = (ws[0][1] if ws else cut["_s"]); a1 = (ws[-1][2] if ws else cut["_e"])
    toks = tokens(cut["en"]); L = sum(len(t[0]) + 1 for t in toks) or 1; out = []; acc = 0
    for w, k in toks:
        t0 = a0 + (a1 - a0) * acc / L; acc += len(w) + 1; out.append((w, k, t0, a0 + (a1 - a0) * acc / L))
    return out

def timed_pairs(c, s0):
    """"en" as [[spoken phrase, English], ...] (Kurt, Dec 18: timed to the phrase, contextual translation).
    Each English phrase starts on the first word of its spoken phrase and ends with it. A phrase spoken in
    English (same words) keeps her exact word timings."""
    split = lambda x: re.sub(r"(\w)-(\w)", r"\1 -\2", x)   # Whisper hears "nag-iba" as "nag" + "-iba"
    pairs = [(split(a), b) for a, b in c["en"]]; tt = timed_tokens({**c, "text": " ".join(p[0] for p in pairs)}, s0); out, k = [], 0
    for src, en in pairs:
        n = len(tokens(src)); seg = tt[k:k + n]; k += n; et = tokens(en)
        brk = [i - 1 - j for j, i in enumerate([i for i, (w, _) in enumerate(et) if w == "/"])]   # "a / b" in the English = the editor's own line break
        et = [x for x in et if x[0] != "/"]; start = len(out)
        if not seg or not et: continue
        if [norm(w) for w, _ in et] == [norm(x[0]) for x in seg]:
            out += [[w, kk, x[2], x[3], False] for (w, kk), x in zip(et, seg)]
        else:
            a0, a1 = seg[0][2], seg[-1][3]; L = sum(len(w) + 1 for w, _ in et); acc = 0
            for w, kk in et:
                b0 = a0 + (a1 - a0) * acc / L; acc += len(w) + 1; out.append([w, kk, b0, a0 + (a1 - a0) * acc / L, False])
        for b in brk:
            if 0 <= b < len(et) - 1: out[start + b][4] = True
        out[-1][4] = True   # a phrase always ends its caption line
    if c.get("exact") and out and out[0][2] > c["s"]:   # an exact cut starts on her voice: so does its first caption (Whisper can be late)
        out[0][2] = c["s"]
    return [tuple(x) for x in out]

SOFT_END = {"if", "when", "because", "and", "but", "or", "so", "as", "than", "kasi", "pero", "at"}   # joining words: a line may end on one if nothing better fits
def chunks(tt, cap):
    """Captions, one line at a time (Kurt, Dec 18). The words are first split into phrases (a sentence mark, a comma
    after 2+ words, or the end of a translated phrase pair ends one). Each phrase is then broken into lines by looking
    at the WHOLE phrase at once and picking the breaks with the lowest cost: a line must fit (max_words / max_chars),
    never ends on a word that leads into the next one (cap['no_end_words']: "do", "the", "a", "your"...), and never
    leaves one word alone. Example: (So, moving forward | or breaking up is | not such a bad thing.)"""
    weak = set(cap.get("no_end_words", []))
    ends = lambda w: re.search(r"[.?!:;][\"']?$", w) is not None
    comma = lambda w: re.search(r",[\"']?$", w) is not None
    fits = lambda g: len(g) <= cap["max_words"] and len(" ".join(x[0] for x in g)) <= cap["max_chars"]
    phrases, cur = [], []
    for tok in tt:
        cur.append(tok)
        soft = len(tok) > 4 and tok[4] and len(cur) > 1   # the editor's phrase (or " / ") ends a line; a one-word phrase joins the next
        if ends(tok[0]) or (comma(tok[0]) and len(cur) > 1 and len(tok) <= 4) or soft: phrases.append(cur); cur = []
    if cur: phrases.append(cur)
    out = []
    for ph in phrases:
        n = len(ph); INF = float("inf")
        def cost(i, j):   # one line = ph[i:j]
            g = ph[i:j]
            if not fits(g) and len(g) > 1: return INF
            c = 1.0 + 0.002 * len(" ".join(x[0] for x in g)) ** 2   # fewer lines, and evenly filled ones
            if j < n and g[-1][1] and ph[j][1]: c += 15   # never split a red key phrase ("taken care of")
            if j < n and norm(g[-1][0]) in weak: c += 6 if norm(g[-1][0]) in SOFT_END else 10   # "Especially if" is better than "in your"
            if len(g) == 1 and n > 1: c += 12 if j == n else 6
            return c
        best = [0.0] + [INF] * n; prev = [0] * (n + 1)
        for j in range(1, n + 1):
            for i in range(max(0, j - cap["max_words"] - 1), j):
                v = best[i] + cost(i, j)
                if v < best[j]: best[j], prev[j] = v, i
        cuts, j = [], n
        while j > 0: cuts.append((prev[j], j)); j = prev[j]
        out += [ph[i:j] for i, j in reversed(cuts)]
    return out

def sentence_chunks(tt, max_chars=44):
    """English captions: whole sentences, shown at once. A long sentence splits at a comma, else in the middle."""
    sents, cur = [], []
    for tok in tt:
        cur.append(tok)
        if re.search(r"[.?!][\"']?$", tok[0]): sents.append(cur); cur = []
    if cur: sents.append(cur)
    out = []
    def split(g):
        if len(" ".join(x[0] for x in g)) <= max_chars or len(g) < 4: out.append(g); return
        cuts = [i + 1 for i, x in enumerate(g[:-1]) if x[0].endswith(",") and 3 <= i + 1 <= len(g) - 3]   # never leave a 1-2 word scrap
        mid = len(g) // 2; i = min(cuts, key=lambda c: abs(c - mid)) if cuts else mid
        split(g[:i]); split(g[i:])
    for g in sents: split(g)
    return out

def two_lines(words, limit=24):
    """Break a caption into 2 lines when it is too long for one. Key words stay together on one line (the big red line)."""
    if len(" ".join(w for w, _ in words)) <= limit or len(words) < 3: return None
    ks = [i for i, (_, k) in enumerate(words) if k]
    if ks:
        for at in (ks[0], ks[-1] + 1):
            if 0 < at < len(words) and all(len(" ".join(w for w, _ in part)) <= 30 for part in (words[:at], words[at:])): return at
    best, at = 1e9, 1
    for i in range(1, len(words)):
        d = abs(len(" ".join(w for w, _ in words[:i])) - len(" ".join(w for w, _ in words[i:])))
        if d < best: best, at = d, i
    return at

def ass_header(st):
    W, H = st["size"]; c = st["caption"]; t = st["title"]
    return f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{c['font']},{c['size']},{ass_color(c['color'])},&H000000FF,&H00000000,&H78000000,{-1 if c['bold'] else 0},0,0,0,100,100,0,0,1,{c['outline']},{c['shadow']},5,60,60,0,1
Style: Title,{t['font']},{t['size']},{ass_color(t['color'])},&H000000FF,{ass_color('#000000', t['halo_alpha'])},&HFF000000,{-1 if t['bold'] else 0},0,0,0,{t['squeeze']},100,{t['spacing']},0,1,{t['halo']},0,8,40,40,0,1
Style: Script,{t['line2_font']},{t['line2_size']},{ass_color(t['line2_color'])},&H000000FF,{ass_color('#000000', t['halo_alpha'])},&HFF000000,0,0,0,0,100,100,0,0,1,{t['halo']},0,8,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
def ts(x):
    x = max(0, x); return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"

def build_ass(st, ver, timeline, total, part="all", hold_last=0.0, head_top=None, _script_only=False):
    W, H = st["size"]; c = st["caption"]; t = st["title"]; ev = []
    key = (f"{{\\fn{c['key_font']}\\i{1 if c['key_italic'] else 0}\\b{1 if c['key_bold'] else 0}"
           f"\\fs{c['key_size']}\\c{ass_color(c['key_color'])}}}")
    keyw = key.replace(f"\\c{ass_color(c['key_color'])}", f"\\c{ass_color(c.get('color', '#FFFFFF'))}")   # key word in white where it would sit on red (Kurt, Dec 19)
    white = R.get("key_white", [])   # recipe: [[s, e], ...] source seconds where her clothes are red
    keysh = f"{{\\fn{c['key_font']}\\i{1 if c['key_italic'] else 0}\\b{1 if c['key_bold'] else 0}\\fs{c['key_size']}}}"
    sb = c.get("shadow_blur", 0); sa = c.get("shadow_alpha", "A0"); ox, oy = c.get("shadow_offset", [0, 3])
    shstyle = f"\\shad0\\bord0\\c&H000000&\\1a&H{sa}&\\blur{sb}"
    tl = timeline if part != "title" else []
    sl = c.get("slide", [14, 140, 80])   # px up, ms in, ms out: fast, subtle slide-fade-up
    mv = lambda x, y: f"\\move({x},{y + sl[0]},{x},{y},0,{sl[1]})\\fad({sl[1]},{sl[2]})"
    for ci, (cut, o0, s0) in enumerate(tl):
        en = bool(cut.get("en"))
        tt = timed_pairs(cut, s0) if isinstance(cut.get("en"), list) else timed_en(cut, s0) if en else timed_tokens(cut, s0)
        ch = chunks(tt, c) if c.get("one_line", True) or not en else sentence_chunks(tt)
        for i, grp in enumerate(ch):
            a0 = max(o0, o0 + (grp[0][2] - s0)); a1 = o0 + ((ch[i + 1][0][2] if i + 1 < len(ch) else grp[-1][3] + 0.15) - s0)
            a1 = min(a1, o0 + (cut["_e"] - s0)); a1 = max(a1, a0 + (0.5 if en else 0.25))
            if i + 1 < len(ch): a1 = min(a1, o0 + (ch[i + 1][0][2] - s0))   # never two captions at once
            a1 = min(a1, o0 + (cut["_e"] - s0)) if a1 - a0 > 0.25 else a1   # never spill into the next cut
            if ci == len(tl) - 1 and i == len(ch) - 1 and hold_last: a1 = total + hold_last   # last line stays up until the hearts cover it
            onred = any(grp[0][2] < b and grp[-1][3] > a for a, b in white)   # the whole line, while it is on screen
            words = [(x[0], (2 if onred else 1) if x[1] else 0) for x in grp]; br = two_lines(words) if en and not c.get("one_line", True) else None
            # each line is its own event, anchored on its baseline (\\an2): tight, even leading whatever the fonts
            rows = [words[:br], words[br:]] if br else [words]
            lead = int(c["size"] * c.get("leading", 1.08)); base_y = c["y"] + int(c["size"] * 0.45)
            for j, rw in enumerate(rows):
                yj = base_y - (len(rows) - 1 - j) * lead
                txt = " ".join(((keyw if k == 2 else key) + w + "{\\r}") if k else w for (w, k) in rw)
                if sb:   # soft shadow = a blurred dark copy underneath (every reset re-applies the shadow look)
                    sh = " ".join((keysh + w + "{\\r" + shstyle + "}") if k else w for (w, k) in rw)
                    ev.append(f"Dialogue: 0,{ts(a0)},{ts(a1)},Cap,,0,0,0,,{{\\an2{mv(W//2+ox, yj+oy)}{shstyle}}}{sh}")
                    txt = "{\\shad0}" + txt.replace("{\\r}", "{\\r\\shad0}")
                ev.append(f"Dialogue: 1,{ts(a0)},{ts(a1)},Cap,,0,0,0,,{{\\an2{mv(W//2, yj)}}}{txt}")
    ti = ver.get("title")
    if ti and ti.get("line1") and part == "captions" and ti.get("line2") and t.get("line2_front"):   # script line in front of her hair: work out the caps' place, keep only the script
        return ass_header(st) + "\n".join(ev + [e for e in build_ass(st, ver, [], total, "title", head_top=head_top, _script_only=True).split("\n") if e.startswith("Dialogue: 3")]) + "\n"
    if ti and ti.get("line1") and part != "captions":
        hold = ti.get("hold", t["hold"]); fi = int(t["fade"] * 1000); fo = int(t["fade_out"] * 1000)
        y = ti.get("y", t["y"]); r = t["rise"]; gap = int(t["size"] * t["line_gap"]); blur = f"\\blur{t['halo_blur']}"
        lines = [x.strip().upper() for x in ti["line1"].split("\n") if x.strip()]
        fit = lambda ls: fit_size(ls, os.path.join(FONTS, t.get("font_file", "")), t["size"], t["squeeze"], W, t.get("fit_share", 0.84), t["spacing"]) if t.get("font_file") else t["size"]
        fs1 = fit(lines)
        if head_top and not ti.get("keep_lines"):   # keep_lines (Kurt, Dec 19): big 2-line caps even if they overlap her hair; the caps must be readable in the first 3 s: keep them above her head
            if (len(lines) - 1) * fs1 * t["line_gap"] + fs1 * 0.82 > head_top + 10 - y: y = min(y, 80)   # tight space: go higher first
            room = head_top + 10 - y; caps = lambda ls, f: (len(ls) - 1) * f * t["line_gap"] + f * 0.82
            r2 = t.get("line2_max_ratio", 0.85) * (0.8 - t["line2_overlap"]) if ti.get("line2") and not t.get("line2_front") else 0   # script line hangs below the caps
            need = lambda ls, f: caps(ls, f) + f * r2
            two_ok = len(lines) > 1 and need(lines, t.get("two_line_min", 140)) <= room   # Kurt likes the big 2-line caps: shrink a little before joining
            if need(lines, fs1) > room and len(lines) > 1 and not two_ok and need([" ".join(lines)], fit([" ".join(lines)])) <= room:
                lines = [" ".join(lines)]; fs1 = fit(lines)
            while need(lines, fs1) > room and fs1 > 96: fs1 -= 4
            if need(lines, fs1) > room: y = max(70, int(head_top + 10 - need(lines, fs1)))
        gap = int(fs1 * t["line_gap"])
        for j, ln in enumerate(lines):   # one event per line = tight, even stacking
            yj = y + j * gap
            ev.append(f"Dialogue: 2,{ts(0)},{ts(hold)},Title,,0,0,0,,{{\\move({W//2},{yj+r},{W//2},{yj},0,{fi})\\fad({fi},{fo}){blur}\\fs{fs1}}}{ln}")
        if ti.get("line2") and (_script_only or not t.get("line2_front") or part == "all"):
            fs2 = fit_size([ti["line2"]], os.path.join(FONTS, t.get("line2_file", "")), t["line2_size"], 100, W, t.get("line2_fit_share", 0.8)) if t.get("line2_file") else t["line2_size"]
            fs2 = max(min(fs2, int(fs1 * t.get("line2_max_ratio", 0.85))), t.get("line2_min", 84))   # script stays the smaller, second voice
            if ti.get("line2_size"): fs2 = ti["line2_size"]
            y2 = y + (len(lines) - 1) * gap + int(fs1 * 0.82) - int(fs2 * ti.get("line2_overlap", t["line2_overlap"]))
            al = f"\\1a&H{t.get('line2_alpha', 0):02X}&"
            ev.append(f"Dialogue: 3,{ts(0.15)},{ts(hold)},Script,,0,0,0,,{{\\move({W//2},{y2+r},{W//2},{y2},0,{fi})\\fad({fi},{fo}){blur}\\fs{fs2}{al}}}{ti['line2']}")
    return ass_header(st) + "\n".join(ev) + "\n"

# ---------- editorial title (Kurt, Dec 20): neutral main title + one line that pops, laid out around how she is framed ----------
def title_png(base, ti, st, out_png):
    """Draws the title as one transparent PNG (exactly the approved mockup look). Layout 'A' = small italic lead,
    giant caps key word, script pop line; 'F' = spaced small caps lead, heavy caps key word, script pop line.
    Main text is neutral cream; the script line is the pop colour and slides sideways to where it covers her least."""
    import cv2, numpy as np, mediapipe as mp
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    from mediapipe.tasks.python import vision, BaseOptions
    t = st["title"]; ed = t.get("editorial", {}); W, H = st["size"]
    seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
        base_options=BaseOptions(model_asset_path=os.path.join(MP, "selfie_multiclass_256x256.tflite")), output_confidence_masks=True))
    person = np.zeros((H, W), np.float32); face = np.zeros((H, W), np.float32); n = 0
    for at in np.arange(0.3, t["hold"], 0.7):   # where she is over the title's whole life (shots change under it), not one frame
        fr = os.path.join(TMP, os.path.basename(out_png) + f"_f{at:.1f}.png")
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{at:.2f}", "-i", base, "-frames:v", "1", fr])
        img = cv2.imread(fr)
        if img is None: continue
        cm = [cv2.resize(c.numpy_view().astype(np.float32), (W, H)) for c in seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(img, cv2.COLOR_BGR2RGB))).confidence_masks]
        person = np.maximum(person, 1 - cm[0]); face = np.maximum(face, cm[3]); n += 1; grey = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    F = lambda n, sz: ImageFont.truetype(os.path.join(FONTS, n), sz)
    def fit(txt, n, size, maxw):
        while F(n, size).getlength(txt) > maxw and size > 20: size -= 4
        return F(n, size)
    hexc = lambda h: tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    main, pop = hexc(ed.get("color", "#F6EEE2")), hexc(ti.get("pop", ed.get("pop", "#C8102E")))
    top = ti.get("y", ed.get("top", 140)); lay = ti.get("layout", ed.get("layout", "A"))
    lead, key, scr = ti.get("lead", ""), ti["key"], ti.get("line2", "")
    fr_rows = np.where((face[:, W // 8: W * 7 // 8] > 0.5).mean(axis=1) > 0.01)[0]
    brow = int(fr_rows[0]) - ed.get("face_margin", 25) if len(fr_rows) else H   # highest her face gets in any shot under the title: caps stay above it
    ops = []
    if lay == "G":   # Kurt Dec 20 house title: tiny spaced caps lead set tight on top, big caps word with no accents, script laid across the caps' foot
        import unicodedata
        kw = "".join(c for c in unicodedata.normalize("NFD", key.upper()) if unicodedata.category(c) != "Mn")   # "remove the dashes on top of the E's"
        fk = fit(kw, ed.get("key_font", "BodoniModa.ttf"), 240, W * 0.88)
        while top + 60 + fk.size * 0.72 > brow and fk.size > 120: fk = F(ed.get("key_font", "BodoniModa.ttf"), fk.size - 8)
        if ti.get("key_size"): fk = F(ed.get("key_font", "BodoniModa.ttf"), ti["key_size"])   # fixed size: keeps the title identical in A and B
        yk = top + 60 + fk.size * 0.72
        if lead:
            sp = "  ".join(" ".join(w) for w in lead.upper().split()); fl = fit(sp, "PlayfairDisplay.ttf", 38, W * 0.75)
            ktop = fk.getbbox(kw, anchor="ms")[1] + yk; lbot = fl.getbbox(sp, anchor="ms")[3]
            ops.append(((W // 2, int(ktop - lbot - ed.get("lead_gap", 16))), sp, fl, main, "ms"))
        ops.append(((W // 2, yk), kw, fk, main, "ms")); fs = fit(scr, "PinyonScript-Regular.ttf", 150 if len(scr) <= 10 else 120, W * 0.62); ys = yk + 20
        if scr and fs.getlength(scr) > 0.6 * fk.getlength(kw): ys = yk + ti.get("script_dy", 62)   # a long script line hangs under the caps' foot, or the caps can't be read (J0018)
    elif lay == "F":
        sp = " ".join(lead.upper()); fk = fit(key.upper(), ed.get("key_font_F", "BodoniModa-BlackDisplay.ttf"), 210, W * 0.86)
        while top + 60 + fk.size * 0.8 > brow and fk.size > 110: fk = F(ed.get("key_font_F", "BodoniModa-BlackDisplay.ttf"), fk.size - 8)
        yk = top + 60 + fk.size * 0.8
        if lead: ops.append(((W // 2, top + 55), sp, fit(sp, "PlayfairDisplay.ttf", 40, W * 0.8), main, "ms"))
        ops.append(((W // 2, yk), key.upper(), fk, main, "ms")); fs = fit(scr, "PinyonScript-Regular.ttf", 104, W * 0.7); ys = yk + 95
    else:
        fk = fit(key.upper(), ed.get("key_font", "BodoniModa.ttf"), 250, W * 0.88)
        while top + 70 + fk.size * 0.75 > brow and fk.size > 120: fk = F(ed.get("key_font", "BodoniModa.ttf"), fk.size - 8)   # never over her face
        yk = top + 70 + fk.size * 0.75
        if lead:   # the lead line sits a clear gap above the caps' real top (accents like RÉSUMÉ included)
            fl = fit(lead, "PlayfairDisplay-Italic.ttf", 84, W * 0.7)
            ktop = fk.getbbox(key.upper(), anchor="ms")[1] + yk; lbot = fl.getbbox(lead, anchor="ms")[3]
            ops.append(((W // 2, int(min(top + 60, ktop - lbot - 14))), lead, fl, main, "ms"))
        ops.append(((W // 2, yk), key.upper(), fk, main, "ms")); fs = fit(scr, "PinyonScript-Regular.ttf", 140 if len(scr) <= 10 else 110, W * 0.62); ys = yk + 85   # a short pop line is set bigger so it reads
    xs = W // 2
    if scr:   # the pop line goes where it covers her least (her face counts 4x), nudged right (Kurt: "move it to the right more")
        best = None
        for shrink in (1.0, 0.9, 0.8, 0.7):   # too wide to clear her? make the script line smaller until it can sit off her head
          fz = F("PinyonScript-Regular.ttf", int(fs.size * shrink)); wl = fz.getlength(scr)
          for x, yy in ((x, yy) for x in range(int(wl / 2) + 40, int(W - wl / 2 - 40) + 1, 10) for yy in (ys, ys - 20, ys - 40)):   # it may also tuck up under the caps
            x0, x1, y0, y1 = int(x - wl / 2), int(x + wl / 2), int(yy - fz.size * 0.75), int(yy + fz.size * 0.25)
            cov = float((0 if lay == "G" else person[y0:y1, x0:x1].mean()) + 4 * face[y0:y1, x0:x1].mean())   # G: the script lies across the caps like the approved mockup; only her face is off-limits
            sc = cov * 3 + abs(x - (W / 2 + (120 if lay == "G" else ed.get("pop_bias", 220)))) / W * ed.get("pop_bias_weight", 0.6) + (1 - shrink) * 0.4   # Kurt: keep it to the right; stay big if it can
            sc += (ys - yy) / 400   # stay at its own place if it can
            if ti.get("script_x") and (abs(x - ti["script_x"]) > 5 or yy != ys or shrink != 1.0): continue   # placed by hand: same spot in A and B
            if best is None or sc < best[0]: best = (sc, x, fz, yy)
        xs = best[1]; ops.append(((xs, best[3]), scr, best[2], pop, "ms"))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sh = Image.new("L", (W, H), 0); g = ImageDraw.Draw(sh)
    for xy, tx, f, c, a in ops: g.text(xy, tx, font=f, fill=255, anchor=a)
    sh = sh.filter(ImageFilter.GaussianBlur(ed.get("shadow_blur", 9))).point(lambda v: int(v * ed.get("shadow", 0.45)))
    im.paste(Image.new("RGBA", (W, H), (25, 18, 14, 255)), (0, 0), sh)
    if scr:   # pop line on a dark wall: a soft cream glow behind it so the cherry reads (QC J0010: 2:1 on navy)
        x0, y0 = int(xs - best[2].getlength(scr) / 2), int(best[3] - best[2].size * 0.8)
        bg = grey[max(0, y0):y0 + int(best[2].size), max(0, x0):x0 + int(best[2].getlength(scr))]
        if bg.size and bg.mean() < ed.get("dark_bg", 90):
            gl = Image.new("L", (W, H), 0); ImageDraw.Draw(gl).text((xs, best[3]), scr, font=best[2], fill=255, anchor="ms")
            gl = gl.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * ed.get("glow", 0.35)))   # Kurt: "make the glow ... subtle"
            im.paste(Image.new("RGBA", (W, H), (246, 238, 226, 255)), (0, 0), gl)
    d = ImageDraw.Draw(im)
    for xy, tx, f, c, a in ops: d.text(xy, tx, font=f, fill=c + (255,), anchor=a)
    im.save(out_png)
    return lay, xs

# ---------- under-eye retouch (MediaPipe face landmarks) ----------
L_LID = [133, 155, 154, 153, 145, 144, 163, 7, 33]; L_CHEEK = [226, 31, 228, 229, 230, 231, 232, 233]
R_LID = [362, 382, 381, 380, 374, 373, 390, 249, 263]; R_CHEEK = [446, 261, 448, 449, 450, 451, 452, 453]
def retouch(src, dst, st):
    import cv2, numpy as np, mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    lmk = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=os.path.join(MP, "face_landmarker.task")),
        running_mode=vision.RunningMode.VIDEO, num_faces=1, min_face_detection_confidence=0.2,
        min_face_presence_confidence=0.2, min_tracking_confidence=0.2))   # keep her face in three-quarter profile (QC J0012: lost in 227 frames)
    W, H = st["size"]; fps = st["fps"]; s = st["retouch"]["strength"]; lift = st["retouch"]["lift"]
    gl = st["retouch"].get("skin_lift", 1.0)   # Kurt, Dec 20 (J0007): lighten her skin. Gamma-style midtone lift on skin only (1.0 = off)
    seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
        base_options=BaseOptions(model_asset_path=os.path.join(MP, "selfie_multiclass_256x256.tflite")),
        running_mode=vision.RunningMode.VIDEO, output_confidence_masks=True)) if gl != 1.0 else None
    lut = (255 * (1 - (1 - np.arange(256) / 255) ** gl)).astype(np.float32) if gl != 1.0 else None
    cap = cv2.VideoCapture(src)
    enc = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                            "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a"] + (["-vf", "scale=out_color_matrix=bt601:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int+full_chroma_inp"] if st.get("true_color") else []) + [
                            "-c:v", "libx264", "-crf", "14", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", dst],
                           stdin=subprocess.PIPE)
    i = 0; hits = 0
    while True:
        ok, f = cap.read()
        if not ok: break
        small = f   # full size: a turned face is found far more often
        res = lmk.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(small, cv2.COLOR_BGR2RGB)),
                                   int(i * 1000 / fps))
        if seg is not None:   # skin = body skin + face skin classes, softened so no edge shows
            cm = seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(small, cv2.COLOR_BGR2RGB)), int(i * 1000 / fps)).confidence_masks
            sk = cv2.resize((cm[2].numpy_view() + cm[3].numpy_view()).astype(np.float32), (W, H))
            sk = cv2.GaussianBlur(np.clip(sk, 0, 1), (31, 31), 0)[..., None]
            f = (f.astype(np.float32) * (1 - sk) + lut[f] * sk).clip(0, 255).astype(np.uint8)
            fm = cv2.resize(cm[3].numpy_view().astype(np.float32), (W, H)) > 0.5   # face-skin class: still found when she turns to profile
            fc = (float(np.mean(np.nonzero(fm)[1])), float(np.mean(np.nonzero(fm)[0]))) if fm.sum() > 500 else None
        else:
            fc = None
        if "pm" not in dir(): pm = None; pc = None   # previous frame's under-eye mask
        if res.face_landmarks:
            hits += 1; P = res.face_landmarks[0]
            pt = lambda k: (P[k].x * W, P[k].y * H)
            mask = np.zeros((H, W), np.float32)
            for lid, cheek in ((L_LID, L_CHEEK), (R_LID, R_CHEEK)):
                lid_pts = [pt(k) for k in lid]; ch_pts = [pt(k) for k in cheek]
                # the band between the lower lid and the cheek line, pulled slightly off the lash line
                cy = np.mean([p[1] for p in ch_pts]); band = [(x, y + (cy - y) * 0.25) for x, y in lid_pts]
                poly = np.array(band + ch_pts[::-1], np.int32)
                cv2.fillPoly(mask, [poly], 1.0)
            fw = abs(pt(454)[0] - pt(234)[0]); k = int(fw * 0.05) | 1
            mask = cv2.GaussianBlur(mask, (k * 2 + 1, k * 2 + 1), 0) * s
            if pm is not None and pm.shape == mask.shape: mask = 0.35 * pm + 0.65 * mask   # Kurt Dec 20: "eyebag filter is glitching" - follow her smoothly, no frame-to-frame jumps
            pm = mask; pc = fc
        elif pm is not None:   # landmarks lost (profile): keep the cover on and move it with her face, never fade it off and on
            if fc is not None and pc is not None:
                pm = cv2.warpAffine(pm, np.float32([[1, 0, fc[0] - pc[0]], [0, 1, fc[1] - pc[1]]]), (W, H)); pc = fc
            mask = pm   # face lost for a frame: fade the cover out, never switch it off at once
        else:
            mask = None
        if mask is not None and mask.max() > 0.01:
            sm = cv2.bilateralFilter(f, 9, 40, 9).astype(np.float32) + lift
            f = (f.astype(np.float32) * (1 - mask[..., None]) + sm * mask[..., None]).clip(0, 255).astype(np.uint8)
        enc.stdin.write(f.tobytes()); i += 1
    enc.stdin.close(); enc.wait(); cap.release()
    return i, hits

# ---------- person matte (title behind her head) ----------
def person_matte(src, dst, secs, st):
    """Grey video, white = Coach Vee (hair, face, body, clothes). Only the first `secs` seconds (the title's life)."""
    import cv2, numpy as np, mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
        base_options=BaseOptions(model_asset_path=os.path.join(MP, "selfie_multiclass_256x256.tflite")),
        running_mode=vision.RunningMode.VIDEO, output_confidence_masks=True))
    W, H = st["size"]; fps = st["fps"]; bh = st["title"].get("behind_head", {}) or {}
    ema = bh.get("smooth", 0.6); feather = bh.get("feather", 4); grow = bh.get("grow", 2)
    cap = cv2.VideoCapture(src)
    enc = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray",
                            "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", dst],
                           stdin=subprocess.PIPE)
    prev = None; i = 0; n = int(secs * fps) + 1; top = H
    while i < n:
        ok, f = cap.read()
        if not ok: break
        small = cv2.cvtColor(cv2.resize(f, (W // 2, H // 2)), cv2.COLOR_BGR2RGB)
        r = seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=small), int(i * 1000 / fps))
        m = 1.0 - r.confidence_masks[0].numpy_view()          # 1 - background = the whole person, hair included
        m = cv2.resize(m.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
        if grow: m = cv2.dilate(m, np.ones((grow * 2 + 1, grow * 2 + 1), np.uint8))
        m = cv2.GaussianBlur(m, (feather * 2 + 1, feather * 2 + 1), 0)
        prev = m if prev is None else ema * prev + (1 - ema) * m
        out = np.clip((prev - 0.15) / 0.7, 0, 1)
        if i < 3 * fps:   # highest point of her head in the first 3 s (title must clear it)
            rows = np.where((out[:, W // 6: W * 5 // 6] > 0.5).mean(axis=1) > 0.04)[0]
            if len(rows): top = min(top, int(rows[0]))
        enc.stdin.write((out * 255).astype(np.uint8).tobytes()); i += 1
    enc.stdin.close(); enc.wait(); cap.release()
    return i, top

# ---------- music bed ----------
def music_file(name):
    if not name: return None
    p = name if os.path.isabs(name) else os.path.join(MUSIC, name)
    if os.path.exists(p): return p
    hits = [f for f in os.listdir(MUSIC) if name.lower() in f.lower()] if os.path.isdir(MUSIC) else []
    if len(hits) == 1: return os.path.join(MUSIC, hits[0])
    sys.exit(f"STOP: music '{name}' not found (or matches {len(hits)} files) in {MUSIC}")

# ---------- picture: camera switches, J/L-cuts, steady zoom, upscale (Kurt, Dec 18) ----------
def scene_changes(th):
    """Times where the source itself switches camera. Cached next to the job (one ffmpeg pass)."""
    cache = os.path.join(OUT, "scenes.json"); key = f"{SRC}|{os.path.getsize(SRC)}|{th}"
    if os.path.exists(cache):
        j = json.load(open(cache, encoding="utf8"))
        if j.get("key") == key: return j["t"]
    o = subprocess.run(["ffmpeg", "-hide_banner", "-i", SRC, "-vf", f"select='gt(scene,{th})',showinfo", "-an", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    t = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", o)]
    json.dump({"key": key, "t": t}, open(cache, "w", encoding="utf8")); return t

def clean_source():
    """Podcasts shot at 24 fps and saved at 30 repeat every 5th frame (pulldown). Those repeats plus any the edit needs
    showed one picture 3 times = a visible hitch (QC, Dec 18). If the source has them, use a copy with them removed (cached)."""
    import cv2, numpy as np
    out = os.path.join(OUT, "source_clean.mp4"); key = os.path.join(OUT, "source_clean.key"); k = f"{SRC}|{os.path.getsize(SRC)}"
    if os.path.exists(out) and os.path.exists(key) and open(key).read() == k: return out
    cap = cv2.VideoCapture(SRC); prev = None; dup = n = 0
    while n < 300:
        ok, f = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(f, (160, 284)), cv2.COLOR_BGR2GRAY).astype(np.int16)
        if prev is not None: dup += np.abs(g - prev).mean() < 0.15   # an exact repeat (still moments are rarely this identical)
        prev = g; n += 1
    cap.release()
    if n < 50 or not (0.1 <= dup / n < 0.3): return SRC   # pulldown measures ~0.12-0.2 (J0014 measured exactly 0.120 and was missed)   # no pulldown pattern: use the source as is
    print(f"  source repeats every 5th frame ({dup}/{n}): removing them (24 fps picture)")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", SRC, "-vf", "decimate", "-an", "-c:v", "libx264", "-crf", "12", "-preset", "fast", out])
    open(key, "w").write(k); return out

def render_video(cuts, timeline, talk, st, wav, out):
    """Every output frame is taken from the source with sub-pixel accuracy (no wobble), so zooms glide.
    - A cut that would show a split second of another camera angle at its end (or start) switches picture at the
      camera change instead, and the neighbouring cut's picture fills the gap (J-cut / L-cut); her audio stays whole.
      If the neighbour can't fill it cleanly, the last clean frame holds for that moment.
    - Zoom: a steady push at one speed through every cut (zoom_move.speed per second), framing alternating by zoom_pattern.
    - Upscale: Lanczos resize from the source, then st['enhance'] (light denoise + sharpen), the grade and the vignette."""
    import cv2, numpy as np
    W, H = st["size"]; fps = st["fps"]; zm = st.get("zoom_move") or {}; speed = zm.get("speed", 0)
    FL = st.get("flash_max", 0.5); SC = scene_changes(st.get("scene_threshold", 0.25)); fr = 1 / fps
    win = [(c["_s"], c["_e"]) for c in cuts]
    clean = lambda a, b: not any(a - fr <= x <= b + fr for x in SC)
    Z = [c.get("zoom", st["zoom_pattern"][i % len(st["zoom_pattern"])]) * ZMIN for i, c in enumerate(cuts)]
    plan_notes = []
    cap = cv2.VideoCapture(clean_source()); sfps = cap.get(cv2.CAP_PROP_FPS) or fps
    def get(idx):
        idx = max(0, idx)
        if idx not in cache:
            if cache.get("_pos") != idx: cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ok, f = cap.read(); cache["_pos"] = idx + 1
            if not ok: return cache.get(max([k for k in cache if isinstance(k, int)], default=None))
            for k in [k for k in cache if isinstance(k, int) and abs(k - idx) > 3]: del cache[k]
            cache[idx] = f
        return cache[idx]
    MS = st.get("min_speed", 0.93)   # stretching her picture below ~93% speed starts to show (Kurt, Dec 18: no visible slow-down)
    spoken = lambda a, b: [w for w in WORDS if a - 0.02 <= (w[1] + w[2]) / 2 <= b + 0.02]
    def source_for(i, tau):   # -> (source time, blend)
        s, e = win[i]; src = s + tau; ws = spoken(s, e)
        if src >= e:   # under the hearts, after her last breath: her own picture keeps moving if the camera stays on her
            return (min(src, SDUR - 0.1) if clean(e, src) else e - 3 * fr), False
        tail = [x for x in SC if e - st.get("tail_window", 1.2) <= x < e and x > s + 0.5]
        if tail:   # the camera leaves her before this cut ends
            cpic = tail[0] - 3 * fr; w_end = ws[-1][2] if ws else s
            if w_end > cpic:   # she's still talking: stretch her picture over the whole cut (a few %, invisible) so the word lands on her
                sp = max(MS, (cpic - s) / (w_end - s)); switch = s + (cpic - s) / sp
            else: sp, switch = 1.0, cpic
            if src < switch: return s + (src - s) * sp, sp < 0.999
            return cpic, False
        head = [x for x in SC if s < x <= s + FL and x < e - 0.5]
        if head:   # the camera comes to her just after this cut starts
            cpic = head[-1] + 3 * fr; w0 = ws[0][1] if ws else e
            if w0 < cpic: sp = max(MS, (e - cpic) / (e - w0)); switch = e - (e - cpic) / sp
            else: sp, switch = 1.0, cpic
            if src >= switch: return cpic + (src - switch) * sp, sp < 0.999
            return cpic, False
        return src, False
    for i in range(len(cuts)):
        s, e = win[i]
        for x in SC:
            if e - FL <= x < e or s < x <= s + FL: plan_notes.append(f"cut {i+1}: camera change at {x:.2f}s handled")
    for m in sorted(set(plan_notes)): print("  " + m)
    cache = {}
    def frame(t, blend=False):   # blend = slow motion: mix the two nearest frames so it glides instead of stuttering
        pos = t * sfps
        if not blend: return get(int(pos + 0.5 + 1e-3))
        i0 = int(pos); a = pos - i0; f0 = get(i0)
        if a < 0.1 or any(i0 / sfps - fr <= x <= (i0 + 1) / sfps + 2 * fr for x in SC): return f0   # never mix in a frame from across a camera change (ghost frame, Kurt Dec 18)
        f1 = get(i0 + 1); return f0 if f1 is None else cv2.addWeighted(f0, 1 - a, f1, a, 0)
    vf = ",".join(x for x in [st.get("enhance"), st["grade"], st.get("vignette"), "format=yuv420p"] if x)
    if st.get("true_color"): vf = "scale=out_color_matrix=bt601:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p," + vf   # no rounding loss
    enc = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                            "-r", str(fps), "-i", "-", "-i", wav, "-vf", vf, "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "14",
                            "-preset", "medium", "-c:a", "pcm_s16le", "-shortest", out], stdin=subprocess.PIPE)
    starts = [int(round(o0 * fps)) for (_, o0, _) in timeline] + [int(round(talk * fps))]
    fh = st["face_height"]; rep, last, held = [0], [-1], []
    DBG = open(os.environ["YTS_DEBUG_IDX"], "w") if os.environ.get("YTS_DEBUG_IDX") else None   # debug: one line per output frame
    small = {}
    def same_pic(a, b):   # True when two source frames show the same picture (no movement at all)
        for k in (a, b):
            if k not in small:
                f = get(k)
                if f is None: return False
                small[k] = cv2.cvtColor(cv2.resize(f, (f.shape[1] // 8, f.shape[0] // 8), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        if len(small) > 16:
            for k in sorted(small)[:-8]: del small[k]
        return a in small and b in small and float(cv2.absdiff(small[a], small[b]).mean()) < st.get("same_pic_diff", 0.12)   # a true repeat measures ~0.06, a still-but-live picture >= 0.18 (J0015 B stuttered at 0.35)
    for i in range(len(cuts)):
        for f in range(starts[i], starts[i + 1]):
            tau = (f - starts[i]) * fr; j = i
            src, slow_mo = source_for(i, tau)
            idx = int(src * sfps + 0.5 + 1e-3) if not slow_mo else -2 - f   # half-frame cut points: always round the same way (round() flipped: stutter, J0013/J0015)
            if f == starts[i] and not slow_mo and idx == last[0]: src += 1 / sfps; idx += 1   # a cut never opens on the picture the last one ended on
            same = not slow_mo and (idx == last[0] or (idx == last[0] + 1 and same_pic(idx, last[0])))   # two source frames can hold one picture (left after decimate, J0008)
            if same and rep[0] >= 1: src += 1 / sfps; idx += 1; same = idx == last[0] + 1 and same_pic(idx, last[0])   # a picture would show a 3rd time: step on
            rep[0] = rep[0] + 1 if same else 0; last[0] = idx
            if DBG: DBG.write(f"{f} cut{i} tau={tau:.3f} src={src:.4f} idx={idx} slow={slow_mo} same={same}\n")
            if rep[0] == 2: held.append(f / fps)   # 24 -> 30 fps shows some pictures twice (normal); 3 times = a visible hold
            img = frame(src, slow_mo)
            z = Z[j] * (1 + speed * tau)
            fx, fy = cuts[j].get("face") or cuts[j].get("_face") or FACE
            w, h = SW / z, SH / z; cx = min(max(fx - w / 2, 0), SW - w); cy = min(max(fy - h * fh, 0), SH - HIDE - h)
            k = W / w; M = np.float32([[k, 0, -cx * k], [0, k, -cy * k]])
            enc.stdin.write(cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).tobytes())
    enc.stdin.close(); enc.wait(); cap.release()
    if held:   # QC reads this: the same source frame shown twice in a row = picture slowed or held while she talks
        spans = []
        for t in held:
            if spans and t - spans[-1][1] < 0.15: spans[-1][1] = t
            else: spans.append([t, t])
        print("  PICTURE SLOWED/HELD at " + ", ".join(f"{a:.2f}-{b + 2 / fps:.2f}s" for a, b in spans) + " (check: no frozen picture while she talks)")

# ---------- render one version ----------
def render(vk, ver):
    t0 = time.time()
    st = load_style(ver.get("style", "house"), ver.get("style_overrides"))
    if R.get("watermark") and R["watermark"] in st["watermark"].get("caption_y", {}): st["caption"]["y"] = st["watermark"]["caption_y"][R["watermark"]]   # captions rest just above the mark (Kurt, Dec 23)
    W, H = st["size"]; fps = st["fps"]
    name = f"{R['job']} v{R.get('round', 1)}{vk}"
    timeline, o, af = [], 0.0, []
    for i, c in enumerate(ver["cuts"]):
        s, e = snap(c, st.get("breath", 0.35))
        if not c.get("exact"):   # the camera leaves her in the breath (or during her last word): end the cut there, no cutaway needed (Kurt, Dec 18)
            sc = scene_changes(st.get("scene_threshold", 0.25)); ws = [w for w in WORDS if s - 0.02 <= (w[1] + w[2]) / 2 <= e + 0.02]
            if ws:
                tl = [x for x in sc if ws[-1][1] < x < e]
                if tl: e = max(ws[-1][2] + 0.06, tl[0] - 1 / fps) if tl[0] >= ws[-1][2] else ws[-1][2] + 0.06
                hd = [x for x in sc if s < x < ws[0][2]]
                if hd: s = min(ws[0][1] - 0.06, hd[-1] + 1 / fps) if hd[-1] <= ws[0][1] else ws[0][1] - 0.06
        c["_s"], c["_e"] = s, e; dur = e - s
        voice = ""
        if c.get("speaker") == "client":
            cv = st["client_voice"]; voice = f",rubberband=pitch={cv['pitch']}:formant={cv['formant']}" + (f",{cv['extra']}" if cv.get('extra') else '')
        af.append(f"[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo"
                  f"{voice},afade=t=in:d=0.02,afade=t=out:st={max(0, dur-0.04):.3f}:d=0.04[a{i}]")
        timeline.append((c, o, s)); o += dur
    n = len(ver["cuts"]); vfx = st.get("voice_fx")
    talkwav = os.path.join(TMP, f"{vk}_talk.wav")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", SRC, "-filter_complex",
         ";".join(af) + ";" + "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1" + (f",{vfx}" if vfx else "") + "[a]",
         "-map", "[a]", "-c:a", "pcm_s16le", talkwav])
    base = os.path.join(TMP, f"{vk}_base.mov")
    # Ending (Kurt, Dec 18): the hearts play ON TOP of her last sentence, over its own picture; nothing is added after it.
    last = ver["cuts"][-1]; lw = [w for w in WORDS if last["_s"] - 0.02 <= (w[1] + w[2]) / 2 <= last["_e"] + 0.02]
    last_word = timeline[-1][1] + ((lw[-1][2] if lw else last["_e"]) - last["_s"])   # when her last word ends, in reel time
    cov_t = COVER * st.get("heart_speed", 0.75) if GS else 0
    T_cover = max(o, last_word + st.get("heart_cover_after", 0.3))   # hearts fully cover only after her last word has finished
    T0e = max(timeline[-1][1], T_cover - cov_t)   # and never start before her last sentence's own shot
    T_cover = T0e + cov_t
    pic = max(o, T_cover) + 0.1
    padded = os.path.join(TMP, f"{vk}_talkpad.wav")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", talkwav, "-af", f"apad=whole_dur={pic:.3f}", padded])
    render_video(ver["cuts"], timeline, pic, st, padded, base)
    talk = o
    if GS:   # hearts transition: keyed over the reel; fully covers heart_cover_after s after her last word
        hs = st.get("heart_speed", 0.75); _, _, gd = probe(GS); cov = COVER * hs
        if st.get("hearts_cover_at_end"): T0 = T0e; tail = T0e + cov - talk   # hearts sweep in over her last sentence; fully cover heart_cover_after s after her last word
        else: tail = st.get("heart_cover_after", 0.3); T0 = talk + tail - cov
        total = T0 + cov + (gd - COVER)
    else:
        _, _, ecd = probe(ENDCARD); tail = 0.0; T0 = talk - st["endcard_fade"]; total = talk + ecd - st["endcard_fade"]
    lim = R.get("max_len", MAX_LEN)   # one job only, when Kurt asks for the whole video (J0018)
    if total > lim + 0.05:
        sys.exit(f"STOP: {name} would be {total:.1f} s; the limit is {lim:.0f} s with the end card. Cut {total - lim:.1f} s of talk.")
    if st["retouch"]["on"] and not a.no_retouch:
        rt = os.path.join(TMP, f"{vk}_retouch.mov"); nf, hits = retouch(base, rt, st)
        print(f"  retouch: face found in {hits}/{nf} frames"); base = rt
    edt = (ver.get("title") or {}).get("key")   # editorial title (Dec 20): drawn as a PNG, captions keep the ASS path
    if edt:
        tpng = os.path.join(TMP, f"{vk}_title.png"); lay, sx = title_png(base, ver["title"], st, tpng)
        print(f"  title: editorial layout {lay}, pop line centred at x={sx}")
        ver = dict(ver); ver["title"] = None
    behind = bool(st["title"].get("behind_head")) and bool((ver.get("title") or {}).get("line1")) and not (ver.get("title") or {}).get("in_front")   # in_front (Kurt, Dec 19, J0006): caps drawn over her hair when her head sits too high for behind-head
    assf = os.path.join(TMP, f"{vk}.ass"); open(assf, "w", encoding="utf8").write(build_ass(st, ver, timeline, talk, "captions" if behind else "all", hold_last=tail))
    if behind:
        tlife = (ver.get("title") or {}).get("hold", st["title"]["hold"]) + 0.2
        matte = os.path.join(TMP, f"{vk}_matte.mp4"); nm, htop = person_matte(base, matte, tlife, st)
        tassf = os.path.join(TMP, f"{vk}_title.ass"); open(tassf, "w", encoding="utf8").write(build_ass(st, ver, timeline, talk, "title", head_top=htop))
        print(f"  title behind head: matte for {nm} frames, head top at y={htop}")
        open(assf, "w", encoding="utf8").write(build_ass(st, ver, timeline, talk, "captions", hold_last=tail, head_top=htop))   # captions (+ script line in front) now that her head is known
    mus = ver.get("music") or R.get("music") or {}
    mfile = music_file(mus.get("file"))
    # audio: talk + end card, cross-faded, then 2-pass loudness to the style target
    fd = st["endcard_fade"]; mix = os.path.join(TMP, f"{vk}_mix.wav")
    if mfile:   # music bed under the talk, ducked under her voice, then carried on (louder) under the end card instead of the card's own music
        mx = st.get("mix", {}); mv = mus.get("volume", mx.get("music", 0.22)); ov = mus.get("outro_volume", mx.get("outro", 0.5)); ms = mus.get("start", 0)
        if "peak" in mus: ms = max(0.0, mus["peak"] - T0)   # Kurt, Dec 20: the chorus peak lands on the cut into the end card
        agraph = ("[0:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur=" + f"{total:.3f}" + ",asplit[x0][sc];"
                  f"[1:a]atrim=start={ms}:duration={total:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,"
                  f"volume='if(lt(t,{T0:.3f}),{mv},{mv}+({ov}-{mv})*min(1,(t-{T0:.3f})/1.0))':eval=frame,"
                  f"afade=t=in:d=0.5,afade=t=out:st={max(0, total - 1.5):.3f}:d=1.5[mu];"
                  f"[mu][sc]sidechaincompress=threshold={mx.get('duck_threshold', 0.03)}:ratio={mx.get('duck_ratio', 8)}:attack=15:release=350[md];"
                  "[x0][md]amix=inputs=2:normalize=0:duration=first[m]")
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", base, "-i", mfile, "-filter_complex", agraph, "-map", "[m]", mix])
        print(f"  music: {os.path.basename(mfile)} from {ms}s at {mv}, outro at {ov} (end card's own music replaced)")
    elif GS:   # no music: talk, then silence under the card (the green-screen files have no sound)
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", base, "-af", f"aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur={total:.3f}", mix])
    else:
        run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", base, "-i", ENDCARD, "-filter_complex",
             "[0:a]aformat=sample_rates=48000:channel_layouts=stereo[x];[1:a]aformat=sample_rates=48000:channel_layouts=stereo[y];"
             f"[x][y]acrossfade=d={fd}[m]", "-map", "[m]", mix])
    meas = subprocess.run(["ffmpeg", "-hide_banner", "-i", mix, "-af", f"loudnorm=I={st['loudness']}:TP=-1.5:LRA=11:print_format=json",
                           "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(meas[meas.rfind("{"):meas.rfind("}") + 1])
    ln = (f"loudnorm=I={st['loudness']}:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
          "aresample=192000,alimiter=limit=0.79:attack=1:release=50:level=false,aresample=48000")   # true-peak safety: linear loudnorm can't lower peaks, so cap at -2 dBFS (oversampled) and stay under -1 after AAC
    out = os.path.join(OUT, name + ".mp4")
    if behind:   # base -> title -> her (cut out by the matte) on top -> captions
        front = (f"[0:v]fps={fps},settb=AVTB,format=yuv420p,split[b1][b2];"
                 f"[b1]ass='{fpath(tassf)}':fontsdir='{fpath(FONTS)}'[tl];"
                 f"[3:v]fps={fps},settb=AVTB,scale={W}:{H},format=gray[mt];[b2][mt]alphamerge[ps];"
                 f"[tl][ps]overlay=eof_action=pass:format=auto,ass='{fpath(assf)}':fontsdir='{fpath(FONTS)}',format=yuv420p[t];")
    elif edt:   # captions, then the title PNG fades/rises in and out on top
        tt = st["title"]; th = tt["hold"]; fi = tt["fade"]; fo = tt["fade_out"]; ri = tt["rise"]
        front = (f"[0:v]fps={fps},settb=AVTB,ass='{fpath(assf)}':fontsdir='{fpath(FONTS)}'[c0];"
                 f"[3:v]fps={fps},format=rgba,trim=end={th:.3f},fade=t=in:st=0:d={fi}:alpha=1,fade=t=out:st={th - fo:.3f}:d={fo}:alpha=1[tp];"
                 f"[c0][tp]overlay=x=0:y='{ri}*max(0\\,1-t/{fi})':eof_action=pass:format=auto,format=yuv420p[t];")
    else:
        front = f"[0:v]fps={fps},settb=AVTB,ass='{fpath(assf)}':fontsdir='{fpath(FONTS)}',format=yuv420p[t];"
    wm = R.get("watermark"); wmin = []   # solo reels only (Kurt, Dec 23): "bottom" or "top"; under the hearts and the end card
    if wm:
        w = st["watermark"]; wmin = ["-i", w["file"]]; wi = 4 if behind or edt else 3
        if wm not in w["y"]: sys.exit(f"STOP: watermark must be one of {list(w['y'])}, not '{wm}'.")
        front = front[:-4] + "[tw];" + (f"[{wi}:v]format=rgba,crop={w['crop']},scale={w['width']}:-1:flags=lanczos,colorchannelmixer=aa={w['opacity']}[wm];"
                 f"[tw][wm]overlay=x=(W-w)/2:y={w['y'][wm]}-h/2:format=auto,format=yuv420p[t];")
    if st.get("true_color"):   # our intermediates are BT.601; the reel is labelled BT.709 (= a green cast). Convert properly. Off in house style until Kurt says so (J0018, Dec 23)
        assert front.count("[0:v]") == 1
        front = front.replace("[0:v]", "[0:v]scale=in_color_matrix=bt601:in_range=tv:out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int+full_chroma_inp,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709,")
    if GS:   # her last frame holds under the hearts; hearts sped up, keyed, then the card plays out
        vgraph = (front +
                  f"[t]tpad=stop_mode=clone:stop_duration={total - talk + 0.1:.3f}[tp];"
                  f"[1:v]scale={W}:{H},fps={fps},setsar=1,format=yuv420p,split[g1][g2];"
                  f"[g1]trim=end={COVER:.3f},setpts=(PTS-STARTPTS)*{hs}[gw];[g2]trim=start={COVER:.3f},setpts=PTS-STARTPTS[gr];"
                  f"[gw][gr]concat=n=2:v=1:a=0,fps={fps},chromakey={GKEY}:0.14:0.04,format=gbrap,despill=type=green:mix=0.5,format=yuva420p,setpts=PTS+{T0:.3f}/TB[gk];"
                  f"[tp][gk]overlay=eof_action=repeat:format=auto,trim=end={total:.3f},format=yuv420p[v];[2:a]{ln},aresample=48000,atrim=end={total:.3f}[a]")
    else:
        vgraph = (front +
              f"[1:v]scale={W}:{H},fps={fps},setsar=1,settb=AVTB,format=yuv420p[c];"
              f"[t][c]xfade=transition=fade:duration={fd}:offset={talk - fd:.3f}[v];[2:a]{ln},aresample=48000[a]")
    fx = R.get("outro_fx"); fxin = []   # seasonal, off unless the recipe asks: "snow" over the end card only (Kurt, Dec 23: Christmas reels)
    if fx:
        fxin = ["-i", st["outro_fx"][fx]]; xi = 3 + (1 if behind or edt else 0) + (1 if wm else 0); xs = T0 + 0.6 * cov_t
        assert vgraph.count("[v];") == 1
        vgraph = vgraph.replace("[v];", "[v0];") + (f";color=white:s={W}x{H}:r={fps}:d={total - xs:.3f},scale=out_range=tv:out_color_matrix=bt709,format=yuv420p,setparams=range=tv:colorspace=bt709[xw];[{xi}:v]fps={fps},scale={W}:{H},trim=end={total - xs:.3f},"
                  f"fade=t=in:st=0:d=0.8,format=gray[xm];[xw][xm]alphamerge,setparams=range=tv:colorspace=bt709,setpts=PTS-STARTPTS+{xs:.3f}/TB[xs];[v0][xs]overlay=eof_action=pass:format=auto,scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709[v]")
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", base, "-i", GS or ENDCARD, "-i", mix] + (["-i", matte] if behind else []) + (["-loop", "1", "-t", f"{st['title']['hold'] + 0.5:.2f}", "-i", tpng] if edt and not behind else []) + wmin + fxin + ["-filter_complex", vgraph,
         "-map", "[v]", "-map", "[a]", "-map_metadata", "-1", "-map_chapters", "-1", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
    # contact sheet for QC
    sheet = os.path.join(OUT, name + " sheet.jpg"); _, _, d = probe(out)
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", out, "-vf",
         f"fps={12/d:.5f},scale=270:-2,tile=6x2", "-frames:v", "1", sheet])
    print(f"{name}: {d:.1f}s ({talk:.1f}s talk + end card '{offer}') in {time.time()-t0:.0f}s -> {out}")
    return out

FACE = face_center(); print(f"face at {FACE[0]:.0f},{FACE[1]:.0f} in a {SW}x{SH} source")
for vk, ver in R["versions"].items():
    if a.only and vk != a.only: continue
    render(vk, ver)
if not a.keep:
    for f in os.listdir(TMP):
        try: os.remove(os.path.join(TMP, f))
        except OSError: pass
    try: os.rmdir(TMP)
    except OSError: pass
