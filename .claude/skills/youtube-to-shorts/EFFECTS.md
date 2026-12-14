# Effects catalog (20)

Add effects per clip in `clips.json`:

```json
"effects": [
  {"type": "snap_zoom", "at": 2898.0, "dur": 2.4, "hits": [0.1, 1.3]},
  {"type": "liquid_glass", "at": 2932.2, "dur": 3.0, "title": "500 people. Zero hugs."}
]
```

**Timing**
- `at` is the start in **source-video seconds**, read from `fine.json`, so effects land on words. `t` (clip seconds) also works.
- `dur` is the length in seconds.
- Any other times inside an effect (`hits`, `cut`, `break_at`, …) count in seconds from the effect's own start.

**Shared options**
- `accent`: a color like `"#FFE100"`. It can be set per effect, or once at the top of clips.json.
- `sfx: false` turns off the effect's sound.
- `hide_hook` / `hide_caps`: true/false, to override when the headline box and captions get hidden.

**Media**
- `media`: an image or video path, or footage from the source video as `{"src": [start, end], "crop": [w,h,x,y]}`. Leave out `crop` to use the full 16:9 frame.
- The episode's other camera angles make good B-roll, e.g. the host's reaction.
- Don't invent evidence. Use the user's own files, or this video.

**Cutout:** effects marked 🧍 cut the person out with the matting model. They need a clear single speaker and look best on the focus close-up.

| Effect | `type` | What it looks like | Use it for | Parameters (defaults) |
|---|---|---|---|---|
| Snap Zoom | `snap_zoom` | Quick punch-ins on the face with a tiny shake and whoosh | The single most important word or line | `hits` [0] (local s), `zoom` 1.28, `scales` per hit, `release` .3 |
| Digital Zoom | `digital_zoom` | Slow push-in, eases back at the end | Emotional or serious stretches; hides jump cuts | `zoom` 1.18, `release` .4 (0 = hard reset at a cut) |
| Zoom Through Cut | `zoom_through_cut` | Rushes into the face, flashes, bursts out on the next shot | A part boundary (jump cut) between two thoughts | `cut` (local s, where the clip's cut is), `zoom` 3.0. Centre the window on the cut |
| Dolly Zoom 🧍 | `dolly_zoom` | Vertigo: she stays put while the room stretches | A surprise, realisation or "wait, what" | `amount` 1.5, `media` optional replacement background |
| Zoom Portal | `zoom_portal` | A ringed iris opens onto another view, then closes | Cutting to another place or angle ("that day at PICC…") | `media` **required**, `expand_at` .55, `close` true, `center` [540,1060] |
| Frame Escape 🧍 | `frame_escape` | Shot shrinks to a framed card and her head pops out over the edge | "Breaking out", standing out, a bold claim | `label` text under card, `scale` .82, `cut` .88 (how much of the head escapes) |
| Frame Break 🧍 | `frame_break` | Framed shot shatters into shards; she bursts through to full size | Impact moments: "and then everything broke" | `break_at` .45 (local s) |
| Orbit 🧍 | `orbit` | 3–6 cards circle her at chest height, passing behind and in front | Listing related ideas or credentials | `items` 3–6 short words or image paths, `speed` .2, `rx` 470, `ry` 150 |
| Paper Cutout 🧍 | `paper_cutout` | She becomes a white-bordered sticker on paper, stop-motion jitter, ransom-note title | Playful or personal-brand beats, intros | `title` (≤12 chars works best), `paper` "#EFE6D2" |
| Studio Reveal 🧍 | `studio_reveal` | A light bar sweeps across, swapping the room for a lit studio set with rim light | A big announcement, "here's the truth" | `reveal_at` .2, `bg_top`, `bg_bottom`, `key` colors |
| Green Screen 🧍 | `green_screen` | Background swapped for footage or an image | Putting her "in" the place she's talking about | `media` **required**, `bg_blur` 0, `dim` .12 |
| B-roll Overlay | `broll_overlay` | Rounded window with footage floats in at the top while she keeps talking | Showing what she's describing | `media` **required**, `label` chip, `box` [80,250,920,518] |
| Phone Mockup | `phone_mockup` | The clip (or media) plays inside a tilting phone over a blurred background | Social posts, DMs, "I posted this…", or a meta moment | `media` optional (default: the clip itself), `title`, `tilt` 16 |
| Magazine Cover 🧍 | `magazine_cover` | Freezes on a pose with shutter flash; masthead behind her head, cover lines, barcode | A defining pose or a "cover star" moment | `title` masthead, `items` ≤4 cover lines, `issue` text. Picture freezes; audio continues |
| Liquid Glass | `liquid_glass` | Frosted, refracting glass panel with a short message | A one-line takeaway or quote card | `title`, `subtitle`, `box` [70,930,940,300] |
| Headline Storm | `headline_storm` | 1–3 newspaper headlines slam in with shake, then clear for one yellow payoff | Myths or objections followed by the answer | `items` 1–3 (≤26 chars), `payoff`, `gap` .45, `resolve_at` |
| Checklist | `checklist` | Glass panel; items tick off one by one | Steps or rules she actually lists | `title`, `items` 1–4, `tick_times`, `bottom` 1660 |
| Checklist Pop | `checklist_pop` | Quick white pills with yellow checks pop in | A rapid "do this, this, this" | `items` 1–4, `gap`, `y` 860 |
| Chat Takeover | `chat_takeover` | Screen turns into a chat thread with typing dots and pops | Retelling a real exchange or Q&A | `title` chat name, `items` `"them: …"` / `"me: …"`, `times`, `me_color` "#0A84FF" |
| Growth Curve | `growth_curve` | Line chart draws itself, area fill, number counts up | Real numbers she cites | `points` 2–8, `labels`, `title`, `source` (required: where the numbers come from), `prefix`, `suffix`, `decimals` |

## Choosing effects
- **How many:** 1–3 per Short.
- **Spacing:** at least ~6 s between effects.
- **Never on the hook line:** the first 2 s belong to her face and the headline.
- **Anchor to speech:** start the effect on the word it emphasises, using `fine.json` times.
- **Length:** most effects read best at 2.5–4 s. Snap Zoom works at 1.5–3 s; Zoom Through Cut at 1.2–1.6 s, centred on the cut.
- **Text in effects:** only words she actually said, or a faithful summary of them.
  - Chat lines must be real exchanges from the video.
  - Growth Curve needs real numbers and a source; if she gives no numbers, don't use it.
- **Captions and headline:** effects that carry their own text hide them automatically while they run. Don't stack two text-heavy effects back to back.
- **Mood:**
  - Emotional clips: Digital Zoom, Dolly Zoom, Liquid Glass, Magazine Cover.
  - Hot takes: Snap Zoom, Headline Storm, Frame Break, Checklist Pop.
  - Story or explainer: B-roll, Zoom Portal, Green Screen, Chat Takeover, Orbit.
- **"Let Claude pick":** choose 1–2 that fit the clip's content and mood by these rules, and say which you chose in the handoff.
