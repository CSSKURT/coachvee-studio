# Kurt's editing style: the house look for Coach Vee talking reels

**Who this is for:** a video editor, or someone building their own automated editor, who wants to edit the way Kurt does.

Every rule below is given three ways:
- **in editing words**, so you can do it by hand in Premiere, Resolve or CapCut;
- **as exact numbers**;
- **with where it lives**, so you know which setting in [`house.json`](../.claude/skills/talking-reel/styles/house.json) to copy.

Where it matters, Kurt's own words are quoted. All of his notes are in [`knowledge/style-log.md`](../knowledge/style-log.md).

> **The one-line version:** clean, warm, premium. A big red serif title behind her head, one short caption line at a time with the key word in red italics, a natural colour pop, steady slow push-ins, voice clearly over soft music, and hearts sweeping in over her last sentence into the offer card.

![The house look, annotated](images/01-before-after.jpg)

---

## 1. Format
| Rule | Value | Setting |
|---|---|---|
| Vertical, full HD | 1080 × 1920, 30 fps | `size`, `fps` |
| Length | 59 s or less, including the end card | engine |
| Loudness | −14 LUFS (peaks about −2 dBFS) | `loudness` |
| Her eyes sit about a third of the way down | 36% from the top | `face_height` |

## 2. The title (first ~6 seconds)
**In editing words:** a tall, heavy serif headline in capitals, sitting **behind her head**: her hair overlaps the letters, like a magazine cover. Under it, a handwritten script line that adds meaning. Both fade in and rise a little, hold, then fade out.

| Rule | Value | Setting |
|---|---|---|
| Line 1 font | Bodoni Moda Black Display, squeezed narrower, caps, 2 short lines | `title.font`, `squeeze` |
| Line 1 colour | Brand red **#D9262E** | `title.color` |
| Line 2 font / colour | Pinyon Script, cream **#F6EEE2** | `title.line2_*` |
| Line 2 placement | In **front** of her hair, overlapping the bottom of line 1 | `line2_front` |
| Timing | Fade in 0.7 s with a 28 px rise; hold 6 s; fade out 0.3 s | `fade`, `rise`, `hold`, `fade_out` |
| Behind her head | Her head is cut out (MediaPipe) and laid back over the title | `behind_head` |

Kurt's notes:
- "the title doesnt match the color grading of the scene its in, change the color." The red picks up her dress and the brand.
- "this type of title needs to have another 2nd line that supports the idea of the main title." Example: **STOP DATING HIS POTENTIAL** / *date who he is today*.
- Line 1 is 6 words or fewer, and it never repeats the caption.

## 3. Captions
**In editing words:** short phrases, **one line at a time, never two**. They're white, bold and clean, with a soft shadow and no outline. One or two key words per line are swapped for a bigger **red italic serif**. Each line slides up and fades in as she says it.

| Rule | Value | Setting |
|---|---|---|
| Font | Montserrat Bold, white, size 68 | `caption.font`, `size` |
| Key words | Playfair (heavy italic), red **#D9262E**, size 80 | `key_*` |
| Position | About 60% down the frame (y = 1150) | `caption.y` |
| Line length | Max 5 words / 26 characters | `max_words`, `max_chars` |
| Shadow | Soft, blurred (14 px), no outline | `shadow_*`, `outline` 0 |
| Animation | Slides up 14 px and fades in, 140 ms | `slide` |
| Line breaks | Break at sentence marks and at commas; **never end a line on a lead-in word** (do, the, not, to, and, sa, ang, ng…) and never leave one word alone | `one_line`, `no_end_words` |
| Timing | Each line appears with her **first spoken word** and leaves with her last, measured per word | engine (Whisper word timings) |
| Tagalog / Taglish | Show a **contextual English translation**, phrase by phrase. Each English phrase is timed to the spoken phrase it translates. | recipe `en` pairs |

Kurt's notes:
- "\"My professional advice: do\", the \"do\" should be the next line, no one wants an incomplete word."
- "it has to be timed to a tea, and need proper contextual translations. Even with 1-to-1 english words, the timing is off."

![Captions: before and after](images/02-captions.jpg)

## 4. Colour
**In editing words:** a "natural red pop". The background deepens and turns a little cooler, and her red outfit and the brand reds pop. **Skin stays natural.** That's the key constraint. Then a very subtle vignette and a light sharpen.

| Rule | Value | Setting |
|---|---|---|
| Contrast | +10% | `grade` (eq contrast 1.10) |
| Shadows | Slightly cooler (blue up 4%, red down 3%) | `grade` colorbalance |
| Vibrance | +18%, weighted **away from skin tones** (red 0.6, blue 1.4) | `grade` vibrance |
| Measured | Cheek saturation 26 → 32 (the rejected "red pop" option went to 41) | n/a |
| Vignette | Very subtle: angle 0.32 (ffmpeg's default 0.63 is strong) | `vignette` |
| Sharpening / upscale | Lanczos resize from the source, light denoise, contrast-adaptive sharpen at 0.5 | `enhance` |
| Retouch | Gentle under-eye smoothing that follows her face, strength 0.5 | `retouch` |

Kurt's notes:
- "red pop is good but the skin tone and color of the people are offlooking now, it needs to look natural while making the text and displayed ideas pop."
- "apply a vignette but super subtle."
- "apply a subtle upscale."

## 5. Zooms and rhythm
**In editing words:**
- Every shot **pushes in slowly and steadily**: linear, no easing, never zooming out inside a shot.
- Shots alternate **wide, then close (112%)**, so the hard cut between them gives the rhythm.

| Rule | Value | Setting |
|---|---|---|
| Push-in speed | +1.2% scale per second, constant | `zoom_move.speed` 0.012 |
| Wide / close pattern | 100% / 112%, alternating per cut | `zoom_pattern` |
| Burned-in logos or links at the bottom | Cropped out: the frame scales up just enough to hide them | recipe `hide_bottom` |

Kurt's notes:
- "the zoom can be smoother, it needs to be linear and smooth and not going down and then zooming ... add some momentum, add some rhythm to how you zoom."
- "Zooms need to feel snappy but smooth" (reference edit: hard cuts between angles plus smooth pushes).

## 6. Cuts
**In editing words:** never clip a word. Leave a small breath after each line. Never show a flash of another camera angle at a cut. If the footage switches angle mid-line, keep her sound whole and handle the picture with a J-cut or L-cut. Never freeze her, never slow her down visibly, **never use the same shot twice**.

| Rule | Value | Setting |
|---|---|---|
| Breath after a line | 0.35 s | `breath` |
| Camera-angle flash | Picture changes within 0.5 s of a cut edge are handled; none may show | `flash_max`, `scene_threshold` |
| If the camera leaves her mid-line | Her picture is stretched to cover it, at most 10% slower, which the eye can't see | `min_speed` 0.90 |
| If the camera leaves her in the breath | The cut just ends there: no cutaway | engine |
| Frame blending | Never across a camera change (this caused a "ghost frame" glitch) | engine |
| 24 fps footage saved at 30 fps | Duplicate frames removed first, so motion is smooth | engine (`decimate`) |

Kurt's notes:
- "you can see the next scene for a split second right before we switch camera shots. Make sure that spoken lines are still intact when cuting, implement a j-cut or an l-cut if necessary."
- "I dont want the viewer noticing these errors and the videos need to look like theyre not slowing down."
- "please dont repeat anything."

## 7. Sound
**In editing words:** her voice clearly on top. A soft music bed under the whole reel ducks hard when anyone speaks and comes up for the end card. Her voice gets a low-rumble cut, gentle compression and a touch of presence. Clients' voices are always disguised.

| Rule | Value | Setting |
|---|---|---|
| Music under speech | Volume 0.12, ducked hard (ratio 12) | `mix.music`, `duck_*` |
| Music under the end card | 0.35 | `mix.outro` |
| Voice | High-pass 70 Hz, compressor 2.5:1, +1.5 dB at 3.2 kHz | `voice_fx` |
| Client voice disguise | Pitch ×1.07, formants kept, so it still sounds like a woman, just not her. Never below 0.93, which sounds male. | `client_voice` |

Kurt's note: "I also need the speaking voices to differentiated from the background, have it higher in volume."

## 8. The ending
**In editing words:** **the hearts play on top of her last sentence.** A green-screen hearts transition sweeps in while she's still saying her last line, covers the screen just after her last word, and reveals the offer's end card. Nothing is added after her sentence: no pause, no extra shot, no slow-down.

| Rule | Value | Setting |
|---|---|---|
| Hearts speed | 25% faster than the original transition | `heart_speed` 0.75 |
| Full cover | 0.3 s after her last word ends, never before | `heart_cover_after` |
| Start | Never before her last sentence's own shot | engine |
| Under the hearts | Her own picture keeps moving | engine |
| End card | One per offer (one idea = one offer) | [`offers.json`](../.claude/skills/talking-reel/offers.json) |

Kurt's note: "please dont do this and just have the outro on top of the last sentence."

![The ending](images/03-ending.jpg)

## 9. Story (how the lines are chosen)
- Lead with the strongest line in the first 3 seconds.
- Then the example, then the why, then end on a line that lands.
- 35–50 s of talk.
- Cut anything that identifies a client.
- A and B differ in **one** storytelling choice only. For example: the verdict first vs the story in order with the verdict last.

---

## How Kurt gives notes (and how to take them)
1. **He's the director.** Show options when a choice changes the look, then use the one he picks.
2. **Once a rule is approved, it stays** until he changes it in so many words.
3. **Fix exactly what he names.** Don't add new shots, pauses or effects on your own. Trial run 1 lost four rounds to this.
4. **Check the exact second he named**, frame by frame, before sending it back.
5. **Write his words down** in the [style log](../knowledge/style-log.md), with what changed.

## Still to come from Kurt
- Brand colour codes and a LUT. The red **#D9262E** is matched by eye for now.
- His best-graded reels, as references.
