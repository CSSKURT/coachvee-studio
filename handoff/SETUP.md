# Setup: getting the Studio running

This is the short version for a developer. The full step-by-step guide, with an "it worked if…" check after each step, is [`SETUP GUIDE.md`](../SETUP%20GUIDE.md). Engine details are in [`knowledge/engine-and-qc.md`](../knowledge/engine-and-qc.md).

## What you need

| Thing | Why | On Kurt's PC |
|---|---|---|
| Windows 10/11 PC, SSD, 16 GB+ RAM | Rendering (renders run **one at a time**; two at once ran RAM down to 0) | `S:` drive |
| **Claude Code** (desktop app or terminal) on a Claude Team or Max plan | The Producer and the editing agents | Team plan, 2 seats |
| **Python 3.11** venv with numpy, Pillow, OpenCV, MediaPipe, fonttools | The editor `make_reel.py` | `S:\yt-shorts\venv` |
| **ffmpeg** (recent build, on PATH) | Cutting, filters, encoding | on PATH |
| **Whisper** large-v3-turbo with word timings | Exact word timings for captions and cuts | `D:\whisper\venv` (Intel Arc GPU) |
| MediaPipe models `blaze_face_short_range.tflite`, `face_landmarker.task` | Title behind her head, retouch | `S:\yt-shorts\cache\mediapipe` |
| Fonts: Montserrat, Playfair, Bodoni Moda Black Display, Pinyon Script, Inter | House look | `S:\yt-shorts\cache\fonts` (custom ones in [`engine-backup/fonts`](../engine-backup/fonts)) |
| End cards (green-screen hearts, one per offer) | The ending | `S:\yt-shorts\brand-kit\endcards` (masters in Drive `4 BRAND KIT/End cards`) |
| **Google Drive for desktop** | Raw footage and review folders on the PC | `S:\GDrive_Cache2027\My Drive\EDITOR   Coach Vee Content` |
| Claude connectors: **Google Sheets**, **Google Drive** | The Pipeline Sheet and Drive | turned on in Claude |
| **Telegram** plugin + a bot | The "Coach Vee Edit Room" review group | token in `~/.claude/channels/telegram/.env`, **never in git** |

## Steps

1. **Clone this repo** to a folder on a fast drive. On Kurt's PC: `S:\AI Editing Engine - SAH\A-Tier Content Team`.
   ```powershell
   git clone https://github.com/CSSKURT/coachvee-studio.git "S:\AI Editing Engine - SAH\A-Tier Content Team"
   ```
2. **Install the engine** at `S:\yt-shorts`. Follow `engine-backup/WINDOWS-CHANGES.txt` and `engine-and-qc.md` → "Setting up on another PC". `engine-backup/requirements-lock.txt` pins the versions.
3. **Install the talking-reel extras** into the venv:
   ```powershell
   S:\yt-shorts\venv\Scripts\python.exe -m pip install mediapipe opencv-python-headless fonttools
   ```
4. **Copy in fonts, MediaPipe models and end cards**, to the paths in the table above.
5. **Open the folder in Claude Code.** It reads [`CLAUDE.md`](../CLAUDE.md) automatically. Turn on the Google Sheets and Drive connectors.
6. **Smoke test.** Render the example recipe and look at the contact sheet. The example points at a client clip on Kurt's PC, so on a new PC first set its `source` to any talking-head clip of your own, and its cut times to seconds inside that clip:
   ```powershell
   $env:PYTHONUTF8=1; S:\yt-shorts\venv\Scripts\python.exe .claude\skills\talking-reel\make_reel.py .claude\skills\talking-reel\examples\recipe-clienttalk.json --only A
   ```
   It worked if an `.mp4` and a `sheet.jpg` appear, and the log ends with the video length.
7. **Start the Studio** (the daily editing shift): double-click `Start Studio.cmd`. Only this window gets Telegram replies, so run one Studio at a time.
8. **Set up the Strategist** on claude.ai: make a Project and paste in `Strategist instructions (paste into project).txt`.

## Paths that are specific to Kurt's PC
These appear in the code and docs. On another PC, change them in one pass (search the repo for them):

| Path | What it is |
|---|---|
| `S:/yt-shorts` | Engine, venv, caches, job folders (`review/<Job ID>`) |
| `D:/whisper/venv` | Whisper install (**don't edit** the scripts in it on Kurt's PC) |
| `S:\GDrive_Cache2027\My Drive\EDITOR   Coach Vee Content` | Drive footage folder (the "\|" shows as 3 spaces) |

## Where a job's files go (on the PC, not in git)
```
S:\yt-shorts\review\J0003\
├── brief.json        ← the idea, from the Pipeline Sheet
├── words.json        ← Whisper word timings
├── recipe.json       ← the edit: cuts, captions, title, A and B
├── scenes.json       ← camera changes found in the source
├── J0003 v2A.mp4     ← finished version A (round 2)
├── J0003 v2A sheet.jpg  ← contact sheet for a quick look
└── qc-v2.md          ← the QC report
```
Job folders stay off GitHub because client talks contain private conversations.
