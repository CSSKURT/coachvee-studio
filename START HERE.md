# Start here: Kurt's briefing

This folder is the whole system. The new Claude seats can't see our old chat, so everything they need is written in here. **You only need to read 3 files. The rest is for the AI.**

## Read these (for people)
| File | For | When |
|---|---|---|
| **START HERE.md** (this) | Kurt | Now: what the system is and how a day works |
| **SETUP GUIDE.md** | Kurt | Setup day: both seats, step by step, with "it worked if..." checks |
| **JEF GUIDE.md** | Jef | Give it to him; it's one page, made for his phone |

Plus one double-click file: **Start Studio.cmd** starts the PC's Claude each morning (or after a restart).

## The system in one minute

```
Raw clips ──► Drive "Coach Vee Content"            (anyone uploads, named TYPE_date_topic)
Jef plans (Claude app) ──► Pipeline Sheet ──► Studio editing team (the PC) ──► Telegram: A + B
                                ▲                                                  │
                                └──── replies: "A: smaller title" ◄────────────────┘
                                      Kurt: "approved" ──► both posted as trial reels
                                      Studio pulls the numbers ──► a person picks the winner
```

- **Two Claude seats.** The **Studio** (Seat 1, the PC) edits everything. The **Strategist** (Seat 2, Jef's phone) plans and writes. They don't chat with each other; they share the **Pipeline Sheet** and the **Telegram group**.
- **Every day: 3 ideas × 2 versions = 6 trial reels.** 1 podcast reel, 1 filler reel, 1 client talk. Version A is your house style, version B a clearly different look, with a different hook and length too.
- **The Studio is an editing team on Claude Code:** a Producer with four subagents: Story editor, Finisher (runs once for A, once for B), QC checker, Results analyst. Each one is a file in `.claude/agents/`, so you can change one role without touching the others.
- **Studio hours: 1 PM to 12 AM**, while the window on the PC is open. Jef's planning (claude.ai on his phone) works any time.
- **Hard rules:** one idea = one offer, and both versions end with that offer's card only. Client voices are always disguised, and anything that identifies a client is cut.
- **Three human gates:** the idea (Jef or you), the first cut (Jef or you), the final (**you only**: quality control).
- **You talk to it in plain words.** No forms to fill: the AI keeps the Sheet up to date.

## A normal day
1. **1 PM:** double-click `Start Studio.cmd`. The Studio catches up by itself (replies, open revisions, approved ideas, due results) and says what it's doing in the group. Open the **Today** tab in the Sheet to see what's waiting for you.
2. **Footage:** whoever films uploads raw clips to Drive **Coach Vee Content → 1 RAW**, in the right folder, named like `CLIENT_2026-12-13_client-talk_01.mov` (the READ ME FIRST in that folder explains it).
3. **During the day:** A and B versions arrive in the **Coach Vee Edit Room**. Reply to them. Approve the finals.
4. **Posting (a person, never Claude):** post both versions as **trial reels**. Set the row to "Trial posted".
5. **2–3 days later:** the Studio fills the **Trial Results** tab and suggests a winner. A person confirms it and shares the winner to followers.
6. **9 PM:** the Studio posts a one-line summary: made, approved, trials posted, winners, waiting, tomorrow's focus. Revisions keep going until 12 AM.
7. **Closing:** say "closing up" in the group (or it stops at 12 AM). Open revisions are done first at 1 PM the next day.
8. **Sunday:** Jef's Strategist plans next week's day themes. You both adjust.

## How to change anything
**Just tell the Studio in plain words.** For example: "From now on, bold-center should be less dark" or "Add 'Valentine's' as an offer focus". It changes the one place that setting lives, writes a line in `CHANGELOG.md`, and makes a save point, so you can always say **"undo that"**.

Where things live, so you know it's not magic:
| Change | Lives in |
|---|---|
| How a reel looks | A style file (one per look). Your house look = `talking-reel/styles/house.json` |
| Which end card each offer gets | `talking-reel/offers.json` + the card files in Drive `4 BRAND KIT/End cards` |
| One single video | That job's recipe file |
| Statuses, offers, people, videos per day | The Sheet's **Lists** tab (you can edit it directly too) |
| What each AI does | `PROMPTS.md` and `CLAUDE.md`; each editing-team role in `.claude/agents/` |
| The quality checklist | `knowledge/engine-and-qc.md` |

The Studio is told not to overbuild: it must ask you before adding any new tool, tab or step for people to learn.

## What works today and what doesn't yet
| | Status |
|---|---|
| Client talks / Coach Vee solo | **Works** (new, Dec 13): story cut + your house finish (title, red key-word captions, fresh grade, under-eye retouch, punch-ins, client voice disguise, offer end card). About 3 min per version. |
| Podcast reels | **Works** (8× faster than before, Dec 11). Version A can now get your house finish too. |
| Filler / text-hook reels | **Works**: 3 starter looks. A house look like your OUTPUT425 is still to build. |
| Drive repository + naming | **Ready**: "Coach Vee Content" with all folders and the naming guide. Share it with Jef and Coach Vee. |
| Sheet: virality scores, Trial Results | **Ready** (new columns X–AB, new tab) |
| End cards | Strategic Consultation and Baby Girl are ready (cut from your finals). FFA, ABC, Matchmaking Consultation and Masterclass are **missing**: export them into Drive `4 BRAND KIT/End cards`. |
| Review loop in Telegram | **Designed, not yet tested.** It gets tested in Setup Part B. |
| Carousels / statics, trend reels | Not built yet |
| Coach Vee Brain, analytics learning, trend scans, style library | Planned: one per week after setup (Setup Part E) |

**Watch the test first:** `S:\yt-shorts\review\TEST-clienttalk\`
- `TEST-clienttalk v1A.mp4` is your house style.
- `v1B.mp4` is the second look.
- `compare_with_OUTPUT433.jpg` puts it next to your own edit of the same raw clip.

Tell the Studio what to change, and it updates the style file. The old filler tests are in `S:\yt-shorts\review\TEST-filler\`.

## The vision, in case you need to say it out loud
**AI carries the load, humans carry the taste.** One smooth pipeline (Think → Make → Plan), built one subsystem at a time, always in Coach Vee's own voice. The full pillars are in `knowledge/vision-pillars.md`.

---

### For the AI (you don't need to read these)
| File or folder | What it holds |
|---|---|
| `CLAUDE.md` | Standing instructions, loaded automatically |
| `PROMPTS.md` | Prompts 0–9, the Strategist instructions, Jef's examples |
| `CHANGELOG.md` | Every change to how the system works |
| `knowledge/` | History, vision, brand facts, Brain design, trend tools, engine and QC, two-seat design, Windows setup notes |
| `style-library/` | Your reference videos and the styles learned from them |
| `.claude/skills/` | The tools: talking-reel, filler-reel, youtube-to-shorts, mm-cta-stories (+ setup), mm-title-behind-head |
| `knowledge/editing-team-plan.md` | Your Dec 13 decisions, your house style, the offer map, the Drive naming |
| `brain-cache/`, `reports/` | Filled in by the AI later |

Engine: `S:\yt-shorts` (with `brand-kit\endcards` and the fonts and face models in `cache`). Word timings: `D:\whisper`. Moving to another PC: copy this folder, `S:\yt-shorts` (about 750 MB without its 8.4 GB `projects` folder) and `D:\whisper`, then follow "Setting up on another PC" in `knowledge/engine-and-qc.md`.
