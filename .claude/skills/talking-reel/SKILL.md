---
name: talking-reel
description: Use when the Studio edits a talking reel of Coach Vee (client talk at the laptop, solo to camera, or a podcast/interview moment) from raw footage into finished versions - story cut + Kurt's house-style polish (title, red-keyword captions, grade, under-eye retouch, punch-ins, client voice disguise, the idea's offer end card).
---

# Talking reel (story cut + polish)

One recipe = one idea. Versions A and B answer the idea's one test question (knowledge/learning-design.md): they differ only in that storytelling variable; title, music and look stay the same.
Read `knowledge/editing-team-plan.md` first. It holds the decisions and Kurt's house style.

## The three files you touch

| File | What it controls | Who changes it |
|---|---|---|
| `styles/house.json` | Finisher A = Kurt's house look (fonts, caption size and position, red key words, grade, retouch, punch-in pattern, client voice, loudness) | Only when Kurt changes the house look |
| `styles/<name>.json` | Other looks (Finisher B…), built from Kurt's inspo reels | When Kurt approves a new look |
| `S:/yt-shorts/review/<Job ID>/recipe.json` | One idea: source clip, offer, and per version the cuts, caption text, key words and title | Every job (bump `round` for each revision) |
| `offers.json` | The 6 offers and their end-card files | When an offer or end card changes |

## Steps for one idea (the Story editor's job)

1. **Find the raw clip** in the Drive repository: `Coach Vee Content/1 RAW/<type folder>/TYPE_date_topic_NN`.
2. **Word timings** (Whisper large-v3-turbo on the Arc GPU, about 45 s for a 3-min clip):
   `D:/whisper/venv/Scripts/python.exe words.py "<clip>" "S:/yt-shorts/review/<Job ID>/words.json" --lang en`
   Use `--lang tl` for Taglish.
3. **Read the words and find out who speaks.** In client talks the client is heard, not seen. Check a frame: if Coach Vee is listening (mouth closed, smiling), it's the client. Mark those cuts `"speaker": "client"`. They always get the voice disguise.
4. **Write the story cut.** Lead with the strongest line in the first 3 s. Then give the example, then the why, and end on a line that lands. Aim for 35–50 s of talk; the end card adds about 6.5 s.
   - Cut out anything that identifies a client: name, country, job, workplace, family details.
   - Make **2 versions for a clean test**: they differ only in the row's test question (e.g. verdict first vs in order). Same title, music and house style.
   - Give **every version the same offer**. Never mix offers.
5. **Fill in each cut:** `s` and `e` (seconds in the raw clip; the script snaps them to word edges) and `text` (the exact words as captions should read, cleaned up, e.g. "Coach V" → "Coach Vee"). Put `*stars*` around 1–2 key words per line; those turn into the red italic serif.
6. **Title:** `line1` is 2 short lines of caps (use `\n` between them) and `line2` is a lowercase script tag. Keep it under 6 words on top. It must never repeat the caption.
7. **Render:**
   `PYTHONUTF8=1 S:/yt-shorts/venv/Scripts/python.exe make_reel.py S:/yt-shorts/review/<Job ID>/recipe.json`
   Add `--only A` to render one version, or `--no-retouch` for quick drafts (about 45 s instead of 3 min).
8. **QC** (`knowledge/engine-and-qc.md`):
   - Look at the `… sheet.jpg` contact sheet.
   - Check the end card matches the offer, captions match the audio, the title and captions don't cover her face, the client is disguised, and nothing identifies a client.
   - Loudness should come out around -14 LUFS.
9. Send it for review (Prompt 8 in `PROMPTS.md`).

Example recipe: `examples/recipe-clienttalk.json`. It's the IMG_9255 test, which you can compare with Kurt's OUTPUT433.

## What it does (in order)

1. Trims each cut and snaps it to word edges.
2. Applies a punch-in (100% / 115%, alternating, centred on her face), crops to 1080×1920 and applies the grade.
3. Disguises the client's voice: pitch from the style file (house: 1.07, formants kept, Kurt Dec 15).
4. Retouches under the eyes with MediaPipe face landmarks, frame by frame.
5. Adds the ASS captions (Inter, with key words in Playfair Display Bold Italic red) and the title (Bodoni Title Bold + Pinyon Script, fading in and rising).
6. Cross-fades into the offer's end card.
7. Does 2-pass loudness normalisation to -14 LUFS.
8. Writes `<Job> v<round><Version>.mp4` and a contact sheet.

## Needs (on the Studio PC)

- **Engine venv:** `S:\yt-shorts\venv`, with mediapipe, opencv-python-headless and fonttools installed on Dec 13.
- **MediaPipe models:** in `S:\yt-shorts\cache\mediapipe`.
- **Fonts:** in `S:\yt-shorts\cache\fonts`: Inter, Playfair Display (+ Italic), Bodoni Title Bold (a static instance of Bodoni Moda wght 760 / opsz 30), Pinyon Script.
- **Whisper venv:** `D:\whisper\venv`, with the large-v3-turbo model in `D:\whisper\models\openai-whisper`.
- **End cards:** in `S:\yt-shorts\brand-kit\endcards\<offer>.mp4`, mirrored from Drive `4 BRAND KIT/End cards`. A missing card stops the render on purpose.

## Not yet

- Title behind her head. That is the `mm-title-behind-head` skill; wire it in when Kurt wants it.
- The falling-hearts transition into the end card.
- Cleavage blur (only on request).
- Finisher B styles: they come from Kurt's inspo reels.

After changing a style or this skill: add a CHANGELOG line, make a save point, and tell Kurt.

## Added Dec 15, 2026 (Kurt's round-1 feedback)
- **Title behind her head** is on in the house style (see the `title-behind-head` skill for the look and the stand-alone tool).
- **Music bed:** add `"music": {"file": "<part of the file name>", "start": <seconds into the song>, "volume": 0.22}` to a version (or the whole recipe). Files come from Drive `4 BRAND KIT/Music`. The music ducks under speech and fades out into the end card. Every version gets music unless Kurt says otherwise.
- **Length cap:** the script stops if a version would be over 59 s with the end card (Kurt's rule).
- **Client voice:** pitch 1.07 with formants kept (Kurt picked "voice-2"). Never go below 0.93.
- **Replaced Dec 15 (clean tests):** A and B differ in the one test question only, not in music, title or look.
- **English subtitles:** each cut can carry `"en"`; captions then show the English, spread over the time she speaks. The story editor writes it; QC checks it against the spoken words.
- **Caption look (Kurt's edits):** white Montserrat Bold phrases, key words in a bigger red heavy italic serif (Playfair at 800), soft blurred shadow.
- **Title fonts:** Bodoni Moda Black at a sturdier optical size (`BodoniModa-BlackDisplay.ttf`), squeezed to 56%, auto-sized so the widest line fills 84% of the width; script line Pinyon, slightly see-through, auto-sized to 80%.
- **Outro music:** the reel's music carries on under the end card at `outro_volume` (default 0.5); the card's own music is not used when there is a music bed.
- **Outro = heart transition (Kurt, Dec 15):** offers with a green-screen version (`transition` in offers.json, from EDITOR | SEM assets) get the hearts keyed over the end of the reel, 25% faster (`heart_speed`), fully covering 0.3 s after her last word (`heart_cover_after`). Her last caption stays up until then and her last frame holds under the hearts, so no line is cut off.
- **Captions are one line at a time (Kurt, Dec 18)**, spoken or English. A line ends at a sentence mark, a comma (2+ words) or when full (`max_words` 5, `max_chars` 24). It never ends on a word that leads into the next (`no_end_words`: "My professional advice: do" is wrong) and never leaves one word alone before a comma. Captions never overlap.
- **Zooms: snappy but smooth (Kurt, Dec 18, from his own edit).** A punch-in eases in from the last framing over `zoom_move.push_s` (slow-fast-slow); a zoom-out snaps. `"snap": true` on a cut makes a hard punch-in.
- **Watermarks:** `hide_bottom` in the recipe keeps that many source rows out of frame (zooms scale up just enough).
- **Title line 2 always (Kurt, Dec 18)**, drawn in front of her hair (`title.line2_front`) so the caps stay big behind her head.
- **Title size:** the style `size` (176) is the maximum; long titles shrink to fit 84% of the width (Kurt picked the "HIGH STANDARDS / DON'T SCARE HIM OFF" look).
- **Round-2 notes (Kurt, Dec 15):** every cut ends with up to 0.35 s of breath (`breath`, stops before the next spoken word). Captions never spill into the next cut and slide-fade up fast (`caption.slide`). Two-line captions keep the red key words together on one line. The title auto-fits above her head in the first 3 s (joins to one line, goes higher, then shrinks); the script line stays smaller but at least `line2_min`.
