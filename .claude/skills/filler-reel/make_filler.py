#!/usr/bin/env python3
"""Filler reel: a short clip of Coach Vee with a big hook text on top. The Instagram caption carries the message.

usage:  python make_filler.py RECIPE.json [--out DIR] [--only A B]

Everything about a job lives in its RECIPE (one JSON file per job, e.g. S:/yt-shorts/review/J0002/recipe.json).
Everything about a look lives in a STYLE file (styles/<name>.json next to this script).
To change how a video looks, edit the style. To change one video, edit its recipe and bump "round".
See SKILL.md for every field.
"""
import argparse, copy, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.environ.get("YTS_ENGINE", "S:/yt-shorts")
FONTS = os.environ.get("YTS_FONTS", os.path.join(ENGINE, "cache", "fonts"))
W, H, FPS = 1080, 1920, 30


def load_style(name):
    path = os.path.join(HERE, "styles", f"{name}.json")
    if not os.path.exists(path):
        have = sorted(f[:-5] for f in os.listdir(os.path.join(HERE, "styles")) if f.endswith(".json"))
        sys.exit(f"Style '{name}' not found. Styles available: {', '.join(have)}")
    return json.load(open(path, encoding="utf-8"))


def ass_color(hex_, opacity=1.0):
    """'#RRGGBB' + opacity (0-1) -> ASS &HAABBGGRR."""
    h = hex_.lstrip("#"); r, g, b = h[0:2], h[2:4], h[4:6]
    return "&H" + f"{round(255 * (1 - opacity)):02X}{b}{g}{r}".upper()


def fpath(p):
    """Escape a path for an ffmpeg filter argument (Windows drive colon included)."""
    return p.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def probe(video):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip().split(",")
    return int(out[0]), int(out[1])


def segments(r):
    """List of (start, end, crop[w,h,x,y]). Follows camera cuts if the recipe names a podcast workdir."""
    s, e = float(r["start"]), float(r["end"])
    if r.get("workdir"):  # podcast footage: use the engine's camera map so the frame stays on Coach Vee
        sys.path.insert(0, os.path.join(ENGINE, "skill", "scripts"))
        from shots import runs_in
        crops = json.load(open(os.path.join(r["workdir"], "cameras.json")))["crops"]
        return [(a, b, crops.get(str(cl), crops["default"])) for a, b, cl in runs_in(r["video"], s, e, r["workdir"])]
    if r.get("crop"):
        return [(s, e, r["crop"])]
    vw, vh = probe(r["video"])  # plain footage: centre crop to 9:16, shifted by x_center (0 = left, 1 = right)
    if vw / vh > W / H:
        cw = int(vh * W / H) // 2 * 2; x = int((vw - cw) * float(r.get("x_center", 0.5)))
        return [(s, e, [cw, vh, x, 0])]
    ch = int(vw * H / W) // 2 * 2
    return [(s, e, [vw, ch, 0, int((vh - ch) * float(r.get("y_center", 0.5)))])]


def write_ass(path, r, st, dur):
    align = {"top": 8, "middle": 5, "bottom": 2}[st.get("position", "top")]
    box = st.get("box")
    def style_line(name, font, size, color, bold, italic, boxed, outline, shadow):
        if boxed:  # opaque box behind each line, in the box colour
            bc = ass_color(box["color"], box.get("opacity", 1.0))
            return (f"Style: {name},{font},{size},{ass_color(color)},&H00FFFFFF,{bc},{bc},{-1 if bold else 0},{-1 if italic else 0},"
                    f"0,0,100,100,{st.get('spacing', 0)},0,3,{box.get('padding', 18)},0,{align},{st['side_margin']},{st['side_margin']},{st['margin_v']},1")
        return (f"Style: {name},{font},{size},{ass_color(color)},&H00FFFFFF,{ass_color(st.get('outline_color', '#000000'))},"
                f"{ass_color('#000000', st.get('shadow_opacity', 0.6))},{-1 if bold else 0},{-1 if italic else 0},"
                f"0,0,100,100,{st.get('spacing', 0)},0,1,{outline},{shadow},{align},{st['side_margin']},{st['side_margin']},{st['margin_v']},1")
    hook = r["hook"].replace("\n", "\\N")
    sub = r.get("sub", st.get("default_sub", ""))
    if st.get("uppercase", True):
        hook = hook.upper(); sub = sub.upper()
    text = hook
    if sub:
        gap = st.get("sub_gap", 18)
        text += f"\\N{{\\fs{gap}}} \\N{{\\rSub}}{sub}"
    fade = int(st.get("text_fade_in_ms", 250))
    lines = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "",
             "[V4+ Styles]",
             "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, "
             "StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
             style_line("Hook", st["font"], st["size"], st["color"], st.get("bold", False), st.get("italic", False), bool(box),
                        st.get("outline", 0), st.get("shadow", 0)),
             style_line("Sub", st.get("sub_font", st["font"]), st.get("sub_size", 40), st.get("sub_color", st["color"]),
                        st.get("sub_bold", False), st.get("sub_italic", False), bool(box) and st.get("sub_boxed", True),
                        st.get("outline", 0), st.get("shadow", 0)),
             "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
             f"Dialogue: 0,0:00:00.00,{int(dur//3600)}:{int(dur%3600//60):02d}:{dur%60:05.2f},Hook,,0,0,0,,{{\\fad({fade},0)}}{text}"]
    open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")


def build(r, out_dir, label):
    st = load_style(r["style"])
    st.update(r.get("style_overrides", {}))  # one-off changes for this video only, e.g. {"margin_v": 200}
    segs = segments(r)
    dur = sum(e - s for s, e, _ in segs)
    os.makedirs(out_dir, exist_ok=True)
    of = os.path.join(out_dir, f"{label}.mp4")
    assf = os.path.join(out_dir, f"{label}.ass")
    write_ass(assf, r, st, dur)

    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
    for s, e, _ in segs:
        cmd += ["-ss", f"{s:.3f}", "-t", f"{e - s:.3f}", "-i", r["video"]]
    audio = r.get("audio", st.get("audio", "original"))
    n = len(segs); fc = []
    for i, (s, e, (cw, chh, x, y)) in enumerate(segs):
        fc.append(f"[{i}:v]crop={cw}:{chh}:{x}:{y},scale={W}:{H}:flags=lanczos,setsar=1,fps={FPS},format=yuv420p[v{i}]")
        if audio == "original":
            fc.append(f"[{i}:a]aresample=48000,afade=t=in:d=0.03,afade=t=out:st={max(0, e - s - 0.04):.3f}:d=0.04[a{i}]")
    if audio == "original":
        fc.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[cv][ca]")
    else:
        fc.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[cv]")

    chain = "[cv]"
    zoom = float(st.get("zoom", 0))
    if zoom > 0:  # slow push-in over the whole clip (upscaled first so the motion is smooth)
        frames = max(1, int(dur * FPS))
        fc.append(f"{chain}scale={W*2}:{H*2},zoompan=z='1+{zoom}*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                  f":d=1:s={W}x{H}:fps={FPS}[zv]"); chain = "[zv]"
    if float(st.get("darken", 0)) > 0:
        fc.append(f"{chain}drawbox=x=0:y=0:w=iw:h=ih:color=black@{float(st['darken'])}:t=fill[dv]"); chain = "[dv]"
    vf = f"ass='{fpath(assf)}'" + (f":fontsdir='{fpath(FONTS)}'" if os.path.isdir(FONTS) else "")
    fc.append(f"{chain}{vf}[ov]")

    if audio == "original":
        fc.append("[ca]loudnorm=I=-14:TP=-1.5:LRA=11[oa]"); amap = "[oa]"
    elif isinstance(audio, dict) and audio.get("music"):
        cmd += ["-i", audio["music"]]
        vol = float(audio.get("volume", 0.6)); ms = float(audio.get("start", 0))
        fc.append(f"[{n}:a]atrim={ms:.3f}:{ms + dur:.3f},asetpts=PTS-STARTPTS,volume={vol},afade=t=out:st={max(0, dur - 1):.3f}:d=1,aresample=48000[oa]"); amap = "[oa]"
    else:  # "mute": silent track (Instagram audio gets added in the app when posting)
        cmd += ["-f", "lavfi", "-t", f"{dur:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]; amap = f"{n}:a"
    cmd += ["-filter_complex", ";".join(fc), "-map", "[ov]", "-map", amap,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "aac", "-b:a", "192k",
            "-t", f"{dur:.3f}", "-movflags", "+faststart", of]
    offer = r.get("offer")
    card = endcard_for(offer) if offer else None   # checked before rendering: a missing card stops the job
    body = of[:-4] + "_body.mp4" if card else of
    cmd[-1] = body
    subprocess.run(cmd, check=True)
    total = dur
    if card:
        if isinstance(card, dict):   # hearts green-screen card (offer has no plain card)
            total = add_hearts(body, card, dur, of, audio)
        else:
            total = add_endcard(body, card, dur, of, float(st.get("endcard_fade", 0.4)))
        os.remove(body)
    print(f"OK {label}: {total:.1f}s ({dur:.1f}s + end card '{offer}'), style '{r['style']}', {n} camera run(s) -> {of}"
          if card else f"OK {label}: {dur:.1f}s, style '{r['style']}', {n} camera run(s), NO end card (recipe has no offer) -> {of}")
    if dur < 5 or dur > 60:
        print(f"  WARNING: length {dur:.1f}s; filler reels usually run 6-15 s")


def endcard_for(offer):
    """The offer's end card from the talking-reel offers.json. Strict: unknown offer or missing file stops the job."""
    offers = json.load(open(os.path.join(HERE, "..", "talking-reel", "offers.json"), encoding="utf-8"))
    if offer not in offers["offers"]:
        sys.exit(f"STOP: unknown offer '{offer}'. Known: {', '.join(offers['offers'])}")
    o = offers["offers"][offer]
    path = os.path.join(offers["brand_kit"], o["endcard"])
    if os.path.exists(path):
        return path
    gs = os.path.join(offers["brand_kit"], o["transition"]) if o.get("transition") else None
    if gs and os.path.exists(gs):   # the hearts card alone is enough when the offer has one (Kurt, Dec 16)
        return {"path": gs, "cover": float(o.get("cover_at", 1.43)),
                "key": o.get("greenscreen_key", offers.get("greenscreen_key", "0x00B040"))}
    sys.exit(f"STOP: no end card for '{offer}' at {path}. Ask Kurt to add it to Drive 4 BRAND KIT/End cards.")


def add_hearts(body, card, dur, out, audio, hs=0.75):
    """Hearts green-screen card keyed over the last frame (wipe sped up like the talking reels), then the card plays out.
    Music keeps playing under the card; otherwise the body's sound is padded with silence. Loudness -14 LUFS."""
    gd = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", card["path"]],
                              capture_output=True, text=True).stdout.strip())
    cover = card["cover"]; cov = cover * hs; t0 = max(0.0, dur - cov); total = t0 + cov + (gd - cover)
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", body, "-i", card["path"]]
    fc = (f"[0:v]fps={FPS},settb=AVTB,format=yuv420p,tpad=stop_mode=clone:stop_duration={total - dur + 0.1:.3f}[tp];"
          f"[1:v]scale={W}:{H},fps={FPS},setsar=1,format=yuv420p,split[g1][g2];"
          f"[g1]trim=end={cover:.3f},setpts=(PTS-STARTPTS)*{hs}[gw];[g2]trim=start={cover:.3f},setpts=PTS-STARTPTS[gr];"
          f"[gw][gr]concat=n=2:v=1:a=0,fps={FPS},chromakey={card['key']}:0.14:0.04,format=gbrap,despill=type=green:mix=0.5,"
          f"format=yuva420p,setpts=PTS+{t0:.3f}/TB[gk];"
          f"[tp][gk]overlay=eof_action=pass:format=auto,trim=end={total:.3f},format=yuv420p[v];")
    if isinstance(audio, dict) and audio.get("music"):
        ms = float(audio.get("start", 0)); vol = float(audio.get("volume", 0.6))
        cmd += ["-i", audio["music"]]
        fc += (f"[2:a]atrim={ms:.3f}:{ms + total:.3f},asetpts=PTS-STARTPTS,volume={vol},"
               f"afade=t=out:st={max(0, total - 1.5):.3f}:d=1.5,aresample=48000,aformat=channel_layouts=stereo[m];")
    else:
        fc += f"[0:a]aresample=48000,aformat=channel_layouts=stereo,apad=whole_dur={total:.3f}[m];"
    fc += "[m]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]"
    cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    return total


def add_endcard(body, card, dur, out, fd):
    """Cross-fade the body into the offer's end card (video and audio), loudness -14 LUFS."""
    has_a = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                            "-of", "csv=p=0", card], capture_output=True, text=True).stdout.strip() != ""
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", body, "-i", card]
    ca = "[1:a]"
    if not has_a:
        cmd += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]; ca = "[2:a]"
    cd = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", card],
                              capture_output=True, text=True).stdout.strip())
    fc = (f"[0:v]fps={FPS},settb=AVTB,format=yuv420p[x];"
          f"[1:v]scale={W}:{H}:flags=lanczos,fps={FPS},setsar=1,settb=AVTB,format=yuv420p[y];"
          f"[x][y]xfade=transition=fade:duration={fd}:offset={dur - fd:.3f}[v];"
          f"[0:a]aresample=48000,aformat=channel_layouts=stereo[p];{ca}aresample=48000,aformat=channel_layouts=stereo[q];"
          f"[p][q]acrossfade=d={fd}[m];[m]loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    total = dur + cd - fd
    cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.3f}", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)
    return total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("recipe")
    ap.add_argument("--out", help="output folder (default: the recipe's folder)")
    ap.add_argument("--only", nargs="*", help="only these versions, e.g. --only B")
    a = ap.parse_args()
    base = json.load(open(a.recipe, encoding="utf-8"))
    out_dir = a.out or os.path.dirname(os.path.abspath(a.recipe))
    rnd = base.get("round")
    stem = base["name"] + (f" v{rnd}" if rnd else "")
    versions = base.pop("versions", None) or {"": {}}
    for key, overrides in versions.items():
        if a.only and key not in a.only:
            continue
        r = copy.deepcopy(base); r.update(overrides)
        if r.get("offer"):
            endcard_for(r["offer"])  # fail fast, before any rendering
        build(r, out_dir, stem + key)


if __name__ == "__main__":
    main()
