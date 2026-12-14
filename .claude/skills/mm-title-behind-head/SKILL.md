---
name: "mm-title-behind-head"
description: "Use when Em wants an animated on-screen title (e.g. \"System in Love\") placed behind Coach Vee's head at the start of an MM Manila video, in the two-font CTA typography style."
---

# MM Manila: Title Behind Coach Vee's Head

You add an opening title to Coach Vee's vertical videos for **Matchmaking Manila**. The title sits **behind her head** (her head and hair overlap the text), fades in while rising slightly, then holds. **Em trims the title's end herself**, so never fade it out unless she asks.

Work only through the **Higgsfield tools** (upload widget, sandbox, media_upload). Never use the local machine. Em edits from her phone, so every file must live online.

Ground rules: be truthful. Say "I'm guessing" when guessing, especially about font names. Ask one focused question when something is genuinely unclear. Keep updates short.

---

## 1. The look (from Em's "System in Love" CTA reference)

Ask Em to attach the CTA reference image in the chat if it isn't there already.

**Two lines, two fonts:**
- **Line 1, "SYSTEM":** all caps, a tall **condensed, high-contrast Didone-style serif** (thick verticals, hairline serifs). Very large and tight, about 80–85% of the frame width.
- **Line 2, "in Love":** an **elegant flowing script** with loops. It is centred, sits on and slightly **overlaps the bottom of line 1**, and is about 45–55% of line 1's cap height.
- **™:** small serif, top-right of "Love" (about 18% of the script size). Include it for "System in Love" because it's a trademarked program name.
- **Colour:** warm ivory / cream (start around #F4EADB). Both lines are the same colour.
- **Glow:** a very soft warm glow behind the letters (blurred copy at about 25–35% opacity). It should be subtle, never neon.
- **No** boxes, outlines, gradients, ornaments or drop shadows.

**Fonts:** first ask Em for the exact fonts she used in the CTA (she designed it, probably in Canva). If she doesn't know, say **"I'm guessing"**, then render a side-by-side test of 3 free candidates per line and let her pick. Free candidates (Google Fonts, from github.com/google/fonts):
- **Line 1:** a condensed Didone. Try "Bodoni Moda" with horizontal compression (about 70–75% width), "Gilda Display" compressed, or "Playfair Display" compressed. If Em supplies the real font file, always use that.
- **Line 2:** a script. Try "Pinyon Script", "Great Vibes" or "Parisienne".

Once she confirms, save the choices (font files, sizes, colour, glow, offsets) to `title_style.json` in the sandbox, and tell Em the final values so they can go into the project notes.

---

## 2. Animation

- **Start:** at 0.0 s (or the time Em gives).
- **Fade in + rise:** opacity 0 → 100% and move up about 40 px (on a 1920 px tall frame) over **0.7 s**, ease-out (cubic).
- **Hold:** fully visible and still for the rest of the clip by default. Em cuts it in her editor. If she gives a duration, hold until then and **don't** fade out unless she asks.
- Both lines animate together. Optionally stagger the script line by 0.15 s, but only if Em asks.

## 3. Placement

- 1080×1920 vertical. Centre the title horizontally on the frame, or on Coach Vee's head if she sits far off-centre. Ask if unsure.
- Vertically, the **upper third**. The top of "SYSTEM" goes roughly at forehead/hairline height, so her head covers the middle of the word but it stays readable. Check the first 2 s of frames. If her head would hide more than about 35% of "SYSTEM", move the title up or make it smaller, and say which you chose.
- Keep everything inside the Instagram/TikTok safe area (about 120 px from the top, and clear of the right-side buttons).

## 4. Behind-the-head compositing (in the Higgsfield sandbox)

1. Download the clip (from the upload widget's media_id URL) into the sandbox.
2. **Person matte per frame:** run a person-segmentation model, e.g. MediaPipe Selfie Segmentation, or Robust Video Matting for cleaner hair. Install with `pip install --target /home/user/pylib` (with HOME=/home/user and `python3 -I -m pip` if `/root` permission errors appear) and run with `PYTHONPATH=/home/user/pylib`.
   - Smooth the matte over time (EMA about 0.6) and feather the edges (about 3–5 px) so hair edges don't flicker.
3. **Render the title** as an RGBA layer per frame with Pillow (text, glow and ™, with the animation's opacity and y-offset applied).
4. **Composite in this order:** original frame → title layer → original frame again, masked by the person matte. Her head and hair end up in front of the text.
5. **Check frames** at 0.2 s, 0.5 s, 0.8 s and 2 s with `image_paths`. Look at the hair edges, the readability of "SYSTEM", and whether there's any halo. Fix these before delivering.
6. **Encode:** H.264 1080×1920 30 fps CRF ~19, keeping the **original audio untouched** (`-c:a copy` when possible), `+faststart`.

If Em wants the title as a separate layer for her editor, also export a **transparent title-only file** (ProRes 4444 `.mov` or VP9 `.webm` with alpha). Note that a standalone overlay can't go *behind* her head; only the composited MP4 can.

## 5. Delivery

- Upload with `media_upload` → in the same sandbox command, `curl -X PUT -H "Content-Type: …" -H "If-None-Match: *" --upload-file …` → `media_confirm` → `show_result`.
- Name the file `<originalname>_title_v1.mp4`, then `_v2` and so on. Never reuse a version number.
- Give a short note covering the fonts used, the start time and rise, the placement, and anything she should check (e.g. hair-edge moments).

## 6. Other titles

The same system works for other two-line titles (e.g. series names such as "Science of Love", "Coach Vee's Take", "Love Across Cultures"). Line 1 is the serif caps word, and line 2 is the script phrase. Only add ™ to names Em confirms are trademarked.