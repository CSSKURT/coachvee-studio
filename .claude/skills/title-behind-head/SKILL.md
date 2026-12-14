---
name: title-behind-head
description: Put Kurt's two-font opening title (tall heavy serif caps + script line, cream) BEHIND Coach Vee's head on any vertical video, plug and play. Use when Kurt, Jef or the Studio wants "the title behind her head", "the first-date rule title look", or a story title on a finished or raw clip. Talking reels in the house style already get it automatically.
---

# Title behind Coach Vee's head (local, plug and play)

Kurt's look, from his "HER FIRST-DATE RULE: / white tablecloth only" edit (Dec 15, 2026):
- **Line 1:** all caps, tall heavy high-contrast serif (Bodoni Moda at its heaviest display cut, squeezed to 80%), cream #F3E9DA, soft dark halo. Ends with a colon when it sets up a rule or story ("HER FIRST-DATE RULE:").
- **Line 2:** lowercase script (Pinyon Script), same cream, a bit wider than line 1, tucked over the bottom of line 1.
- **Behind her:** her hair and head cross in front of the title. The words stay readable because only part of line 1 is covered.
- Fades in and rises 0.7 s, holds 6 s, fades 0.3 s.
- Captions (in talking reels) are white bold sans, with key words in red bold italic serif ("one of her *standards.*").

The numbers live in one place: `../talking-reel/styles/house.json` → `"title"`. Change the look there and both this tool and the talking reels follow.

## Any video
```
PYTHONUTF8=1 S:/yt-shorts/venv/Scripts/python.exe .claude/skills/title-behind-head/title_behind_head.py "<video.mp4>" "HER FIRST-DATE\nRULE:" "white tablecloth only"
```
Options: `--start 2` (title appears at 2 s), `--hold 8`, `--y 150` (higher), `--front` (no cut-out), `--out <file>`.
Writes `<video>_title.mp4` next to the input; audio is copied untouched.

## Talking reels (pipeline)
Nothing to do: house style has `"behind_head"` on. The story editor writes `title.line1` (caps, `\n` for the line break) and `title.line2` (script) in the recipe.

## Writing the title (story editor)
- Line 1 = the story or rule, 2–4 words a line, max 2 lines: "HE WANTED A / SUGAR MAMA:", "HER FIRST-DATE / RULE:".
- Line 2 = the twist or answer, 2–5 lowercase words: "so she walked away", "white tablecloth only".
- Never name or hint at a client.

## Check
Look at frames at 0.5 s, 1.5 s and 4 s: hair edge clean (no halo), at least half of line 1 readable, nothing in the top 120 px or under the right-side buttons. If her head hides too much, use `--y` to move it up.

Needs: `S:/yt-shorts/cache/mediapipe/selfie_multiclass_256x256.tflite` (Google MediaPipe, downloaded Dec 15) and `S:/yt-shorts/cache/fonts/BodoniModa-BlackDisplay.ttf`.
