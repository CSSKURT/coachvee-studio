# Learning design: footage first, clean tests, logged decisions (Dec 15, 2026)

Decided by Kurt on Dec 15, 2026. This is the one home for how the team learns. Every other file points here.

## The idea in one line
Every idea is born from footage we already have. Each trial reel pair tests **one** storytelling question. Every human choice is logged with a reason. That gives us evidence we can show the bosses, and later the AI can copy our pattern, but only when Kurt says so.

## 1. Footage first
- The raw library (`EDITOR | Coach Vee Content/1 RAW`) is the birthplace of almost everything: podcasts, interviews, client talks, vlogs, B-roll.
- Footage is limited, so we remix it. One video can feed many ideas, and the same moment can come back with a new angle.
- A viral hook online with no matching talk footage becomes a **filler reel**: B-roll of Coach Vee, music, and the idea as on-screen text in her own words. We copy the hook pattern, never someone else's script, and record the source link.
- Ideas with no possible footage get Status **Needs filming** and are parked. Coach Vee isn't open to AI-directed shoots yet, so this is not a focus.

## 2. The Footage Library
- **Kurt feeds footage weekly** (when Coach Vee asks), named by the READ ME FIRST rule.
- The **Studio (PC)** transcribes every new file (Whisper on the Arc GPU) during its next shift. It doesn't wait to be asked.
- **Full transcripts** go to Drive: `EDITOR | Coach Vee Content/6 TRANSCRIPTS/<file name>.txt`, one line per sentence with timestamps and speaker (Coach Vee / client / host). Client details are kept intact, because clients agree to be recorded and we disguise them in post.
- **Index** in the Pipeline Sheet, tab **Footage Library**: one row per video with the file, type, date, length, people, transcript link, a 3-line summary, its top moments with scores, which moments are already used (Job IDs), and notes.
- The Strategist reads the Library tab first (fast) and opens a transcript only when it needs exact words.
- **Privacy:** the TRANSCRIPTS folder is the most sensitive folder we have. It's shared only with Kurt, Jef and the AI accounts. Never put transcripts into the Strategist's project files. Finished reels still cut anything that identifies a client, and voices stay disguised.

## 3. Clean tests (one question per pair)
- Versions A and B of an idea differ in **one storytelling variable only**. Title, music, look, grade, punch-ins and captions are identical, and the look always follows Kurt's taste.
- The Strategist writes the question in the Pipeline row (**Test question**) and the two answers (**A is** / **B is**). Pick from the Lists tab:
  - Hook type: question vs. statement; verdict first vs. in order; client voice first vs. Coach Vee first
  - Story: chronological vs. punchline first
  - Length: short (~25 s) vs. long (~45 s)
  - On-screen hook text vs. none
  - Format: talking reel vs. filler reel (same idea)
- **Audience decides story, hooks and ideas** (trial reel results). **Kurt decides the look** (review).
- **No pattern from one win.** Trial reels are noisy. The analyst calls a pattern only after about **10 tests of the same question** pointing the same way. Before that it reports "too early" with the running tally.

## 4. Decision log (how the AI will learn our pattern)
- **Ideas: one tap per rejection.** The Strategist offers options. Jef or Kurt approve one, and for each rejected option pick a reason from the dropdown: weak hook, off-brand, privacy, repeat, too long, too sad/heavy, not our offer, other. Rows go to the **Decision Log** tab.
- **Everything else: no extra work.** The Studio logs approvals and Telegram review notes itself (Review Log). Notes about the look become house rules after Kurt confirms.
- Review after about 2 weeks: if the one-tap reasons aren't being filled in, simplify.

## 5. Results and analytics
- **Coach Vee's own reels:** Meta Business Suite (free). Kurt logs in, and the Studio reads or exports the stats into Trial Results. Supermetrics stops when its trial ends.
- **Comparing with other brands:** the Metricool free plan, tracking up to 5 competitors (e.g. Emily Lyons, Jillian Turecki).
- **Trend and viral research:** done by Claude reading public pages (method in `knowledge/niche-research.md`), with the source recorded.

## 6. Who decides (for now)
- The AI proposes. Humans decide every idea, cut and post.
- The AI starts choosing on its own **only when Kurt says so**, after it has shown it follows all his standards.

## 7. What we'll show the bosses
- Per question: tests run, wins A vs. B, the median reach and watch time of each side, and whether it's a pattern yet (10+ tests).
- Footage use: videos in the library, moments used vs. unused.
- Decision reasons: the top rejection reasons, which show what the team protects.
