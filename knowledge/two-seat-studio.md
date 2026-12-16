# Two Claude seats: the Studio and the Strategist

How two Claude seats on one Team plan work together to put out **3 ideas a day × 2 versions = 6 Instagram trial reels**, while people keep control of quality. The decisions behind this (Dec 13) and Kurt's house style are in `editing-team-plan.md`.

## The idea in one picture

```
 JEF (phone)                         KURT (phone or PC)
 Content strategist                  Quality control, final say
      │                                    │
      ▼                                    │
 SEAT 2: STRATEGIST                        │
 Claude mobile app, Team project           │
 "Coach Vee Strategist"                    │
 - plans the days (Day Plan tab)           │
 - finds trends, writes hooks/scripts      │
 - adds rows to the Pipeline Sheet         │
      │                                    │
      ▼                                    │
 ┌──────────────────────────────┐          │
 │ Coach Vee Content Pipeline    │◄─────────┤  both people can also edit
 │ (Google Sheet: the to-do list)│          │  the Sheet directly
 └──────────────────────────────┘          │
      │  rows marked "Idea approved"        │
      ▼                                    │
 SEAT 1: STUDIO (the editing team)         │
 Claude Code on the always-on PC           │
 Producer + subagents: Story editor,       │
 Finisher A (house), Finisher B, QC        │
 - raw footage from Drive "Coach Vee       │
   Content/1 RAW", 2 versions per idea     │
 - sends videos to the review chat  ──────►│  Telegram group "Coach Vee Edit Room"
 - reads replies, revises, resends  ◄──────┤  (Kurt, Jef and the Studio bot)
 - logs every version                      │
```

**The seats don't talk to each other directly.** They share two things: the **Pipeline Sheet** (what to make) and the **Telegram review chat** (what was made and what to change). That's sturdier than two AIs messaging each other: every handoff is written down where a person can see and fix it.

## Who does what

| | Seat 1: Studio | Seat 2: Strategist |
|---|---|---|
| Runs on | The PC (always on, `S:\yt-shorts` engine) | Jef's phone (Claude mobile app) |
| Claude product | Claude Code, in this project folder, started with the Telegram channel | Claude chat, inside a Team project "Coach Vee Strategist" |
| Directed by | Kurt (from the PC, or from his phone with Remote Control) | Jef |
| Vision role | **Make**: the Graphics Specialist | **Think**: the Content Operator |
| Reads | Pipeline, Day Plan, Brain, style presets | Brain, Day Plan, Trends, past performance |
| Writes | Pipeline status and versions, Review Log, QC Log, Trial Results numbers | Day Plan, Trends, new Pipeline rows (status Idea) with virality scores |
| Never does | Publish anything; change an approved idea without asking | Edit video; mark anything Approved |

### Why two seats are worth it
- **Each seat has its own usage limit.** Editing, checking frames and revising use the most. With research and writing on a separate seat, the Studio's budget goes on making videos, so it doesn't run dry halfway through a 5-a-day schedule. (This is the reasoning; measure it in the first two weeks: log how often either seat hits its limit.)
- **Jef can direct fully from a phone**, with an AI partner for research and writing, without needing the PC.
- **Work happens in parallel:** tomorrow's ideas and scripts get written while today's videos render.
- **It matches the vision deck:** Think and Make as separate subsystems, people at every gate.

### Can one PC handle 6 trial reels a day? Yes
Measured Dec 13 on the IMG_9255 test: word timings for a 2:42 clip take about 45 s (Arc GPU), and a 49 s house-style version takes about 3 min with the under-eye retouch (about 45 s without). Dec 11: a podcast Short with effects renders in 30–55 s. Six versions plus revisions is roughly 30–60 minutes of PC time. **The limits are human review time and Claude usage, not the PC.** Let subagents plan and write recipes in parallel, but keep the heavy renders one or two at a time.

## The three approval gates (people only)

| Gate | Who | Where | What they decide |
|---|---|---|---|
| 1. Idea | Jef or Kurt | Pipeline Sheet (Gate 1 column) or by replying in the chat | The claim, hook and angle are right for the day's focus |
| 2. First cut | Jef or Kurt | Telegram reply | OK both versions, or what to change in each (both go out as trials) |
| 3. Final | **Kurt** (quality control) | Telegram reply "approved" | Both versions pass the QC checklist and are ready to post as trial reels |

The Studio moves a row forward only after the gate's answer. It never posts.

**After posting (people):** both versions go up as Instagram trial reels (shown to non-followers first). The Studio pulls the numbers 48–72 h later into the **Trial Results** tab, suggests a winner, and a person confirms it and shares the winner to followers. The lesson goes to the Brain, and the Strategist uses it to score the next ideas. Check Coach Vee's daily trial cap in the app before day 1 (no official number; one guide says about 5). If it's 5, post 5 trials and 1 normal reel.

## The review loop (what it feels like)

1. **Studio → chat:** "🎬 J0007 (client talk, offer: Strategic Consultation). A: house style, opens on 'it's not fair…', 49 s. B: bold-modern, opens on the 'he doesn't love me' quote, 30 s. Reply to this message with changes, or OK." Both videos are attached.
2. **Jef replies:** "A: title smaller. B: OK."
3. **Studio:** "On it: J0007 v2A = smaller title; B unchanged." It logs the feedback word for word in the Review Log and sets the status to Revising.
4. **Studio → chat:** "✅ J0007 v2A (round 2). Changed: title 15% smaller." Video attached.
5. **Kurt replies:** "approved", or more changes. After 3 rounds (Lists tab setting) the Studio asks Kurt to step in instead of looping.
6. **On approval:** the Studio runs QC again, copies both versions to Drive `Coach Vee Content/3 READY TO POST`, and sets Gate 3 and the status to Approved. The row then holds the version count, the review folder and who approved it.

**Version names:** `J0007 v1A.mp4`, `J0007 v1B.mp4`, `J0007 v2A.mp4`, … kept in `S:\yt-shorts\review\J0007\` (with `recipe.json`, the one file that controls that job) and copied to Drive `Coach Vee Content/2 REVIEW/J0007` for the Review folder link.

**Reference videos:** send a reel link into the chat with "ref:" and what you like about it, or drop the video in Drive `Coach Vee Content/5 INSPO REELS/<style name>/` (inbound video isn't documented for the Telegram plugin). The Studio analyses it as in `style-library/README.md`, builds a new style file for the talking-reel or filler-reel skill, and offers it as version B. Kurt approves before it becomes a standing style.

## Planning by day, not by video

The **Day Plan** tab holds one row per day: the focus (for example Monday = Baby Girl book), the trend to join, and how many of each type to make. Planned, In pipeline and Posted count themselves, and a day planned below the minimum (3 ideas, in Lists) turns red. Normal day: 1 podcast reel, 1 filler reel, 1 client talk. The Strategist fills the week each Sunday; Jef adjusts it, and trends that pop up mid-week replace a slot.

Tools that help, all optional:
- **Meta Business Suite Planner** (free): schedule the approved posts to Instagram and Facebook. This is the start of the third subsystem, the Social Media Handler.
- **Google Calendar**: an all-day event per day's focus, if the team wants it on their phone calendars. The Strategist can create these.
- **Metricool** (paid, has a free tier): a scheduler with analytics, if Meta Business Suite gets limiting.

## What's automated today and what needs building

| Content type | Today | To build |
|---|---|---|
| Client talks / Coach Vee solo | **Works** (Dec 13: `.claude/skills/talking-reel`, A = house style, B = bold-modern; tested on IMG_9255 vs OUTPUT433) | Kurt's notes on the test; more B styles from inspo reels |
| Podcast reels | **Works**: the engine finds and cuts the moment (Dec 11); version A in house style via talking-reel; version B = the engine's own style with effects | Test the house finish on a 2-camera podcast |
| Filler / text-hook reels | **Works** (template v1: `.claude/skills/filler-reel`, 3 starter styles) | A house filler style like OUTPUT425 (editorial photos, thin serif words) |
| Carousels / statics | Not yet | HTML slide templates rendered to PNG, in her brand fonts and colours |
| Trend reels | Not yet | One template per approved trend format |
| End cards | strategic-consultation and baby-girl (cut from Kurt's OUTPUT433 and OUTPUT425) | FFA, ABC, Matchmaking Consultation, Masterclass: Kurt exports them into Drive `4 BRAND KIT/End cards` |

Build them one at a time, as the vision says.

## Setting it up

### Seat 1: Studio (on the PC, Kurt's seat)
1. **Team Owner:** in claude.ai, Organization settings → Claude Code → Channels, turn **Channels** on. Team plans block them until an Owner does.
2. Install the Claude Code command-line tool (if `claude --version` doesn't work in a terminal) and **Bun**, which the Telegram plugin needs. On Windows: `powershell -c "irm bun.sh/install.ps1 | iex"`.
3. **Create the bot:** in Telegram, message @BotFather, send `/newbot`, and keep the token private. Kurt does this himself.
4. In a terminal in the project folder, start Claude Code and run `/plugin install telegram@claude-plugins-official`, then `/telegram:configure` (paste the token).
5. Restart with the channel on: `claude --channels plugin:telegram@claude-plugins-official`. DM the bot; it replies with a code; enter `/telegram:access pair <code>`. Do the same for Jef.
6. Make the group "Coach Vee Edit Room" with Kurt, Jef and the bot, then add the group with `/telegram:access group add <group id>`, allowing only Kurt's and Jef's IDs (`--allow`). By default the bot answers only when it's @mentioned or replied to, which suits the review loop.
7. Type `/remote-control` in that session so Kurt can also steer it from the Claude app on his phone.
8. **Drive on the PC:** in Google Drive for desktop, sign in with Kurt's personal account (streaming location: folder `S:\GDrive_Cache2027`) and make "Coach Vee Content" available offline. Path: `S:\GDrive_Cache2027\My Drive\EDITOR   Coach Vee Content`.
9. Close the window and double-click **`Start Studio.cmd`**. It starts the shift by itself (Prompt 8): catch-up, a check every 15 minutes until 12 AM, the 9 PM summary. The very first time, type: "Do the first-time test too."

**Shift hours:** 1 PM to 12 AM, Manila time. Outside those hours nothing is lost: Jef's ideas and approvals wait in the Sheet, and Telegram holds messages (we still need to confirm the plugin picks up messages sent while the window was closed). Optional: put a shortcut to `Start Studio.cmd` in the Windows Startup folder (Win+R, `shell:startup`) so it opens when Kurt logs in.

**Things to know:**
- The Telegram channel is a **research preview**, and on Windows it's **untested by us**. Run a small test first (Prompt 8 starts with one).
- **Security:** anything an allowed person types in the chat goes straight to the Studio. Only Kurt's and Jef's Telegram IDs are allowed; messages from anyone else are dropped. Never add the bot to a public group.
- **Unattended running:** if Claude hits a permission prompt while nobody is at the PC, the session pauses. Approve the Studio's routine commands once (the engine via `yts.sh`, `benchdb.py`, the Google Sheets tools, the Telegram reply tool) with "Yes, and don't ask again", so only unusual actions stop and wait. Don't turn permissions off wholesale.
- The session must stay running, and the PC awake, with Windows sleep off during the shift (1 PM–12 AM).
- The editing team are Claude Code subagents (`.claude/agents/`). They use Seat 1's usage, so a heavy revision day can hit its limit; the Strategist runs on Seat 2's usage.

### Seat 2: Strategist (Jef's phone)
1. In claude.ai (Team), create a project **"Coach Vee Strategist"** and share it with Jef (and Kurt).
2. Paste the **Strategist project instructions** from `PROMPTS.md` into the project's instructions.
3. Add to the project's knowledge: `knowledge/vision-pillars.md`, `knowledge/coach-vee-brand.md`, `knowledge/trend-tools.md`, `knowledge/editing-team-plan.md`, and the Brain Pack once it exists.
4. Share the Drive folder "Coach Vee Content" and the Pipeline Sheet with Jef (Editor), so he can upload raw clips from his phone and the Strategist can see file names.
5. Turn on the **Google Drive** and **Google Sheets** connectors for Jef's account, so the Strategist can read and write the Pipeline Sheet. If Sheets isn't available on his seat, Jef can send ideas in the Telegram group as "idea: …" and the Studio adds the rows.
6. Jef opens the project in the Claude app on his phone. Every chat in it already knows the plan.

## Links
- Pipeline Sheet: "Coach Vee Content Pipeline", id `<PIPELINE_SHEET_ID: see CLAUDE.local.md>` (https://docs.google.com/spreadsheets/d/<PIPELINE_SHEET_ID: see CLAUDE.local.md>/edit)
- Drive repository: "Coach Vee Content" in **Kurt's personal Google Drive** (5 TB). On the PC: `S:\GDrive_Cache2027\My Drive\EDITOR   Coach Vee Content` (Google Drive for desktop streams it there), with READ ME FIRST inside. (The Dec 13 copy, id 16o66uL_h9HF6pDkrPKDq31rTAAPtI-9j, is retired.)
- The old sheet it replaces (keep it for history): "Content Pipeline Sheet", id `1OH4CRe0Rjoitk77eQwdSrmE6b-iH-O8GVcPceMq_-4o`
- Claude Code channels: https://code.claude.com/docs/en/channels
- Remote Control: https://code.claude.com/docs/en/remote-control

## Telegram: live setup (Dec 15, 2026)
- Bot: @coachvee_studio_bot. Its token lives only in `~/.claude/channels/telegram/.env` on the PC (never in chat, docs or screenshots; if it leaks, /revoke in @BotFather).
- Plugin installed at local scope (this folder only). Needs Bun (`C:\Users\User\.bun\bin`).
- Kurt is paired; DMs are allowlist-only. The group "Coach Vee Edit Room" is added, and the bot answers there only when @mentioned.
- To add Jef: `/telegram:access policy pairing`, Jef DMs the bot "hi", `/telegram:access pair <code>`, then `/telegram:access policy allowlist`.
- **Group privacy is OFF** in @BotFather (/setprivacy → Disable), or the bot never sees group messages. After changing it, remove and re-add the bot to the group. The Studio still only acts on @mentions/replies, and only from people in the group's allowFrom (Kurt now; add Jef's ID).
- Quirk: on first start the plugin may show ✗ in `/mcp`. Choose Reconnect. Changes made with `/telegram:access` need a restart of the Studio to take effect in the group.

## Which window is the Studio (Dec 16, 2026)
Kurt chose the **Terminal Studio**: `Start Studio.cmd` (Claude Code CLI with `--channels plugin:telegram@...`). It is the only window that receives Telegram replies, so it runs the Pipeline. Desktop-app sessions in this folder are for system work and never start Pipeline jobs by themselves. The launcher needs the opening instruction before `--channels` (fixed Dec 16).
**Only one bot at a time (Dec 16):** the Telegram plugin starts a bot in *every* Claude window opened in this folder, including desktop-app sessions. Telegram gives each message to only one of them, so a desktop session can silently swallow replies meant for the Terminal Studio (happened Dec 16, 10:06). **Fixed later on Dec 16** (next line), so other windows can stay open. Check: `bot.pid` in ~/.claude/channels/telegram should match the Terminal Studio's bot.
**How the bot is switched on (Dec 16, fixed and tested):** the Telegram plugin is off for this folder (`.claude/settings.local.json`) and only `Start Studio.cmd` turns it on (`--settings .claude/studio-settings.json`). On a new PC, or after running `/plugin install` again, set it back to `false` in `settings.local.json`, or every window starts a bot again. If replies go missing, count the `bun server.ts` processes: there should be one, and only while the Studio runs.
