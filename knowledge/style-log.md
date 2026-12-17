# Kurt's style log: every note, what it changed, where it lives now

Kurt is the director of the look. This file records **every look note he gives, in his own words**, with what was changed and which setting now holds it. It is the trail another editor (person or AI) can learn Kurt's taste from, and the source for the shareable style package.

How to use it:
- Add a row for every look note, the same day, before or with the change. Quote Kurt exactly; add a short "why" only if he gave one.
- "Where it lives" names the one home of the setting (see CLAUDE.md "How changes work"). A note about one video only says "J00xx recipe".
- Story notes (hook, order, which lines) are not look notes; they go to the Review Log and the learning design.
- The current look itself lives in the style files: talking reels `.claude/skills/talking-reel/styles/house.json`, filler reels `.claude/skills/filler-reel/styles/<name>.json`. Kurt's quality bar: `knowledge/editing-team-plan.md` ("First approved reel").

## Where the house look came from (before this log)
- Dec 13: measured from Kurt's own finals OUTPUT417-446 and his Katana Lab chat (`editing-team-plan.md` section 2).
- Dec 15: J0002, three rounds of Kurt's notes, summarised below from CHANGELOG (his exact words weren't kept then).

| Date | Job | Kurt's note (summary, Dec 15) | What changed | Where it lives now |
|---|---|---|---|---|
| Dec 15 | J0002 r1 | Client voice sounded male | Picked voice sample 2: pitch 1.07, formants kept | house.json `client_voice` |
| Dec 15 | J0002 r1 | Title behind her head; heavier title font; bigger captions | MediaPipe cut-out title, Bodoni Moda Black Display | house.json `title` |
| Dec 15 | J0002 r1 | Music under every reel; final reels 59 s or less | Music bed ducked under speech; 59 s cap | recipe `music`; talking-reel make_reel.py |
| Dec 15 | J0002 r2 | Fonts from Kurt's 3 edits; English subtitles; music through the outro | Montserrat captions + red heavy italic key words; `en` per cut | house.json `caption` |
| Dec 15 | J0002 r2 | Hearts outro; captions as whole sentences; title size he picked | Green-screen hearts keyed over the end, faster (0.75) | house.json `heart_*`, offers.json |
| Dec 15 | J0002 r2 | Cuts clipped her words; captions overlapped | 0.35 s breath at cuts; slide-fade-up captions | house.json `breath`, `caption.slide` |
| Dec 15 | J0002 r3 | Caption lines spacing | Tight even leading 1.08, key words 80 | house.json `caption.leading`, `key_size` |
| Dec 15 | J0002 | Approved v2A and v2B | | |

## Log (from Dec 18, Kurt's exact words)

| Date | Job | Kurt's note (exact words) | What changed | Where it lives now |
|---|---|---|---|---|
| Dec 16 | all | "I still want to tweak how the final reels look moving forward" / to change: "Colour and ending" | Waiting for his details | |
| Dec 16 | all | "I also want to add reference reels it would take from, the editor will need to be able to replicate reference reels and I will be the one to put a spin on those reels" | Replication rule added | style-library/README.md |
| Dec 18 | all | "lets put aside filler reels for now ... for now lets focus on interview reels and client talk reels" | Filler reels paused | this log |
| Dec 18 | J0003 → house | "the title doesnt match the color grading of the scene its in, change the color" | Options shown; Kurt picked "red pop" (Dec 18), then asked for natural skin (next rows) | house.json `title.color` |
| Dec 18 | J0003 → house | "this type of title needs to have another 2nd line that supports the idea of the main title" | Every title gets a script line 2 that supports it; drawn in front of her hair so the 2-line caps stay big. J0003: "date who he is today" | house.json `title.line2_front`; story-editor.md |
| Dec 18 | J0003 → house | "the scene is also not popping with color and looks boring, color grade in a way to match coach vee's brand" | 4 options shown, brand kit asked for | house.json `grade` |
| Dec 18 | J0003 → podcast reels | "the lifeoverwhiskey link at the bottom should be removed, find a way to remove it or mask over it" | Cropped out: `hide_bottom` keeps those rows out of frame, zooms scale up just enough (J0003: 80 px) | recipe `hide_bottom`; make_reel.py |
| Dec 18 | all | "Zooms need to feel snappy but smooth" (reference: D:\Kurt\Downloads\v1_heart_f_3aea24a2-a430-4bea-b3f7-c928744ef5ee.mp4) | Measured his edit: eased pushes (slow-fast-slow), 2x in 0.75 s and 1.4x in 1 s. Now punch-ins ease in over 0.45 s, zoom-outs snap | house.json `zoom_move` |
| Dec 18 | all | "\"My professional advice: do\", the \"do\" should be the next line, no one wants an incomplete word ... as much as possible sentence lines are only 1 at a time not 2 lines at the same time" | One line at a time; a line never ends on a lead-in word (do, the, not, sa, ang...) or leaves one word alone before a comma | house.json `caption.one_line`, `no_end_words`, `max_words` 5, `max_chars` 26; make_reel.py `chunks` picks the best break (never 1 word alone, never a lead-in word at the end) |
| Dec 18 | J0003 r2 → house grade | "red pop is good but the skin tone and color of the people are offlooking now, it needs to look natural while making the text and displayed ideas pop" | "Natural red pop": +10% contrast, cooler shadows, vibrance weighted away from skin. Skin measured 26 → 32 saturation (red pop was 41). Title caps now brand red #D9262E | house.json `grade`, `title.color` |
| Dec 18 | J0003 r2 → house | "apply a vignette but super subtle" | vignette angle 0.32 (default 0.63 is strong) | house.json `vignette` |
| Dec 18 | J0003 r2 → house mix | "I also need the speaking voices to differentiated from the background, have it higher in volume when volume mixing" | Music 0.22 → 0.12, ducks harder under speech, end card 0.5 → 0.35; voice gets rumble cut, light compression, presence at 3.2 kHz. Recipes no longer set their own music level | house.json `mix`, `voice_fx` |
| Dec 18 | J0003 r2 → captions | "the subtitles are not timed right, a filipino phrase does not start with the translated english word, it has to be timed to a tea, and need proper contextual translations. Even with 1-to-1 english words, the timing is off" | English cuts use her own word timings. Tagalog lines are phrase pairs (spoken phrase → contextual English), each English phrase starts and ends with its spoken phrase | make_reel.py `timed_pairs`; recipe `en` list; story-editor.md |
| Dec 18 | J0003 r2 → cuts | "the cut is abrupt and you can see the next scene for a split second right before we switch camera shots. Make sure that spoken lines are still intact when cuting, implement a j-cut or an l-cut if necessary" | Engine finds the source's camera changes. Near a cut edge (≤0.5 s) the picture switches at the camera change and the neighbouring cut fills in (J/L-cut), audio stays whole; else the last clean frame holds | make_reel.py `render_video`; house.json `flash_max` |
| Dec 18 | J0003 r2 → zoom | "the zoom can be smoother, it needs to be linear and smooth and not going down and then zooming like what you just did (add some momentum, add some rhythm to how you zoom)" | Steady push at +1.2%/s in every cut, no easing, never zooms out inside a cut; cuts alternate wide/close (1.0 / 1.12) for rhythm | house.json `zoom_move.speed`, `zoom_pattern` |
| Dec 18 | J0003 r2 → house | "you should be able to upscale the final video a little bit ... apply a subtle upscale for our reels" | Every frame resized from source with Lanczos (sub-pixel), then light denoise + sharpen (hqdn3d, cas 0.5) | house.json `enhance` |
| Dec 18 | J0003 r2 → cuts | "when coach vee says potential she freezes onscreen but she is still audible ... please fix, and check the 2 latest videos if any of this mistakes got through" | Cause: round-1 fix froze the source over "potential" to hide a host. Back to the unfrozen source; where a camera change cuts into her line and no neighbour shot is clean, her last clean moment plays in gentle slow motion, never a still. Render prints PICTURE SLOWED/HELD; QC check 9 added. Also: 24 fps podcasts saved at 30 repeat every 5th frame; the engine now removes those repeats first (no 0.1 s hitches) and blends frames in slow motion. Scanned J0002, J0004, J0003: only J0003 had it | house.json `slow_fill`; make_reel.py; qc-checker.md |
| Dec 18 | J0003 r2 → cuts | "when she says \"on the potential\", she slows down and it looks like she doesnt get to finish her sentence ... I dont want the viewer noticing these errors and the videos need to look like theyre not slowing down" | No slow motion anywhere. When the camera leaves her mid-line, her picture is stretched over the whole cut (at most 7% slower, invisible) so her last word lands on her face; silent gaps get a quiet moment of her from the same footage at normal speed | make_reel.py `render_video`; house.json `min_speed` |
| Dec 18 | all → endings | "the ending portion of every reel needs time to breath but they shouldnt look too slowed down, the viewer needs time to digest the audio and text then the outro with the hearts play" (I had read his Dec 15 rule as: hearts cover 0.3 s after the last word) | After her last line (+0.35 s breath) the picture stays on her 0.8 s more at normal speed, last caption still up, music rising; then the hearts start (they used to start before she finished). Her picture keeps moving under the hearts | house.json `end_breath` |
