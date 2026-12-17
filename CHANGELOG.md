# Changelog

One line per change to how the system works: date, what changed, why, who asked. Newest first.
Routine job files (recipes, renders) don't go here.

- 2026-12-15: This folder is now a git save-point history (first save point "Starting point from the first Claude chat"), so any later change can be undone. Asked by Kurt.
- 2026-12-13: Added the filler-reel template (`.claude/skills/filler-reel`) with 3 starter styles: clean-box, bold-center, soft-premium. Not yet approved by Kurt. Asked by Kurt.
- 2026-12-13: Created the Pipeline Sheet "Coach Vee Content Pipeline" and the two-seat setup (Studio on the PC, Strategist on Jef's phone). Asked by Kurt.
- 2026-12-13: Created this project from the first Claude chat (Dec 10 to 13 work). Asked by Kurt.
- 2026-12-13: Added knowledge/editing-team-plan.md (draft of the Studio editing team, house style, Drive repository naming). Asked by Kurt.
- 2026-12-13: New talking-reel skill (story cut + house finish: title, red key-word captions, grade, under-eye retouch, punch-ins, client voice disguise, offer end card). Finisher A = styles/house.json, Finisher B = styles/bold-modern.json. Tested on IMG_9255 vs Kurt's OUTPUT433. Asked by Kurt.
- 2026-12-13: Pipeline Sheet: Client talk type, virality columns X-AB, Trial Results tab, statuses Trial posted / Shared to followers, Lists = 3 ideas x 2 versions. Drive repository "Coach Vee Content" with READ ME FIRST and 2 end cards. Asked by Kurt.
- 2026-12-13: Prompt 8 (Studio editing team), Strategist instructions (scores, offer map, A/T/C), CLAUDE.md, two-seat-studio.md, engine-and-qc.md, START HERE, SETUP GUIDE, JEF GUIDE updated for the 6-trial-reels-a-day plan. Asked by Kurt.
- 2026-12-13: Studio editing team built as Claude Code subagents (.claude/agents: story-editor, finisher, qc-checker, results-analyst); Prompt 8 = the Studio shift (1 PM-12 AM, 15-min checks, 9 PM summary, closing note); Start Studio.cmd starts the shift; make_reel renders A and B in parallel; filler reels end on the offer card. Dry run DRY-0001: story editor passed, its gaps fixed in story-editor.md. Asked by Kurt.
- 2026-12-13: Dry run DRY-0001 finished (story editor, 2 finishers in parallel, QC caught B's title on her forehead, finisher fixed it). Agent instructions tightened from what each agent reported (QC levels PASS/WARN/FAIL, title checked every 0.5 s, who-fixes-what, Whisper false hits, finisher look-fix rules). Render work folders now removed. Asked by Kurt.
- 2026-12-13: Added Prompt 9 (bring the engine's claim scoring, risk flags and clip selection into the new team; footage scout; score-vs-results check). To be built on the new account after setup Part D. Asked by Kurt.
- 2026-12-15: SETUP GUIDE: added 'Trial first' (both seats on one account, no Telegram) so Kurt can watch the data flow before setting up two accounts. Asked by Kurt.
- 2026-12-15: SETUP GUIDE trial section now lists exactly which Project and chats to create on the one-account trial (Strategist project + chats, Studio session, Builder session). Asked by Kurt.
- 2026-12-15: Coach Vee Content moved to Kurt's personal 5 TB Drive (S:\GDrive_Cache2027\My Drive\EDITOR   Coach Vee Content), with folders, end cards and READ ME FIRST. Old copy in the connector account retired. Asked by Kurt.
- 2026-12-15: Drive folder renamed to "EDITOR | Coach Vee Content" (on the PC: S:\GDrive_Cache2027\My Drive\EDITOR   Coach Vee Content, the | becomes a space). Asked by Kurt.
- 2026-12-15: Added knowledge/niche-research.md (Coach Vee vs Emily Lyons and Jillian Turecki reel metrics, Brody's method). Music folder added in 4 BRAND KIT/Music; final reels max 59 s (Kurt). 7 inspo reels in 5 INSPO REELS. Node.js updated to 26 for HyperFrames. Asked by Kurt.
- 2026-12-15: Title behind Coach Vee's head (MediaPipe cut-out) in house style + new title-behind-head skill/tool; heavier Bodoni title font; bigger captions; music bed with ducking; 59 s cap; client voice 1.07 formant-preserved. Asked by Kurt.
- 2026-12-15: Fonts rebuilt from Kurt's 3 edits (tall condensed Bodoni title auto-sized, Pinyon script, Montserrat captions + red heavy italic key words); English subtitles per cut ('en', checked by QC); reel music carries under the end card louder. Asked by Kurt.
- 2026-12-15: Heart green-screen outro keyed over the reel end (faster hearts, last line readable); English captions as whole sentences; caption ghost-shadow bug fixed; title capped at Kurt's chosen size. Green-screen outros copied to brand-kit and Drive End cards. Asked by Kurt.
- 2026-12-15: Cuts breathe (0.35 s), caption overlaps fixed + slide-fade-up, key words grouped on one caption line, title auto-fits above her head. Asked by Kurt (J0002 round 2 notes).
- 2026-12-15: Caption lines placed one by one on their baselines with tight even leading (1.08x), red key words 80. Asked by Kurt.
- 2026-12-15: J0002 v2A + v2B approved by Kurt; Kurt's quality bar recorded in editing-team-plan.md.
- 2026-12-15: Telegram connected (bot @coachvee_studio_bot, Kurt paired, Edit Room group added). Jef to pair later. Asked by Kurt.
- 2026-12-15: Telegram group fixed (bot group privacy off, re-added); group limited to Kurt until Jef pairs.
- 2026-12-15: SETUP GUIDE: migration checklist for the two new accounts + tonight's Telegram lessons. Asked by Kurt.
- 2026-12-15: Prompt 9 part 1: Story editor scores every clip's claims (claims.json, score in recipe), QC checks claim risk flags. Tested on DRY-0001. Asked by Kurt.
- 2026-12-15: New learning design (footage first, clean one-question A/B tests, Decision Log, Needs filming, free analytics): knowledge/learning-design.md, librarian agent, Sheet tabs Footage Library + Decision Log, Pipeline AC-AE, Trial Results S-U, Lists M-O, Drive 6 TRANSCRIPTS; agents, prompts, skills, guides updated. Asked by Kurt.
- 2026-12-16: First librarian run (2 client talks, 1 interview, 1 B-roll) into Footage Library + 6 TRANSCRIPTS; librarian.md gets HDR decode, type-check, speaker and VERIFY lessons. Asked by Kurt.
- 2026-12-16: Masterclass end card added (green-screen heart wipe, masterclass-gs.mp4, cover_at 1.77, its own key 0x00FE00); make_reel reads greenscreen_key per offer. Asked by Kurt.
- 2026-12-16: Lists: rejection reasons 'Not picked (another won)' and 'Test doesn't fit'; Strategist: 'Decided by' is the person. From the first Strategist run. Asked by Kurt.
- 2026-12-16: Start Studio.cmd fixed: the opening instruction must come before --channels (it was read as a channel name, so Claude quit at once). Found by Kurt.
- 2026-12-16: Decision: the Terminal Studio (Start Studio.cmd) is the Studio; desktop sessions don't pick up Pipeline rows. Asked by Kurt.
- 2026-12-16: Found: a desktop session's Telegram bot was swallowing group replies. Rule: one bot at a time. Found by Kurt.
- 2026-12-16: Offers with only a green-screen hearts card (Masterclass) now render: make_reel and make_filler use the hearts card alone when the plain card is missing; filler reels get the hearts wipe, music under the card, and the music start time. Asked by Kurt (Telegram, option 2).
- 2026-12-16: QC checker and talking-reel SKILL.md now quote the client voice pitch from the style file (house 1.07), not the old 0.84. Found by QC on J0004.
- 2026-12-16: Moved to the new Claude account and to S:\AI Editing Engine - SAH. Old Documents paths fixed (finisher, CLAUDE.md, SETUP GUIDE, engine-and-qc, history); agents and START HERE brought in line with the Dec 15 clean tests and with Supermetrics dropped; Prompt 8 catch-up now resumes rows left "In edit"; Kurt's decisions and the open jobs are in editing-team-plan.md. Asked by Kurt.
- 2026-12-16: Private GitHub backup (CSSKURT/coachvee-studio) plus engine-backup/ (launcher, benchmark, custom fonts). Client job folders stay out of it. Asked by Kurt.
- 2026-12-16: Telegram bot now starts only in the Studio window: plugin off in settings.local.json, switched on by Start Studio.cmd through .claude/studio-settings.json. Desktop sessions no longer swallow replies. Asked by Kurt.
- 2026-12-18: Librarian lessons: check big Drive copies are really online (Drive dropped one mid-copy), find Coach Vee by camera shot when she is a host, keep full-episode word timings in S:/yt-shorts/cache/words. Found adding the DZMM Mari-Tres episode for Kurt.
- 2026-12-18: knowledge/style-log.md: every look note from Kurt in his own words, what changed and where it lives, so his style can be shared later. Asked by Kurt.
- 2026-12-18: Kurt's J0003 notes: captions one line at a time with no dangling lead-in words; eased 'snappy but smooth' punch-ins (measured from his edit); title always has a supporting script line 2, in front of her hair; podcast watermarks cropped out (hide_bottom). Grade and title colour: 4 options shown, waiting for Kurt. Asked by Kurt.
- 2026-12-18: Kurt's J0003 round-2 notes: natural red-pop grade + red title, subtle vignette, voice above music, phrase-timed subtitles with contextual translation, J/L-cuts at camera changes (no flashes), steady linear zooms, Lanczos upscale + light sharpen. Picture stage rewritten (render_video). Asked by Kurt.
- 2026-12-18: QC v2 fixes: smarter caption line breaks (no 1-word flashes like 'do' / 'not'), hyphenated Tagalog words aligned to Whisper, cuts can be set exact ("exact": true), caption lines up to 26 chars. Found by QC on Kurt's round-2 notes.
- 2026-12-18: An exact cut's first subtitle starts with the cut (Whisper can be late on the first word). J0003 cut 5b starts in the silence before 'umangat'. Found by QC.
- 2026-12-18: Never a frozen picture while she talks: fallback is gentle slow motion; render log reports held/slowed picture; QC check 9 (frozen picture, source freezes, camera flashes). J0003 back to its unfrozen source. Asked by Kurt.
