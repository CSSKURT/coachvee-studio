---
name: filler-reel
description: Make a filler (text-hook) reel for Coach Vee - a 6-15 s clip of her with a big hook text on top, where the Instagram caption carries the message. Use for Pipeline rows of type "Filler reel", or when Kurt or Jef ask for a text-hook / "read the caption" reel.
---

# Filler reel

A short clip of Coach Vee (podcast footage, vlog or any video of her) with a big hook on screen, e.g. "5 SIGNS YOU'RE HIS OPTION, NOT HIS PRIORITY / ACCORDING TO A MATCHMAKER. READ THE CAPTION." The long caption from the Pipeline row carries the content.

## The two files that control everything

| File | What it controls | Who changes it |
|---|---|---|
| **Style** `styles/<name>.json` (this folder) | How a look works: font, size, colours, box, position, darkening, zoom | Kurt approves; Claude edits when asked ("make bold-center less dark") |
| **Recipe** `S:/yt-shorts/review/<Job ID>/recipe.json` | One job: footage, start and end, hook text, which style per version, round number | Claude writes it from the Pipeline row; revisions edit it |

A revision = edit the recipe, add 1 to `round`, render again. Old versions stay on disk.

## Make one

1. Pick footage where Coach Vee is on camera for 6-15 s, ideally a single camera shot. For a podcast, use the engine's camera map: put the project's work folder in `workdir` and the frame follows her across camera cuts. Check `shots.py` runs first; prefer a stretch on one of her `focus` cameras.
2. Write the recipe (copy `examples/recipe-example.json`).
3. Render all versions:
   `PYTHONUTF8=1 /s/yt-shorts/venv/Scripts/python.exe ".claude/skills/filler-reel/make_filler.py" "S:/yt-shorts/review/J0002/recipe.json"`
   Log it as a benchmark step: `benchdb.py exec --run <run> --stage render --step "J0002 v1 filler" -- <the command>`.
4. QC: `bash /s/yt-shorts/yts.sh check.py S:/yt-shorts/review/J0002` and look at the sheet. On top of the usual checklist: **the hook text never covers her face**, and stays out of the top 220 px and the bottom 20% (Instagram's buttons and caption). If it covers her face, move it for this video with `style_overrides` (below). Don't edit the style for one video.
5. Output: `J0002 v1A.mp4`, `J0002 v1B.mp4` ... in the job folder. With `"offer"` in the recipe (always, for real jobs), each version cross-fades into that offer's end card (from `talking-reel/offers.json`); a missing card stops the job.

## Recipe fields

```json
{
  "name": "J0002",                 // Job ID from the Pipeline; becomes the file name
  "round": 1,                      // add 1 for every revision
  "video": "S:/path/to/footage.mp4",
  "workdir": "S:/.../_shorts_work_...",   // optional: podcast work folder, follows camera cuts
  "crop": [608, 1080, 700, 0],     // optional: fixed crop [w, h, x, y] instead of workdir
  "x_center": 0.5,                 // optional: for plain footage, where to centre the 9:16 crop (0 = left, 1 = right)
  "start": 1664.0, "end": 1674.0,  // seconds in the footage
  "hook": "5 signs you're his option,\nnot his priority",   // \n = new line; written in normal case
  "sub": "According to a matchmaker. Read the caption.",    // optional smaller second line
  "style": "clean-box",
  "audio": "original",             // "original", "mute", or {"music": "S:/path/song.mp3", "volume": 0.6}
  "style_overrides": {"margin_v": 200},   // optional: one-off tweaks for this video only
  "versions": {"A": {"style": "clean-box"}, "B": {"style": "bold-center"}}   // each version can change any field
}
```

Trending audio is usually best added in Instagram when posting (licensed there). Use `"mute"` or `"original"` unless Kurt gives a music file.

## Style fields

| Field | Meaning |
|---|---|
| `font`, `size`, `color`, `bold`, `italic`, `uppercase` | The hook text. Fonts must be in `S:/yt-shorts/cache/fonts` (Lato Black, Anton, Barlow Condensed ExtraBold, Inter, Playfair Display, Instrument Serif). To add a brand font, put its .ttf there. |
| `box` | `{"color": "#FFFFFF", "opacity": 1.0, "padding": 20}` for a box behind the text, or `null` for none |
| `position`, `margin_v` | `top`, `middle` or `bottom`, and the distance in pixels from that edge (the frame is 1080 × 1920) |
| `side_margin` | Pixels kept clear on the left and right (text wraps inside) |
| `sub_font`, `sub_size`, `sub_color`, `sub_italic`, `sub_boxed`, `sub_gap` | The second line |
| `outline`, `shadow`, `shadow_opacity`, `outline_color` | Edge and shadow on text without a box |
| `darken` | 0 to 1: how much to dim the video so the text reads (0.3 = 30%) |
| `zoom` | Slow push-in over the clip: 0 = none, 0.05 = 5% |
| `text_fade_in_ms` | Fade-in of the text at the start |
| `audio` | Default audio for this style |
| `_notes` | A plain description of the look, for people |

## Adding or changing a style
- New style: copy a style file, rename it (lowercase-with-dashes), change the fields, render the test recipe (`S:/yt-shorts/review/TEST-filler/recipe.json`) with it, and show Kurt a contact sheet. Add the name to the Lists tab's "Style preset" column once Kurt approves.
- Style presets that come from the style library (`style-library/presets/`) become style files here once approved.
- Every change to a style goes in `CHANGELOG.md` at the project root, with the reason.

## Starter styles (Dec 13, 2026; not yet approved by Kurt)
- `clean-box`: dark text on a white box at the top, like the old filler reels.
- `bold-center`: big white Anton letters mid-frame, video dimmed 38%.
- `soft-premium`: ivory serif, sentence case, lower middle, brand look.
