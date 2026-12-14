"""Word-level transcript for the talking-reel skill.

Run with the Whisper venv (D:\\whisper\\venv on the Studio PC, which has openai-whisper + Intel Arc GPU):
    D:/whisper/venv/Scripts/python.exe words.py <media> <out.json> [--lang en|tl|auto] [--model large-v3-turbo]
Writes {"words": [[word, start, end, prob], ...], "segments": [[start, end, text], ...]}.
Falls back to CPU when no GPU is found (slower, same result).
"""
import argparse, json, os, sys, time
ap = argparse.ArgumentParser()
ap.add_argument("media"); ap.add_argument("out")
ap.add_argument("--lang", default="auto"); ap.add_argument("--model", default="large-v3-turbo")
ap.add_argument("--models", default=os.environ.get("WHISPER_MODELS", "D:/whisper/models/openai-whisper"))
a = ap.parse_args()
import torch, whisper
t0 = time.time()
xpu = hasattr(torch, "xpu") and torch.xpu.is_available()
cuda = torch.cuda.is_available()
dev = "xpu" if xpu else ("cuda" if cuda else "cpu")
m = whisper.load_model(a.model, device="cpu", download_root=a.models)
if dev != "cpu":
    m = m.half()
    for mod in m.modules():
        if isinstance(mod, torch.nn.LayerNorm): mod.float()
    m = m.to(dev)
r = whisper.transcribe(m, a.media, language=None if a.lang == "auto" else a.lang, fp16=dev != "cpu",
                       word_timestamps=True, condition_on_previous_text=False,
                       hallucination_silence_threshold=2.0, verbose=None)
W = [[w["word"].strip(), round(w["start"], 3), round(w["end"], 3), round(w["probability"], 3)]
     for s in r["segments"] for w in s.get("words", [])]
S = [[round(s["start"], 2), round(s["end"], 2), s["text"].strip()] for s in r["segments"]]
json.dump({"language": r["language"], "device": dev, "words": W, "segments": S}, open(a.out, "w", encoding="utf8"),
          ensure_ascii=False, indent=0)
print(f"{len(W)} words, {len(S)} segments, lang {r['language']}, {dev}, {time.time()-t0:.0f}s -> {a.out}")
