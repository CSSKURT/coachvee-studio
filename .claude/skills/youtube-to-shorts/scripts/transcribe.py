#!/usr/bin/env python3
"""Timestamped transcript for a long video/audio file.

Coarse pass (whole file, ~25 s chunks, resumable):
    transcribe.py WORKDIR --media video.mp4 --lang tl [--budget 150]
    -> WORKDIR/transcript.jsonl (one chunk per line) and, when finished, transcript.json
Fine pass (short phrases with tight timestamps, for chosen windows only):
    transcribe.py WORKDIR --windows 2880-2945,1450-1520 --lang tl
    -> WORKDIR/fine.json  {"2880-2945": [[start, end, text], ...], ...}
A caption file instead of Whisper (.vtt or .srt):
    transcribe.py WORKDIR --vtt captions.vtt   -> transcript.json

--lang: Whisper language code (tl = Tagalog/Taglish, en, es, ...). Use "" for auto-detect.
--budget: stop after N seconds and print PARTIAL; re-run the same command to continue.
          Use it when your shell has a per-call time limit.
Whisper always encodes a 30 s window, so cost is per chunk, not per second of audio:
~4 s/chunk on a normal x86 CPU, 20-70 s/chunk on some ARM VMs. If the first chunks
report > 15 s each, move WORKDIR/audio16k.wav to a faster machine and run there.
"""
import argparse, json, os, re, subprocess, sys, time

T0 = time.time()
ap = argparse.ArgumentParser()
ap.add_argument("workdir"); ap.add_argument("--media"); ap.add_argument("--lang", default="tl")
ap.add_argument("--budget", type=float, default=1e9); ap.add_argument("--windows"); ap.add_argument("--vtt")
ap.add_argument("--threads", type=int, default=int(os.environ.get("YTS_THREADS") or os.cpu_count() or 2))  # YTS_THREADS: set in yts.sh (6 = fastest on this PC's i5-14400F)
ap.add_argument("--chunk", type=float, default=25.0)
a = ap.parse_args()
W = a.workdir; os.makedirs(W, exist_ok=True)
CACHE = os.environ.get("YTS_CACHE", os.path.expanduser("~/.cache/yt-shorts"))
SR = 16000

def ts(t): return f"{int(t//60)}:{int(t%60):02d}"

# ---------- YouTube VTT -> transcript.json ----------
if a.vtt:
    def sec(x):
        p = x.replace(",", ".").split(":"); p = [float(v) for v in p]
        return p[0]*3600+p[1]*60+p[2] if len(p) == 3 else p[0]*60+p[1]
    cues, cur = [], None
    for line in open(a.vtt, encoding="utf-8"):
        line = line.strip()
        m = re.match(r"([\d:.,]+)\s+-->\s+([\d:.,]+)", line)
        if m: cur = [sec(m.group(1)), sec(m.group(2)), []]; cues.append(cur); continue
        if cur is not None and line and not line.isdigit() and not line.startswith(("WEBVTT", "Kind:", "Language:", "NOTE")):
            cur[2].append(re.sub(r"<[^>]+>", "", line))
    # auto-captions roll: each cue repeats the previous line. Keep only new text.
    out, last = [], ""
    for s, e, lines in cues:
        txt = " ".join(l for l in lines if l and l != last).strip()
        if lines: last = lines[-1]
        if txt and (not out or txt != out[-1]["t"]): out.append({"s": round(s, 2), "e": round(e, 2), "t": txt})
    # merge into ~chunk-second blocks for reading
    merged = []
    for c in out:
        if merged and c["e"] - merged[-1]["s"] <= a.chunk: merged[-1]["e"] = c["e"]; merged[-1]["t"] += " " + c["t"]
        else: merged.append(dict(c))
    json.dump(merged, open(f"{W}/transcript.json", "w"), ensure_ascii=False, indent=0)
    json.dump(out, open(f"{W}/captions_lines.json", "w"), ensure_ascii=False)
    print(f"ALL DONE: {len(merged)} blocks from captions -> {W}/transcript.json"); sys.exit(0)

import numpy as np, soundfile as sf, sherpa_onnx

wav = f"{W}/audio16k.wav"
if not os.path.exists(wav):
    if not a.media: sys.exit("need --media the first time")
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", a.media, "-vn", "-ac", "1", "-ar", str(SR), wav], check=True)
audio, _ = sf.read(wav, dtype="float32")
M = f"{CACHE}/sherpa-onnx-whisper-small/"

def recognizer():
    return sherpa_onnx.OfflineRecognizer.from_whisper(
        encoder=M+"small-encoder.int8.onnx", decoder=M+"small-decoder.int8.onnx", tokens=M+"small-tokens.txt",
        language=a.lang, task="transcribe", num_threads=a.threads)

def vad_segments(x, min_sil, max_speech, thr=0.5):
    cfg = sherpa_onnx.VadModelConfig(); cfg.silero_vad.model = f"{CACHE}/silero_vad.onnx"
    cfg.silero_vad.min_silence_duration = min_sil; cfg.silero_vad.min_speech_duration = 0.2
    cfg.silero_vad.max_speech_duration = max_speech; cfg.silero_vad.threshold = thr; cfg.sample_rate = SR
    vad = sherpa_onnx.VoiceActivityDetector(cfg, buffer_size_in_seconds=120); ws = cfg.silero_vad.window_size; segs = []
    for i in range(0, len(x), ws):
        vad.accept_waveform(x[i:i+ws])
        while not vad.empty(): s = vad.front; segs.append((s.start, s.start+len(s.samples))); vad.pop()
    vad.flush()
    while not vad.empty(): s = vad.front; segs.append((s.start, s.start+len(s.samples))); vad.pop()
    return segs

def decode(rec, x):
    st = rec.create_stream()
    if os.environ.get("YTS_MAX_TPS"): st.set_option("max_tokens_per_second", os.environ["YTS_MAX_TPS"])  # benchmark knob (library default 6)
    st.accept_waveform(SR, np.concatenate([x, np.zeros(SR//4, dtype=np.float32)]))
    rec.decode_stream(st); return st.result.text.strip()

# ---------- fine pass ----------
if a.windows:
    rec = recognizer(); res = json.load(open(f"{W}/fine.json")) if os.path.exists(f"{W}/fine.json") else {}
    for w in a.windows.split(","):
        if w in res: continue
        s0, s1 = map(float, w.split("-")); x = audio[int(s0*SR):int(s1*SR)]; L = []
        for s, e in vad_segments(x, 0.12, 6, 0.45):
            L.append([round(s0+s/SR, 2), round(s0+e/SR, 2), decode(rec, x[s:e])])
            print(f"{L[-1][0]:8.2f}-{L[-1][1]:8.2f} {L[-1][2]}", flush=True)
        res[w] = L; json.dump(res, open(f"{W}/fine.json", "w"), ensure_ascii=False, indent=0)
        if time.time()-T0 > a.budget: print("PARTIAL: re-run to continue"); sys.exit(0)
    print("ALL DONE ->", f"{W}/fine.json"); sys.exit(0)

# ---------- coarse pass ----------
segf = f"{W}/segments.json"
if not os.path.exists(segf):
    json.dump(vad_segments(audio, 0.35, 18), open(segf, "w"))
segs = json.load(open(segf)); chunks, cur = [], None
for s, e in segs:
    if cur and e-cur[0] <= a.chunk*SR: cur[1] = e
    else:
        if cur: chunks.append(cur)
        cur = [s, e]
if cur: chunks.append(cur)
if os.environ.get("YTS_SPLIT30"):  # benchmark knob: Whisper drops audio past 30 s, so split any longer chunk
    fixed = []
    for s, e in chunks:
        while e - s > 28*SR: fixed.append([s, s + 25*SR]); s += 25*SR
        fixed.append([s, e])
    chunks = fixed
out = f"{W}/transcript.jsonl"
done = sum(1 for _ in open(out)) if os.path.exists(out) else 0
if done < len(chunks):
    rec = recognizer(); f = open(out, "a")
    for k in range(done, len(chunks)):
        if time.time()-T0 > a.budget: break
        s, e = chunks[k]; t = time.time()
        f.write(json.dumps({"s": round(s/SR, 2), "e": round(e/SR, 2), "t": decode(rec, audio[s:e])}, ensure_ascii=False)+"\n"); f.flush()
        done = k+1
        if k < 3 or k % 20 == 0: print(f"chunk {k+1}/{len(chunks)} at {ts(e/SR)} took {time.time()-t:.1f}s", flush=True)
if done < len(chunks):
    print(f"PARTIAL: {done}/{len(chunks)} chunks. Re-run the same command to continue."); sys.exit(0)
rows = [json.loads(l) for l in open(out)]
# whisper sometimes loops ("mga mga mga ..."); flag those blocks instead of hiding them
for r in rows:
    m = re.search(r"(\S.{0,40}?)(?:[\s\-,]+\1){4,}", r["t"])
    if m: r["t"] = r["t"][:m.start()].strip() + " [unclear: whisper repetition, re-check this span with --windows]"
json.dump(rows, open(f"{W}/transcript.json", "w"), ensure_ascii=False, indent=0)
print(f"ALL DONE: {len(rows)} chunks -> {W}/transcript.json")
