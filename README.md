# Coach Vee Studio: an AI editing team that learned a human editor's style

**What this is, in one sentence:** raw footage of Coach Vee (a dating coach and matchmaker) goes in, and two finished, branded Instagram reels come out. They're edited by a team of AI agents working in **Kurt's editing style**, and Kurt reviews and approves every one.

> **The idea behind it: AI carries the load, humans carry the taste.**
> The AI does the cutting, captioning, colour, sound and checking. The human editor (Kurt) decides how it should look and feel. Every note he gives is written down, so the AI keeps getting closer to his style.

![Raw footage, the first cut, and the final after Kurt's notes](handoff/images/01-before-after.jpg)

*Above: one moment from trial run 1. Each red box is something the system changed because of one of Kurt's notes.*

---

## Contents
1. [Results so far](#1-results-so-far)
2. [How everything flows (diagram)](#2-how-everything-flows)
3. [Who does what](#3-who-does-what)
4. [What's in this repo](#4-whats-in-this-repo)
5. [Start here, by who you are](#5-start-here-by-who-you-are)
6. [How to change the style](#6-how-to-change-the-style)
7. [Trial runs](#7-trial-runs)
8. [Rules nobody breaks](#8-rules-nobody-breaks)
9. [Words you'll see](#9-words-youll-see)
10. [What isn't done yet](#10-what-isnt-done-yet)

---

## 1. Results so far

These are measured numbers, not estimates, unless marked.

| | Before (by hand / old engine) | Now |
|---|---|---|
| Podcast in → first finished Short (PC time) | about 63 min | **6.7–8.2 min** (about 8× faster) |
| Rendering one finished reel version (house look) | n/a | **about 4.5–7 min** on this PC |
| Versions per idea | 1 | **2** (A and B, to learn which storytelling works) |
| Kurt's look notes turned into permanent settings | (none) | **21 notes** in his own words, plus 8 earlier ones, all in the [style log](knowledge/style-log.md) |
| Reels Kurt has approved for posting | (none) | **2 client-talk ideas** (4 versions) |
| Podcast reel J0003 | (none) | Kurt says the look is right ("This is good"); it isn't final-approved for posting yet |

The full story of the first trial run, including the mistakes, is in **[handoff/trial-runs/01-first-real-run.md](handoff/trial-runs/01-first-real-run.md)**.

---

## 2. How everything flows

```mermaid
flowchart TD
    A["🎥 Raw footage<br/>uploaded to Google Drive<br/>(1 RAW folder)"] --> B["📚 Librarian (AI)<br/>transcribes it, lists the best moments<br/>→ Footage Library tab"]
    B --> C["🧠 Content Strategist (AI, Jef's phone)<br/>writes ideas: hook, title, caption,<br/>offer, one test question"]
    C --> D{"✅ Gate 1<br/>Jef or Kurt<br/>approves the idea"}
    D --> E["✂️ Story editor (AI)<br/>picks the lines, writes 2 versions<br/>(A and B) in a recipe file"]
    E --> F["🎨 Finisher (AI)<br/>renders in Kurt's house style:<br/>title, captions, grade, zooms, music, end card"]
    F --> G["🔍 QC checker (AI)<br/>checks every frame, the sound, captions,<br/>privacy and the end card"]
    G -->|fails| F
    G -->|passes| H["📱 Telegram 'Edit Room'<br/>Kurt and Jef watch A and B"]
    H -->|"notes ('title too small')"| I["📝 Style log<br/>note saved in Kurt's words,<br/>setting changed in ONE place"]
    I --> F
    H --> J{"✅ Gate 3<br/>Kurt only:<br/>final approval"}
    J --> K["📤 A person posts both<br/>as Instagram trial reels<br/>(Claude never posts)"]
    K --> L["📊 Results analyst (AI)<br/>pulls the numbers 2–3 days later,<br/>suggests the winner"]
    L --> C
```

**In plain words:**
1. Someone uploads raw video to Google Drive.
2. The AI plans ideas, and a human approves them.
3. The AI edits two versions of each idea.
4. The AI checks its own work.
5. Kurt reviews and gives notes, and each note becomes a permanent setting.
6. Kurt gives the final OK.
7. A human posts the reels.
8. The numbers come back and teach the planner what works.

Everything shares one to-do list: the Google Sheet **"Coach Vee Content Pipeline"**.

---

## 3. Who does what

| Who | Person or AI | Job |
|---|---|---|
| **Kurt** | Person (editor, producer) | **The director of the look.** Gives notes; only he gives the final approval. |
| **Jef** | Person (writer) | Approves ideas and first cuts; works with the Strategist. |
| **Content Strategist** | AI (Claude project on claude.ai) | Plans the days and writes the ideas into the Pipeline Sheet. |
| **Producer** | AI (Claude Code on the editing PC) | Runs the editing team, talks to Kurt, logs every change. |
| **Librarian** | AI agent | Turns raw footage into searchable transcripts and top moments. |
| **Story editor** | AI agent | Picks which lines to use and in what order; writes A and B. |
| **Finisher** | AI agent | Renders the video in the house style. |
| **QC checker** | AI agent | Checks every version before any human sees it. |
| **Results analyst** | AI agent | Reads the Instagram numbers and suggests a winner. |

Each AI agent is one plain-text file in [`.claude/agents/`](.claude/agents/). Change the file and you change that agent's job.

---

## 4. What's in this repo

```
coachvee-studio/
├── README.md               ← you are here
├── CLAUDE.md               ← the main instructions the AI reads first (rules, who's who, where things live)
├── CHANGELOG.md            ← one line for every change to the system: date, what, why, who asked
├── START HERE.md           ← Kurt's day-to-day briefing
├── SETUP GUIDE.md          ← full setup, step by step, with "it worked if…" checks
├── JEF GUIDE.md            ← one-page guide for the writer
├── PROMPTS.md              ← ready-made prompts for each job (Prompt 8 = run the Studio)
├── Start Studio.cmd        ← double-click to start the Studio each day
├── Strategist instructions (paste into project).txt  ← the Strategist's instructions
│
├── handoff/                ← ★ START HERE if you're new: the handoff package
│   ├── STYLE-GUIDE.md      ← Kurt's editing style, in editor words + exact numbers
│   ├── SETUP.md            ← how to get it running on a new PC
│   ├── FOR-AI-AGENTS.md    ← brief for another AI agent to take this over
│   ├── trial-runs/         ← one report per trial run (+ a template for the next one)
│   ├── images/             ← the screenshots in these docs
│   └── tools/              ← script that makes the screenshots
│
├── knowledge/              ← everything learned: style log, brand, QC checklist, history
│   └── style-log.md        ← ★ every note Kurt gave, in his words, and what it changed
│
├── .claude/
│   ├── agents/             ← the editing team, one file per role
│   └── skills/
│       ├── talking-reel/   ← ★ the main editor: make_reel.py + styles/house.json (Kurt's look)
│       ├── filler-reel/    ← text-hook reels (paused for now)
│       ├── title-behind-head/  ← the title-behind-her-head effect
│       └── youtube-to-shorts/  ← the original podcast-to-Shorts engine
│
├── engine-backup/          ← copies of the engine launcher, benchmark tools, custom fonts
└── style-library/          ← where reference reels and style presets go
```

**Not in this repo (on purpose):**
- Raw footage and finished videos are too big; they live in Google Drive.
- Client job folders hold private client conversations.
- Passwords and the Telegram bot token never go in the repo.

---

## 5. Start here, by who you are

| You are… | Read this | Time |
|---|---|---|
| **The boss** | Section 1 above, then [the trial run report](handoff/trial-runs/01-first-real-run.md) | 5 min |
| **A video editor** (or building your own editor) | **[handoff/STYLE-GUIDE.md](handoff/STYLE-GUIDE.md)**: every rule in editing terms, with the exact numbers | 15 min |
| **A developer** taking it further | [handoff/SETUP.md](handoff/SETUP.md), then [`make_reel.py`](.claude/skills/talking-reel/make_reel.py) and [`house.json`](.claude/skills/talking-reel/styles/house.json) | 1 hour |
| **An AI agent** taking this over | **[handoff/FOR-AI-AGENTS.md](handoff/FOR-AI-AGENTS.md)**, then [CLAUDE.md](CLAUDE.md) | n/a |
| **Running a new trial run** | [handoff/trial-runs/_TEMPLATE.md](handoff/trial-runs/_TEMPLATE.md) | n/a |

---

## 6. How to change the style

**Every setting lives in exactly one place.** To change something, change it there and nowhere else.

| To change… | Edit this one file |
|---|---|
| How every talking reel looks (fonts, colours, grade, zooms, captions, music levels, ending) | [`.claude/skills/talking-reel/styles/house.json`](.claude/skills/talking-reel/styles/house.json) |
| Which end card goes with which offer | [`.claude/skills/talking-reel/offers.json`](.claude/skills/talking-reel/offers.json) |
| One single video only | That job's `recipe.json` (on the editing PC, not in this repo) |
| What an AI team member does | `.claude/agents/<role>.md` |
| The quality checklist | [`knowledge/engine-and-qc.md`](knowledge/engine-and-qc.md) |

**You don't have to edit files yourself.** On the editing PC, tell the Producer in plain words, for example "make the vignette a bit stronger". It then:
1. Changes that one setting.
2. Writes Kurt's exact words in the [style log](knowledge/style-log.md).
3. Adds a line to [CHANGELOG.md](CHANGELOG.md).
4. Makes a git commit, so "undo that" always works.

```mermaid
flowchart LR
    N["Kurt's note<br/>'the vignette should be<br/>super subtle'"] --> S["style-log.md<br/>his exact words +<br/>what changed"]
    N --> H["house.json<br/>vignette angle 0.32"]
    H --> C["git commit<br/>(undo-able)"]
    C --> R["every future reel<br/>uses it"]
```

---

## 7. Trial runs

Each trial run gets its own report. **After every new run, add a row here and a report in `handoff/trial-runs/`** (copy the template).

| # | When | What was edited | Outcome | Report |
|---|---|---|---|---|
| 1 | Dec 13–18, 2026 | 2 client talks, 1 podcast reel, 1 filler reel (paused) | 2 client-talk ideas approved; podcast look reached Kurt's bar after 2 rounds; 21 style notes captured | [01-first-real-run.md](handoff/trial-runs/01-first-real-run.md) |
| 2 | *next* | *new footage* | | *copy `_TEMPLATE.md`* |

---

## 8. Rules nobody breaks

- **Kurt is the director.** The AI proposes; Kurt decides anything about the look or what goes public.
- **Nothing is posted by the AI.** A person posts, after Kurt's final approval.
- **Client privacy.** Client voices are always disguised. Names, workplaces and anything else that identifies a client are cut. No client details go in docs, prompts or this repo.
- **One idea = one offer.** Both versions end with that offer's end card only.
- **Clean tests.** A and B differ in one storytelling choice only (for example, the verdict first vs the story in order). Look, title and music stay the same.
- **Be truthful.** No made-up numbers, quotes or views. Guesses are labelled as guesses.
- **Approved rules stay approved.** Fix exactly what a note names, and never add new shots or effects nobody asked for. This is the hardest lesson of trial run 1.

---

## 9. Words you'll see

| Word | Means |
|---|---|
| **Reel** | A short vertical video (1080×1920) for Instagram. |
| **Trial reel** | An Instagram feature: the reel is shown to non-followers first, so A and B can be compared fairly. |
| **A / B versions** | Two edits of the same idea that differ in one storytelling choice. |
| **Recipe** (`recipe.json`) | The edit list for one idea: which seconds of the raw clip, the caption text, the title. |
| **House style** (`house.json`) | Kurt's look as numbers: fonts, colours, grade, zoom speed, music level, ending timing. |
| **End card** | The offer's closing card, with a green-screen hearts transition. |
| **Offer** | What the reel sells (Masterclass, Strategic Consultation, an e-book…). |
| **QC** | Quality check, done by an AI agent before any human sees the video. |
| **J-cut / L-cut** | The sound of the next or last shot runs under a picture change, so spoken lines are never chopped. |
| **Gate** | A human approval step: idea (Gate 1), first cut (Gate 2), final (Gate 3, Kurt only). |
| **Job ID** (J0003) | One idea's number in the Pipeline Sheet. |
| **Pulldown** | A 24 fps video saved at 30 fps repeats every 5th frame. The engine removes those repeats so motion is smooth. |

---

## 10. What isn't done yet

Honest list, as of the end of trial run 1:
- **No audience numbers yet.** Nothing from this system has been posted as a trial reel, so we don't yet know which versions win.
- **The Coach Vee "Brain"** (one central memory for all agents) is designed but on hold.
- **Filler (text-hook) reels** are paused, at Kurt's call, to focus on interview and client-talk reels.
- **Brand kit:** exact brand colour codes and a colour LUT from Kurt are still to come. The red title is matched by eye.
- **It runs on one Windows PC**, with paths like `S:\yt-shorts`. Moving it elsewhere means following [handoff/SETUP.md](handoff/SETUP.md).
