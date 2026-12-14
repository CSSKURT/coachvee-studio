---
name: youtube-to-shorts
description: Turn a long YouTube interview or podcast into 20-30 s vertical Shorts/Reels of one person: finds and scores every claim they make for viral potential (with risk flags), then edits the chosen clips with optional effects (snap zoom, frame escape, orbit, magazine cover, chat takeover and 15 more). Use when someone has a downloaded interview video (MP4) or mentions a YouTube video and wants viral clips, highlights, Shorts, Reels or TikToks cut from it.
---

# YouTube → Shorts

> **On Kurt's PC (A-Tier Content Team project):** the engine is installed at `S:\yt-shorts`. Run every script as `bash /s/yt-shorts/yts.sh <script.py> <args>` (it uses the tuned copy in `S:\yt-shorts\skill\scripts`), never `setup.sh` or `python3`. Use YouTube captions first (`transcribe.py --vtt`), log every run to the benchmark (`S:\yt-shorts\bench\README.md`), apply an approved style preset from `style-library/presets/`, and run the QC checklist in `knowledge/engine-and-qc.md`. The scripts in this folder are a reference copy.

Turns a long interview into vertical (1080×1920) captioned Shorts of one **focus person**. The flow:

1. **Find the video file** the user already downloaded into their folder. Never try to download anything from YouTube.
2. **Transcribe** with timestamps, and **map the camera angles**.
3. **Viral-claims analysis:** list every claim the focus person makes, score its viral potential, flag risks, and pick candidates from the strongest claims (`VIRAL.md`).
4. **Project page:** one local page per video with step tabs (**① Script → ② Viral Picks → ③ Pick clips → ④ Shorts**). It's refreshed after every step, so the user always opens the same page to see progress. In step ③ they preview clips, tick the ones they want, add their own start/end times and pick effects.
5. **Render** the chosen Shorts, with effects from `EFFECTS.md` (20 effects).
6. **Check** the output and **hand off**.

**The project page is the user's window into the work.** Refresh it with `build_page.py` (below) after every step that produces something: transcript, claims and candidates, rendered Shorts. Each time, tell the user in one line which tab just filled in and to reload the page.

Run steps 1–3 without stopping. Stop and wait for the user only at step 4, for their selection.

All scripts live in `scripts/` next to this file. Below, `S` = that folder and `W` = a working folder
(use `<video folder>/_shorts_work`). The finished Shorts go to `<video folder>/Shorts`.

## 0. Ask (one short message, only what you don't already know)
- **Video file:** the **exact filename** of the MP4, which is already in the folder connected to this chat (for example `Ep 44 Coach Vee.mp4`).
  - If the user only gives a YouTube link, don't try to download it. Ask for the exact filename of the video they saved in their folder.
  - If they haven't downloaded it yet, tell them to download it as a 1080p MP4 with any online video downloader, save it in the connected folder, and send you the filename.
- **Focus person:** who the Shorts are about (e.g. "the guest, Coach Vee"), plus the name to show as a tag.
- **Language:** defaults to Taglish (`tl`). Use `en` for English, or `""` to auto-detect.
- **Number of candidates:** defaults to 10.

Defaults if the user doesn't say:
- Clip length: 20–30 s.
- House style: unchanged. Lato Black captions with yellow highlights, a black headline box at the top, and a yellow name tag.

## Where to run things
- Run the scripts wherever the video file lives. If the video is on the user's computer and you have a shell there, use that shell.
- Shells with a per-call time limit: pass `--budget 150` to the long steps and re-run the same command until it prints `ALL DONE`. Don't run them in the background; background jobs get killed.
- **Transcription speed:** check the first chunk times that `transcribe.py` prints.
  - If they're above ~15 s per chunk (ARM VMs are often 20–70 s), copy `W/audio16k.wav` to a faster machine you have (for example a cloud workspace) and transcribe there. The audio file is ~100 MB, so it moves easily.
  - Copy `transcript.json` back afterwards.
- One-time setup on each machine: `bash S/setup.sh`. It installs sherpa-onnx, onnxruntime and Pillow, and downloads from GitHub, since Hugging Face is often blocked:
  - the Whisper models;
  - the person-cutout model used by effects (Robust Video Matting, GPL-3.0, downloaded rather than bundled);
  - open-license fonts.

  If package installs need the user's OK, ask once.

## 1. Find the video file
Do not download from YouTube or any other site. The user downloads the video themselves and tells you its filename.
- Look for that exact filename in the connected folder, including its subfolders (`find <folder> -name "<filename>"`).
  - If it isn't there, list the video files you do see (`.mp4 .mov .mkv .webm`) and ask which one it is.
  - Don't guess between several videos.
- **Wait until the download has finished.** A name ending in `.crdownload` or `.part`, or a file size that's still growing a few seconds later, means it isn't done. Tell the user and wait.
- Check that it plays with `ffprobe` (duration, resolution). Below 720p, warn that the vertical crop will look soft.
- The video's folder is `<video folder>`. Use `<video folder>/_shorts_work_<short video name>` as W (e.g. `_shorts_work_saw_whut`). If a W for this video already exists from an earlier chat, reuse its transcript, camera map and other files rather than redoing them; only redo a step if its file is missing or the user asks.
- If the user also gave you a caption file (`.vtt` or `.srt`) from YouTube, you can use it instead of Whisper (step 2).

## 2. Transcript + camera map
**Transcript.** If the user gave you a caption file:
```
python3 S/transcribe.py W --vtt <captions file>.vtt
```
Otherwise transcribe with Whisper (~160 chunks per hour of video):
```
python3 S/transcribe.py W --media <video> --lang tl --budget 150
```

**Camera map:**
```
python3 S/shots.py W --video <video> --budget 150
```
(Write `cameras.json` as below, then run `shots.py W --view`.)

**Build the project page now**, so the user can already read the script:
```
python3 S/build_page.py W --video <video> --out "<video folder>/Shorts project - <short video name>.html" \
        --shorts-dir "<video folder>/Shorts - <short video name>" --title "<show / episode>" --focus "<focus person>"
```
- The page must stay in the video's folder, because it plays the video and the Shorts from disk. Name it after the video, so several videos can share one folder.
- Title, focus and the Shorts folder are remembered in `W/project.json`. Later refreshes only need `build_page.py W --video <video> --out <same page>`.
- Tell the user: open **Shorts project - <name>.html** (double-click; Chrome or Safari). The **① Script** tab is ready: searchable, timestamps play the video, and it shows how much of each line the focus person is on camera.

Open `W/cameras_sheet.jpg` with Read. It has one row per camera cluster, with grid lines every 10%.

Write `W/cameras.json`:
```json
{"focus": [2], "crops": {"2": [608,1080,676,0], "0": [486,864,950,216], "4": [608,1080,656,0], "default": [608,1080,656,0]}}
```
- `focus`: the clusters where the focus person is alone in a close-up.
- `crops`: one 9:16 box `[w, h, x, y]` in source pixels for **every** cluster:
  - **Focus close-up:** full height (1080 → w 608), centred on her face.
  - **Wide shot:** zoom in on the focus person, e.g. 486×864. Don't go below about 400 px wide, or it gets blurry.
  - **Other person's close-up:** crop centred on them (a reaction shot).
  - **default:** the centre of the frame.
- Then run `python3 S/shots.py W --view`. It writes `W/transcript.txt`, showing the share of each block where the focus person is on camera.

## 3. Viral-claims analysis, then candidates
Read `VIRAL.md` and `W/transcript.txt` in full, start to finish. Don't skim or sample.

**A. List the claims.** Write down every claim the focus person makes: hot takes, advice, stories, science, stats, myth-busters, confessions and credentials. For each one:
- Score its viral potential on the five 0–10 scales (hook, emotion, controversy, relatability, shareability).
- Add risk flags: `verify`, `generalization`, `named person`, `sensitive`, `out of context`.

Write all of them to `W/claims.json`. Expect 15–40 claims per hour of video.

**B. Pick candidates from the claims.** Take the highest-scoring claims, without overlaps and with a mix of types (`VIRAL.md` › From claims to candidates). Write `W/candidates.json` with `{"id", "claim", "start", "end"}` for each. Everything else (headline, quote, why, scores, risk) comes from the claim. You can override any field on the candidate.

**Rules for every claim window:**
- The focus person is speaking.
- They are on camera at least ~70% of the time (check `FOCUS %` in `transcript.txt`).
- The clip makes sense on its own.
- Aim for 20–30 s of usable speech. The window can run up to ~60 s when the story needs set-up; step 4 trims filler and dead air.
- The episode title usually names the main story. Make sure the best moment of it is a candidate.

**Transcript problems:** Whisper sometimes loops (`mga mga mga…`) or mishears names. Read around the problem, never quote garbled text, and flag uncertain names with `verify`.

Then refresh the project page (same `build_page.py` command). Tabs **② Viral Picks** and **③ Pick clips** fill in, and lines in the Script tab that belong to a claim are highlighted with their score.

Tell the user:
- Reload the project page; it opens on **③ Pick clips**.
- Click a card to watch that exact clip.
- Tick **Make reel** on the ones they want. To add their own, type a start and end time in the "Add a segment" box. Times and headlines can be edited.
- Optionally open **Effects** on a card and pick effects, or "Let Claude pick".
- Press **Copy selection for Claude** and paste the result here.
- The **② Viral Picks** tab lists every claim, ranked by viral score, with risk flags. They can play any claim and add it as a clip with **+ Add as clip**.

In the same message, give a 5-line **viral report**:
- The top claims with their scores.
- Any `verify` or `generalization` flags on the candidates.

**Stop and wait** for their reply.

## 4. Plan each chosen clip
For each clip in the pasted `shorts_selection`:

1. **Get precise timings:**
   ```
   python3 S/transcribe.py W --windows <start-5>-<end+5>,... --lang tl
   ```
   This writes `W/fine.json` with phrase-level timestamps.
2. **Set parts** (source time ranges joined in order):
   - Start on the hook phrase.
   - Cut filler ("so…", "ah", false starts, other-speaker interjections) and long pauses.
   - Keep 20–30 s unless the user set other times; their custom start/end is the outer limit.
   - Leave ~0.1 s around each cut.
3. **Write the captions** by hand from the fine transcript. Correct spelling and grammar (e.g. "kuyakim" → "Kuya Kim", "buking" → "bouquet").
   - If a word is truly unclear, check that span with `--lang en` as well and pick the reading that fits the context.
   - Mark 1–3 key phrases per clip with `*asterisks*`; they're shown in yellow.
   - Keep caption timing to the phrase's fine timestamps.
4. **Write the hook** for the top box: at most 2 lines of 22–30 characters, separated with `\\N`. Use the user's edited headline if they gave one.
5. **File name:** `Short N - <few words>` (letters, digits, spaces, `-` only).
6. **Effects:** if the clip's `effects` list isn't empty, read `EFFECTS.md` and add an `"effects"` array to the clip.
   - Anchor each effect's `at` to a word in `fine.json`.
   - Fill its text only from what she said.
   - With `"auto"`, pick 1–2 effects that fit the clip.
   - If an effect needs `media` and the user gave none, use other footage from this video (`{"src": [...]}`, e.g. the host's reaction or the wide shot). If nothing fits, drop that effect and say so.
   - If no effects were picked, add none.

Write `W/clips.json`. The schema is in the docstring of `scripts/render.py`. Set `"tag"` to the focus person's name in capitals.

## 5. Render and check
```
python3 S/render.py W W/clips.json --video <video> --out "<video folder>/Shorts - <short video name>" [--only "Short 1 - ..."]
```
Render one clip per call if your shell has a time limit (~25–60 s each).

Effects make a render slower: about 3–15 s per second of effect in a cloud workspace, and slower on ARM laptops. With a per-call time limit, render one clip per call.

Then check the output:
```
python3 S/check.py "<video folder>/Shorts - <short video name>" --workdir W
```
Open the contact sheet with Read and look for:
- The focus person is centred in every frame, including wide shots.
- Captions fit the width and aren't cut off.
- The hook box is readable.
- No frames from the wrong camera.
- Each effect looks right in its own row of frames:
  - Nothing covers her face unless the effect is meant to take over the screen (Chat, Portal, Headline Storm).
  - Cutout edges are clean.
  - Text is readable.

Fix `cameras.json` or the parts, then re-render. Watch for warnings about length or missing crops.

## 6. Hand off (short)
Write `W/shorts.json` with one entry per finished Short. The format is in the docstring of `scripts/build_page.py`: file name, title, hashtags, effects used, and the claim id it came from. Then refresh the project page. The **④ Shorts** tab now plays every Short with its title, hashtags, viral score, effects and anything to check before posting.

In the chat:
- A table of the clips: file name, length, and the moment it captures.
- Recommended posting order, strongest first. Pair clips from the same story as Part 1 / Part 2.
- A suggested title and 3–5 hashtags for each clip.
- Which effects each clip got, and where (one line per clip).
- For any chosen clip with `verify` or `generalization` flags, what to check or consider before posting.
- Two reminders:
  - Proofread the captions; they're machine-transcribed and corrected by hand.
  - Get permission from the show or channel that owns the footage, and credit it in the description.
- Mention that `W` can be deleted once they're happy with the clips. Keep the project page and `review_assets/`: the page needs them.

## Gotchas learned the hard way
- Whisper's cost is per chunk, not per second of audio. Never transcribe 1–2 s VAD pieces for the whole video (~1 hour on a slow CPU). The coarse pass merges them into ~25 s chunks; the fine pass is only for chosen windows.
- `pkill -f <script>` inside a shell command can kill the shell itself. Don't use it.
- Camera clusters are by look, so one camera under changing light can become two clusters. Give both the same crop.
- `ffmpeg -ss` before `-i` is fast, and is frame-accurate here because the video is re-encoded.
