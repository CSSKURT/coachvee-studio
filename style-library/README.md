# Style library

This is where Kurt shows the AI how he wants videos to look.

## How Kurt uses it
1. Drop a reference video or screenshot into **`inbox/`** (or into the Drive folder "Coach Vee Brain / Style References" from a phone).
2. Optionally add a note with the same name ending in `.txt`, saying what you like about it. For example: "love the soft cream captions and the slow zoom on the punchline; hate the fast cuts".
3. Tell Claude: "analyse the new style references". Claude turns each one into a **style card** and suggests a **preset**.
4. Approve, change or reject the preset. Only approved presets are used in real videos.
5. When making a video, say which preset to use, for example "make this in Soft Premium".

## What Claude does with each reference
1. Moves the file to `references/<REF-ID> <short name>.<ext>` (REF-001, REF-002, …) and logs it in the Brain's Style References tab, crediting the creator.
2. **Measures what can be measured**, using the engine's own tools: cuts per 10 seconds (shots.py), caption position, size and words on screen (from a frame grid), colour look (average brightness, warmth, saturation), how often effects or zooms appear, length and hook timing.
3. **Describes what can't be measured**: the mood, the type of hook, the pacing feel, the music style.
4. Writes `cards/<REF-ID>.md` with two lists:
   - **Borrow:** pacing, caption style, colour feel, transitions, layout.
   - **Don't copy:** their footage, words, audio, logo, exact on-screen text, and anything that would make it look like their brand.
5. Groups similar cards into a **preset** in `presets/<name>.json`, mapped to settings the engine understands: caption font, colour, size and position; hook title style; which effects are allowed and how often; target cut pace; colour look; length. It is saved as `approved: false` until Kurt says yes.
6. Shows Kurt a test render of one existing clip in the new preset, side by side with the old style, before asking for approval.

## Folders
```
style-library/
├── inbox/        ← new uploads land here
├── references/   ← analysed references, renamed REF-001 …
├── cards/        ← one style card per reference
└── presets/      ← named presets (JSON), approved: true/false
```

## Rules
- A preset borrows from 2 or more references, or is clearly changed from one, so no single creator's look is cloned.
- Coach Vee's brand comes first: premium, warm, intentional. If a reference clashes with that, the card says so.
- Reference files stay private to the team; they are study material, never posted.
- **Replicating a reference (Kurt, Dec 16):** the editor must be able to rebuild one reference reel's style closely (pacing, captions, layout, colour, transitions) on Coach Vee's footage. Kurt then puts his own spin on it, and that version becomes the preset. Their footage, words, audio and logo are still never used.
