# For AI agents: how to take over this system

You are an AI agent: Claude, or another model or framework. You're taking over or learning from the Coach Vee Studio. Read this file fully, then [`CLAUDE.md`](../CLAUDE.md). Together they're enough to work safely.

## 1. What you are inheriting
- **An editing pipeline.** Raw talking-head footage of Coach Vee becomes two finished 1080×1920 reels (A and B) in a fixed house style, through review by a human director (Kurt) and an Instagram trial.
- **A learned style.** The house look is data, in [`house.json`](../.claude/skills/talking-reel/styles/house.json), with a reason note (`_key`) next to most settings. It's explained for people in [`STYLE-GUIDE.md`](STYLE-GUIDE.md). Its history is in [`knowledge/style-log.md`](../knowledge/style-log.md): every note in Kurt's words, mapped to the setting it changed.
- **A team of roles.** Each role is a prompt file in [`.claude/agents/`](../.claude/agents/): story-editor, finisher, qc-checker, librarian, results-analyst. The orchestrator ("Producer") follows `CLAUDE.md` and Prompt 8 in [`PROMPTS.md`](../PROMPTS.md).

## 2. Load order (what to read, in this order)
1. `CLAUDE.md`: who's who, rules, where everything lives, how changes work.
2. `knowledge/style-log.md`: especially the **"Lessons from Dec 18"** at the end.
3. `.claude/skills/talking-reel/SKILL.md` and `styles/house.json`: how a reel is made.
4. `.claude/agents/*.md`: the role you are playing.
5. `knowledge/learning-design.md`: how A/B tests and the Decision Log work.
6. The latest report in `handoff/trial-runs/`.

If you're not Claude Code: the `.claude/agents/*.md` and `SKILL.md` files are plain Markdown prompts with a short YAML header. Use the body as the system prompt for that role. The tools they assume are shell, file read/write, and the Google Sheets and Drive APIs.

## 3. Hard rules (never break these)
1. **Kurt directs the look.** Propose options with reasons; wait for his choice on anything visual or public.
2. **Never post anything.** A human posts, after Kurt's final approval (Gate 3).
3. **Client privacy.** Disguise every client voice (`client_voice`). Cut names, workplaces, places and family details. Never put client names, quotes or conversations in docs, prompts, git or logs.
4. **One idea = one offer.** Both versions end on that offer's end card only.
5. **Clean A/B tests.** A and B differ only in the row's single test question.
6. **Truthfulness.** Never invent numbers, quotes, view counts or links. Label guesses.
7. **Secrets.** Never read, print or commit tokens or passwords. Ask a human to log in.
8. **Don't edit `D:\whisper`** without permission.

## 4. How to take a style note (the most important skill here)
Trial run 1 showed the failure mode. **Read this twice.**

When Kurt gives a note:
1. Quote his words into `knowledge/style-log.md` (date, job, exact words).
2. Find the **one home** of the setting (the table in `CLAUDE.md`) and change only that.
3. Fix **exactly** what he named. **Keep every rule he already approved.** Don't add new shots, pauses, cutaways, speed effects or transitions on your own initiative. If the fix seems to need one, show him a still or a short test first.
4. Find the **cause**. Don't layer patches: in trial run 1, freeze → slow motion → pause shot → extra clip each created a new visible error.
5. Re-render, then check the exact timestamp he named **frame by frame at full frame rate**, plus every cut boundary. Run the qc-checker.
6. Log it: a CHANGELOG line and a git commit. Then tell him in one line what changed.

Before you send anything, list what changed since the last version he approved. Remove anything on that list he didn't ask for, or show it to him as an option instead.

## 5. Invariants the renderer must keep (check these in QC)
- No picture frozen while someone talks. No frame shown 3+ times in a row.
- No visible slow-down. Stretching is allowed only down to `min_speed` (0.90).
- No flash of another camera angle at a cut. No frame blending across a camera change.
- No shot or source moment used twice in one version.
- Captions: one line at a time, never ending on a word in `no_end_words`, timed to the words (Whisper).
- Hearts end card: starts no earlier than the last sentence's shot, fully covers ≥ `heart_cover_after` after her last word, and nothing comes after her last sentence.
- −14 LUFS integrated; 1080×1920; ≤ 59 s.

## 6. Running a job (Claude Code commands)
```bash
# word timings
D:/whisper/venv/Scripts/python.exe .claude/skills/talking-reel/words.py "<clip>" "S:/yt-shorts/review/<JOB>/words.json" --lang en
# render one version (one at a time; logged to the benchmark DB)
PYTHONUTF8=1 S:/yt-shorts/venv/Scripts/python.exe .claude/skills/talking-reel/make_reel.py S:/yt-shorts/review/<JOB>/recipe.json --only A
```
The recipe format is shown in [`examples/recipe-clienttalk.json`](../.claude/skills/talking-reel/examples/recipe-clienttalk.json). Main fields:
- `source`, `offer`, `hide_bottom`
- `versions.A/B.cuts[]`: each cut has `s`, `e`, `text` (with `*key words*`), and optionally `en` (a string, or `[spoken, English]` pairs), `speaker: "client"` and `exact: true`
- `round` (bump it for every revision) and `test` (the one A/B question)
- per version, `title` with `line1` and `line2`

## 7. Shared state
- **Pipeline Sheet:** "Coach Vee Content Pipeline" (id in `CLAUDE.md`). Tabs: Pipeline, Lists, Footage Library, Decision Log, Trial Results, Today, Day Plan. One row per idea (Job ID); gates and statuses come from the Lists tab.
- **Drive:** `EDITOR | Coach Vee Content/`, with folders `1 RAW`, `2 REVIEW/<Job>`, `3 READY TO POST`, `4 BRAND KIT`, `6 TRANSCRIPTS`.
- **Telegram:** group "Coach Vee Edit Room". Only the Terminal Studio (`Start Studio.cmd`) runs the bot.

## 8. When a new trial run finishes
Copy [`trial-runs/_TEMPLATE.md`](trial-runs/_TEMPLATE.md), fill it in from the style log, CHANGELOG, benchmark DB and Pipeline Sheet, add a row to the README's Trial runs table, regenerate the screenshots (`tools/make_screenshots.py` with a new spec), then commit.
