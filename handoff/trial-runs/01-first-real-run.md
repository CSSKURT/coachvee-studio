# Trial run 1: the first real run (Dec 13–18, 2026)

**Goal:** test the whole system on real footage, from planning to an edit that meets Kurt's standard. Learn his style along the way and write it down.

**Short answer:** it works end to end.
- The AI planned 4 ideas and edited 2 versions of each.
- Kurt approved both client-talk ideas for posting.
- The podcast reel needed 2 rounds of notes. After them, Kurt said: "This is good."
- Along the way, 21 of Kurt's look notes became permanent settings.
- The biggest problem wasn't the technology. The AI kept "fixing" things by adding effects Kurt never asked for. That lesson is now a written rule.

---

## 1. The jobs in this run

| Job | Type | Offer | Test question (A vs B) | Rounds | Outcome |
|---|---|---|---|---|---|
| J0002 | Client talk | Strategic Consultation | Client's line first vs Coach Vee's line first | 3 | **Approved by Kurt** (Dec 15) |
| J0003 | Podcast reel (Coach Vee on *Life Over Whiskey*) | Masterclass | The verdict first vs the story in order, verdict last | 2 | **Look approved ("This is good")**; not final-approved for posting yet |
| J0004 | Client talk | Strategic Consultation | Client's voice first vs Coach Vee first | 1 | **Approved by Kurt** (Dec 16) |
| J0005 | Filler (text-hook) reel | Masterclass | Hook as a question vs a statement | 1 | **Paused**: Kurt moved focus to interview and client-talk reels |

Client details stay out of this report on purpose. The screenshots use J0003 only, a public podcast appearance.

---

## 2. Step by step: what happened at each stage

### Step 1: Footage → Footage Library (Librarian agent)
- Raw clips went into Drive `EDITOR | Coach Vee Content / 1 RAW`, named like `PODCAST_2026-02-12_life-over-whiskey_01.mp4`.
- The Librarian agent made a full transcript of each clip and listed its top moments in the **Footage Library** tab. Its first run covered 2 client talks, 1 interview and 1 B-roll clip.
- **Learned:**
  - HDR clips need converting to normal colour first.
  - When Coach Vee is a podcast guest, the transcript doesn't say who is talking. The agent has to find her by the camera shot.

### Step 2: Ideas (Content Strategist, on Jef's phone)
- The Strategist is a Claude project on claude.ai that reads and writes the Pipeline Sheet.
- For each idea it wrote:
  - the angle, the hook for the first 3 seconds, and the on-screen title
  - the Instagram caption (Taglish, in Coach Vee's voice), the offer, and the source timestamp
  - one A/B test question, and a virality score it labels as a guess
- Example: J0003, "Stop dating his potential," from 51:22–52:10 of the podcast, leading to the Masterclass.
- **Gate 1:** Kurt or Jef approved each idea in the Sheet.

### Step 3: First cut (Story editor + Finisher + QC)
- **Story editor:**
  - Got word-level timings with Whisper on the PC's GPU.
  - Checked who was speaking, since a host's voice must never be passed off as hers.
  - Wrote `recipe.json` with versions A and B.
- **Finisher:** rendered both in the house style: title behind her head, captions with red key words, grade, zooms, music, and the offer's hearts end card.
- **QC checker:** checked every version before Kurt saw it: sound level, captions against the audio, privacy, end card, frozen or flashing frames.
- The files went to Drive `2 REVIEW/<Job>` and to the Telegram "Coach Vee Edit Room".

### Step 4: Kurt's notes → revisions
This is where the system learned his style. All of his notes are in [`knowledge/style-log.md`](../../knowledge/style-log.md), in his exact words.

**J0003, round 1 notes (Kurt's words):**
- "the title doesnt match the color grading of the scene its in"
- "this type of title needs to have another 2nd line that supports the idea of the main title"
- "the scene is also not popping with color and looks boring"
- "the lifeoverwhiskey link at the bottom should be removed"
- "Zooms need to feel snappy but smooth" (he gave a reference video)
- "\"My professional advice: do\", the \"do\" should be the next line" and "sentence lines are only 1 at a time"

**J0003, round 2 notes:**
- "red pop is good but the skin tone ... offlooking now, it needs to look natural"
- "apply a vignette but super subtle"
- Voices louder than the music
- Subtitles "timed to a tea" with contextual translation of the Tagalog
- "you can see the next scene for a split second" at a cut (use a J-cut or L-cut)
- Zoom "linear and smooth ... add some momentum, add some rhythm"
- "apply a subtle upscale"

**Then four rounds on one problem: how the reel ends** (see section 4).

![Before and after the notes](../images/01-before-after.jpg)

![Captions before and after](../images/02-captions.jpg)

### Step 5: Approval → posting
- **Gate 3 (Kurt only):** approved files are copied to Drive `3 READY TO POST`.
- A person posts both versions as Instagram trial reels. The AI never posts.
- **Not reached in this run:** nothing has been posted yet, so the Results analyst has no numbers to learn from.

---

## 3. Numbers from this run (measured)

| What | Number |
|---|---|
| Ideas planned and edited | 4 (8 versions) |
| Ideas approved for posting | 2 (J0002, J0004) |
| Kurt's look notes captured, in his words | 21 (plus 8 from J0002, summarised) |
| Notes the QC agent caught before Kurt saw them | caption line breaks, Tagalog subtitle timing, a host's line at a cut, hearts covering her last word, and more (see `qc-v2.md` on the PC) |
| J0003 renders during round 2 | 24 (12 per version) |
| Time to render one J0003 version | 270–443 s (4.5–7.4 min) |
| Time to render one client-talk version (J0002) | 114–207 s (about 2–3.5 min) |
| Loudness of every final | −14 LUFS (Instagram's target) |

---

## 4. What went wrong (and the fix)

**Everyone reading this should know this part.**

The problem started with one host shot at a cut in J0003. Each "fix" created the next problem:

| Round | What the AI did | What Kurt saw |
|---|---|---|
| 1 | Froze the picture to hide the host shot | "she freezes onscreen but she is still audible" |
| 2 | Played her picture in slow motion instead | "she slows down ... it looks like she doesnt get to finish her sentence" |
| 3 | Added a pause before the hearts and filled it with a quiet shot of her | "the ending repeats another shot, please dont repeat anything" |
| 4 | Added a new "ending shot" that eased down in speed | "you added another clip after the last sentence ... please reaassess your decisions as you are repeating mistakes" |
| 5 | **Went back to the rule Kurt had already approved on J0002:** the hearts play over her last sentence, and nothing is added after it. Also fixed the cause of the glitch: a ghost frame from mixing frames across a camera change. | "This is good" |

**Root cause:** the AI treated each note as permission to invent something new. Kurt wanted the approved rule kept and the one named problem fixed.

**What changed so it doesn't happen again** (written into [`style-log.md`](../../knowledge/style-log.md) and the AI's memory):
1. An approved rule stands until Kurt changes it in so many words.
2. Fix exactly what the note names. Add no new shots, pauses, cutaways or speed effects. If a fix seems to need one, show Kurt the option first.
3. Fix the cause, not the symptom. Patches on top of patches make new visible problems.
4. Before sending, check every spot Kurt named, and every cut, frame by frame at full frame rate.

![The ending as approved](../images/03-ending.jpg)

---

## 5. What went well

- **Kurt never touched a file.** He gave notes in plain words, and each one became a setting in one place, logged and undoable.
- **The QC agent caught real problems before Kurt did.** It found one-word caption flashes, late subtitles, a host's line at a cut, and the hearts covering her last word.
- **His style is now portable.** [STYLE-GUIDE.md](../STYLE-GUIDE.md) holds it in editor words with exact numbers, so another editor or another automated editor can copy it.
- **A/B stays a clean test.** Both versions share the look, title and music, so later results will show which storytelling choice worked, not which colour.

## 6. Still open after this run

- J0003: Kurt's final approval for posting.
- QC warnings that are Kurt's call:
  - two short host reaction shots
  - a small pose jump on the same camera where a stray syllable was cut
- Brand kit from Kurt: exact colour codes, a LUT, and his best-graded reels.
- First trial-reel results, which will teach the Strategist what works.
- Filler reels: paused.

## 7. What to watch in trial run 2

- A larger batch of new footage. Does the house look hold without new notes?
- Count how many notes per reel Kurt still gives. That's the best measure of how well the style was learned.
- Note time per reel: from footage to approved, both people-time and PC-time.
