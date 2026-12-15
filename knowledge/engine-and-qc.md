# Editing engine: speed, benchmark and quality checks

## The engine
The **youtube-to-shorts** skill turns a long interview into 20–30 s vertical Shorts: transcript → camera map → Claude finds and scores claims → fine word timings → render with captions and effects → contact-sheet check.

- Installed at **`S:\yt-shorts`** on Kurt's PC (S: is the fast NVMe drive; D: is a slow hard disk; C: is low on space).
- Run every script through the helper: `bash /s/yt-shorts/yts.sh <script.py> <args>`. It sets the model cache, UTF-8 and the tuned thread counts, and uses the Python 3.11 environment in `S:\yt-shorts\venv`.
- Use the scripts in `S:\yt-shorts\skill\scripts` (they carry a Windows fix), not the copies bundled with the skill.
- Windows details: `S:\yt-shorts\WINDOWS-CHANGES.txt`. Note that Windows Python needs `S:/...` paths, not `/s/...`.
- The skill's instructions: `.claude/skills/youtube-to-shorts/SKILL.md`, plus `EFFECTS.md` and `VIRAL.md` beside it.

## Speed settings that must stay on (measured Dec 10–11, 2026)
| Setting | Why |
|---|---|
| **YouTube captions first** (`transcribe.py --vtt <file.vtt>`) when the video is on YouTube with captions | Transcript in under 1 second instead of about 40 minutes. Captions spell Taglish better and mark speaker changes. Download them with yt-dlp along with the video. |
| Whisper only as the fallback (our own recordings), with the **right `--lang`** | An English video run as Tagalog came out about 1 in 6 garbled. |
| `YTS_THREADS=6` (set in yts.sh) | Whisper is 33% faster on 6 threads than 16 on this i5-14400F, with identical text. |
| `YTS_FX_THREADS=6` (set in yts.sh) | Effects 14% faster, identical frames. |
| One render at a time | 3 renders in parallel gained only 11%. Not worth it. |
| Graphics-chip encoder `YTS_ENCODER=qsv`: **off** for now | About 9% faster renders, but picture quality hasn't been compared yet. |

Known small bug: speaker changes in caption files appear as `&gt;&gt;`. Work around it when reading the transcript; fixing it in transcribe.py is on the list.

## The speed we reached (the bar to hold)
| Measure | Dec 10 (before) | Dec 11 (now) |
|---|---|---|
| Podcast in → first finished Short (PC time, download excluded) | about 63 min | 6.7–8.2 min |
| PC time to prepare 1 hour of video | 41.1 min | 2.8–3.9 min |
| Claude finding the best moments | 164 s | 42–51 s |
| Render, plain Short | 13.7 s median | 10.7–13.8 s |
| Render, Short with effects | 45–73 s, depending on the effects | 32–54 s for the 3 podcast Shorts |
| Overnight reliability | — | 75 of 75 jobs, 0 failures |

## Benchmark: every run is measured
- Master database: `S:\yt-shorts\bench\benchmark.db`. **Read `S:\yt-shorts\bench\README.md` before logging anything.**
- Log PC steps with `benchdb.py exec`, people or Claude steps with `benchdb.py mark`, and batches with `night.py <jobs.json>`.
- Then copy new rows to the Google Sheet "Shorts Engine Benchmark Log" (id `<BENCHMARK_SHEET_ID: see CLAUDE.local.md>`): `benchdb.py pending-sheet` → append to `Steps!A1` → `--mark-synced`.
- Never type numbers into the Sheet by hand. A re-test is always a new row.
- Sessions so far: S1 (Dec 10–11), S2 (Dec 11 overnight, runs R012–R029). **Start the new account's work as session S3, run R030 onwards.**

### The speed parity test (do this first on the new account)
Re-run the Bare It All captions pipeline (run R025) as a new run in session S3, using the files already on disk, so no download is needed. Copy the four `R025-*` jobs from `S:\yt-shorts\bench\jobs.json` (`R025-vtt`, `R025-cam`, `R025-fine`, `R025-render`) into a new jobs file, change the run ID to the new one, and run it with `night.py`. Also log Claude's analysis time with `mark`. Write the output Short to a new file name so the original stays.

Pass if, versus R025: camera map within about 15% of 346 s, fine timings within 15% of 38.8 s, render within 15% of 47.1 s. If slower, check `YTS_THREADS` and `YTS_FX_THREADS` and whether something else is running on the PC, before changing anything.

## Quality check: every video, before it's called done
1. **Contact sheet:** run `check.py` on the finished Short (talking-reel and filler-reel write their own `… sheet.jpg`) and look at every frame.
2. **Checklist** (write the result in the Brain's QC Log):
   - [ ] Coach Vee is in frame and roughly centred in every shot; no other person fills the frame by mistake.
   - [ ] Nothing overlaps: captions, hook title, effect cards and the platform's buttons (keep the top 220 px, the bottom 20% and the right edge clear).
   - [ ] On-screen text never covers Coach Vee's face.
   - [ ] Captions match what she says; Taglish spelled right; names checked (for example "Vanessa Van Edwards").
   - [ ] The hook lands in the first 1.5 seconds, and the clip makes sense without the rest of the podcast.
   - [ ] Length: podcast Shorts 20–35 s; talking reels 30–60 s including the end card. No cut mid-word; loudness about -14 LUFS (talking-reel prints it); the audio level is even.
   - [ ] **Offer (strict):** the end card is the row's offer and nothing else; captions and title don't push a different offer.
   - [ ] **Client privacy:** the client's voice is disguised in every client line; no name, country, job, workplace or face of a client; client faces blurred if they appear.
   - [ ] **Clean test:** A and B differ only in the row's test question (hook type, order, length, on-screen hook or format). Same title, music and house look.
   - [ ] Effects: 1–3 per Short, at least 6 s apart, never on the hook line.
   - [ ] Brand: an approved style preset, no prices, guarantees or client details; sensitive topics flagged for a human.
   - [ ] Credit: the source show is named where the team usually credits it.
3. **Fix, re-render, re-check.** Log the re-render as a new step.
4. **Human sign-off** (Kurt or Jef) before posting.

A past example: Short 2 (Talk Sheets) failed its first check. The checklist covered the captions, and one camera's crop showed host Liza instead of Coach Vee. Fixed by moving the checklist to `y=400` and the camera 0 crop to x=1030 in `cameras.json`, then re-rendered in 31.7 s.

## Setting up on another PC
Only needed if `S:\yt-shorts` isn't there.
1. Unzip the team kit: `C:\Users\User\Documents\AI Editing Engine - SAH\YouTube to Shorts - Team Kit.zip` (copy it over if this is another computer).
2. Follow `S:\yt-shorts\WINDOWS-CHANGES.txt` (or the copy in this project's `knowledge/` folder): Python 3.11 venv, pip with `--timeout 60 --retries 15`, `PYTHONUTF8=1`, the one-line fonts-path fix in render.py, `YTS_THREADS=6`.
3. Put the engine on the fastest drive (an SSD).
4. Run the speed parity test on a downloaded podcast and record it as a new session, noting the different PC.
5. For the talking-reel skill: `S:\yt-shorts\venv\Scripts\python.exe -m pip install mediapipe opencv-python-headless fonttools`; download the MediaPipe models `blaze_face_short_range.tflite` and `face_landmarker.task` (from storage.googleapis.com/mediapipe-models) into `S:\yt-shorts\cache\mediapipe`; copy the fonts Inter, PlayfairDisplay (+ Italic), BodoniTitle-Bold, PinyonScript into `S:\yt-shorts\cache\fonts`; Whisper with word timings needs `D:\whisper\venv` (Kurt's YT Automator) or any openai-whisper install (set `WHISPER_MODELS`); end cards go in `S:\yt-shorts\brand-kit\endcards`.
