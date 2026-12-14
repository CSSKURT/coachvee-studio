#!/usr/bin/env bash
# One-time setup: Python packages + Whisper (small, int8) and Silero VAD models.
# Models come from GitHub releases (k2-fsa/sherpa-onnx), which is reachable on most
# locked-down networks where Hugging Face is not.
set -e
CACHE="${YTS_CACHE:-$HOME/.cache/yt-shorts}"
mkdir -p "$CACHE"

command -v ffmpeg >/dev/null || { echo "ERROR: ffmpeg not found. Install it first (brew install ffmpeg / apt install ffmpeg)."; exit 1; }

PKGS="sherpa-onnx soundfile numpy pillow onnxruntime"
python3 -c "import sherpa_onnx, soundfile, numpy, PIL, onnxruntime" 2>/dev/null || {
  pip install --user -q $PKGS 2>/dev/null || pip install --break-system-packages -q $PKGS
}

M="$CACHE/sherpa-onnx-whisper-small"
if [ ! -f "$M/small-decoder.int8.onnx" ]; then
  echo "Downloading Whisper small (~640 MB, resumable)..."
  curl -sL -C - --fail -o "$CACHE/whisper-small.tar.bz2" \
    https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.tar.bz2
  tar -C "$CACHE" -xjf "$CACHE/whisper-small.tar.bz2" --wildcards '*int8*' '*tokens*'
  rm -f "$CACHE/whisper-small.tar.bz2"
fi
[ -f "$CACHE/silero_vad.onnx" ] || curl -sL --fail -o "$CACHE/silero_vad.onnx" \
  https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/silero_vad.onnx

# Effects: person cut-out model (Robust Video Matting by PeterL1n, GPL-3.0; downloaded from the authors' GitHub release, not bundled)
[ -f "$CACHE/rvm_mobilenetv3_fp32.onnx" ] || curl -sL --fail -o "$CACHE/rvm_mobilenetv3_fp32.onnx" \
  https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx
# Effects + captions fonts (SIL Open Font License, from github.com/google/fonts)
mkdir -p "$CACHE/fonts"; G=https://raw.githubusercontent.com/google/fonts/main/ofl
for f in anton/Anton-Regular.ttf barlowcondensed/BarlowCondensed-ExtraBold.ttf lato/Lato-Black.ttf lato/Lato-Bold.ttf \
         "inter/Inter%5Bopsz,wght%5D.ttf" "playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf" instrumentserif/InstrumentSerif-Regular.ttf; do
  n=$(basename "$f" | sed 's/%5B.*%5D//'); [ -f "$CACHE/fonts/$n" ] || curl -sL --fail -o "$CACHE/fonts/$n" "$G/$f" || echo "font $n not downloaded (falls back to system fonts)"
done
python3 -c "import sherpa_onnx, onnxruntime, PIL; print('sherpa-onnx', sherpa_onnx.__version__, '| onnxruntime', onnxruntime.__version__, '| pillow', PIL.__version__)"
ls "$M" "$CACHE/silero_vad.onnx"
echo "SETUP OK"
