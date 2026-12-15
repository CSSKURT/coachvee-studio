# Setup guide: both seats, step by step

Do this once. Each part ends with **"It worked if..."** so you know before you move on.
Never more than one part in a sitting. If anything goes wrong, stop and ask the Claude on Seat 1: "I'm on Part X step Y of SETUP GUIDE.md and this happened: ...".

| Part | What | Who | Time |
|---|---|---|---|
| A | Seat 1 (the PC) gets its brain and its footage | Kurt | 30 min |
| B | Seat 1 gets the Telegram review chat | Kurt (plus the Team Owner, for one switch) | 30–45 min |
| C | Seat 2 (Jef's phone) | Kurt, then Jef | 20 min |
| D | One practice run together | Kurt + Jef | 30 min |
| E | The bigger projects, one a week | Kurt | later |

What you need before starting: the PC on, both seat logins, Telegram on both phones, Kurt's personal Google account (it holds "Coach Vee Content"), the account that owns the Pipeline Sheet, and Coach Vee's phone (to check her trial reel limit).

---

## Trial first: both seats on ONE account (Kurt alone)

Before setting up two accounts, run the whole flow on the account you already have. You play both people: Jef (Strategist) and Kurt (reviewer). Nothing in the files changes when you later move to two accounts; only the logins, sharing and Telegram pairing do.

### What to create on this one account

You need **1 claude.ai Project** and **2 Code sessions**. Nothing else.

| # | Where | Create | Name it | Plays the part of |
|---|---|---|---|---|
| 1 | claude.ai (web or the phone app) → Projects → New project | A **Project** | **Coach Vee Strategist (trial)** | Seat 2, Jef's phone |
| 2 | Claude desktop app → **Code** tab → New session → choose the folder `A-Tier Content Team` | A **Code session** | **Studio** | Seat 1, the PC |
| 3 | The Code session you already use for building (the one that made this kit) | Nothing new | **Builder** (keep it) | Not part of the flow: this is where you ask for fixes to the system itself |

**1. The Strategist project (about 10 min)**
- **Project instructions:** paste the whole block under "Strategist project instructions" in `PROMPTS.md`.
- **Project knowledge** (upload these 6 files): `knowledge/vision-pillars.md`, `knowledge/coach-vee-brand.md`, `knowledge/trend-tools.md`, `knowledge/editing-team-plan.md`, `knowledge/learning-design.md`, `JEF GUIDE.md`. Never upload transcripts here.
- **Connectors:** in a chat inside the project, open the tools menu and turn on **Google Drive** and **Google Sheets** (they're already connected to this account).
- **Chats inside the project** (start a new chat for each, so each stays short):
  - **"Plan: <date>"**, one per day: the 3 ideas, approvals, hook changes. This is the chat Jef would use every day.
  - **"Week plan"**, on Sundays: day themes and offers for the week.
  - Optional **"Results review"**: "What won in the trials this week, and why?"

**2. The Studio session (about 20 min, mostly the speed test)**
- Start it on the **`A-Tier Content Team` folder**, not the parent folder. That's what loads the 4 editing agents and CLAUDE.md.
- **First message:** paste **Prompt 0** from `PROMPTS.md`. It checks what it can reach, makes the save points and runs the speed test.
- **Second message (trial mode):** *"Trial mode: no Telegram yet. Follow Prompt 8, but post every group message here in this chat instead of Telegram, and skip the 15-minute timer: I'll say 'check the Pipeline' when there's work."*
- Rename the session **Studio** (right-click it in the sidebar) so you don't mix it up with the Builder.
- From then on, you reply in this chat as if it were the Telegram group.

**3. The Builder session:** keep using this one to change the system ("make the QC stricter", "add a column"). Don't use the Studio for that, and don't use the Builder for editing jobs, so you can see the real flow.

### The trial, step by step

| Step | You do (and in which chat) | What to watch |
|---|---|---|
| T1. Drive on the PC | Open **Google Drive for desktop** (installed, not running), sign in with **Kurt's personal account** (the 5 TB one; the folder streams to `S:\GDrive_Cache2027\My Drive\EDITOR   Coach Vee Content`), make that folder **Available offline**. Put one real clip in `1 RAW/Client Talks`, named by the READ ME FIRST rule (IMG_9255 works: `CLIENT_2026-12-13_client-talk_01.mov`). | The clip shows up in `S:\GDrive_Cache2027\My Drive\EDITOR   Coach Vee Content\1 RAW\Client Talks` |
| T2. Plan | **Strategist → "Plan: <date>" chat:** *"Add a client-talk idea for tomorrow from CLIENT_2026-12-13_client-talk_01, offer Strategic Consultation."* | A new **Pipeline** row: Status Idea, one offer, funnel stage, virality score with reasons |
| T3. Approve | **Same Strategist chat:** *"Approve it."* (or set Gate 1 to Approved in the Sheet) | Status = **Idea approved** |
| T4. Edit | **Studio chat:** *"Check the Pipeline."* | Job folder `S:\yt-shorts\review\<Job ID>\` fills in; Status In edit → First cut sent; Review Log rows; files in Drive `2 REVIEW/<Job ID>` |
| T5. Review | **Studio chat**, as Jef: *"A: title smaller. B: OK."* Then as Kurt: *"approved"* | "On it…", round 2, Status Revising → Approved, files in `3 READY TO POST`, every round in the Review Log |
| T6. Results (pretend) | **Sheet:** set the row to **Trial posted**. **Studio chat:** *"Pretend 48 hours passed: run the results analyst."* | Trial Results rows appear (numbers empty, since nothing was really posted) |
| T7. Feedback to planning | **Strategist → "Results review" chat:** *"What's in Trial Results, and what should tomorrow's ideas learn from it?"* | It reads the tab you just saw filled |

**It worked if** you can follow one idea from the Strategist's row to READY TO POST by looking only at the Sheet and the Drive folders. Then add Telegram (Part B) on this account, and later repeat Parts A–D on the two real seats.

**Status on the trial account (Dec 15, 2026):** T1–T6 done (J0002 approved after 3 rounds), Telegram live (Part B done on this account: bot @coachvee_studio_bot, Kurt paired, group working). Left: Jef pairs, Prompt 9, a few real days.

### Moving to the two new accounts: checklist (updated Dec 15)

Same PC, same Windows user, so **almost everything carries over by itself**. What stays vs. what you redo:

**Stays (nothing to do)**
- This kit folder with every change (git save points, CHANGELOG): house style, talking-reel skill, title behind head, English captions, music, hearts outro, Kurt's quality bar (`knowledge/editing-team-plan.md`), agents.
- On `S:`: the engine, fonts (`S:\yt-shorts\cache\fonts`: Bodoni Moda Black Display, Playfair Key Italic, Montserrat, Pinyon Script), the MediaPipe model (`S:\yt-shorts\cache\mediapipe`), end cards incl. the green-screen ones (`*-gs.mp4`), job folders.
- Drive "EDITOR | Coach Vee Content" (Music, End cards, INSPO REELS), the Pipeline Sheet (with the 2 TEST rows in Trial Results; delete before real results).
- Node 26, Bun, the Claude Code command-line tool, the Telegram plugin (installed for this folder), the bot token and access list (in `C:\Users\User\.claude\channels\telegram`), the bot's group-privacy setting.

**Redo on Seat 1 (the PC, ~20 min)**
1. Desktop app: sign out, sign in with Seat 1. Connect Google Drive, Sheets, Docs (and Supermetrics if paid) under Settings → Connectors.
2. Share with Seat 1's Google/Claude identity if it differs: the Pipeline Sheet and the Drive folder (Editor).
3. Terminal: in a **Command Prompt**, `cd /d "<this folder>"`, then `claude`, then `/logout` and `/login` with Seat 1.
4. **Team Owner switch:** claude.ai → Organization settings → Claude Code → **Channels: on** (Team plans need this; the Pro trial account did not).
5. Start with `Start Studio.cmd`. Type `/mcp`: if telegram shows ✗, select it → Reconnect. Send the bot "hi" in a DM and "@coachvee_studio_bot hi" in the group; both should answer.
6. New Code session on this folder named **Studio**, paste **Prompt 0** (it re-reads everything and runs the speed test).

**Redo on Seat 2 (Jef's phone, ~15 min)**: recreate the Strategist project (instructions + 6 knowledge files, see above), turn on Drive and Sheets.

**Jef in Telegram (5 min)**: `/telegram:access policy pairing` → Jef DMs the bot → `/telegram:access pair <code>` → `/telegram:access policy allowlist`. Then add his ID to the group: `/telegram:access group add -5491091207 --allow 6208549902,<Jef's ID>`.

**Lessons from tonight (so they don't repeat)**
- Never screenshot or paste the bot token. If it leaks, `/revoke` in @BotFather.
- Bot usernames are global: pick a specific one.
- Command Prompt doesn't accept `;` between commands: one per line, and `cd /d`.
- Install the plugin at **local scope** (this folder only).
- The bot only sees group messages with **group privacy off** (@BotFather → /setprivacy → Disable, then remove and re-add the bot).
- Keep browser tools off in the Studio terminal ("No, keep browser tools off").
- An open menu (`/mcp`) in the terminal holds incoming messages: press Esc.

**What changes when you move to two accounts (summary):**
- Seat 1 signs in to the desktop app and connects its connectors; the **Studio** session is started again there with Prompt 0.
- The **Strategist** project is recreated in Seat 2 (or shared with it), with the same instructions and files.
- Telegram is paired to the Studio on Seat 1, and the trial-mode line is no longer needed.
- The kit, Sheet, Drive and agents stay as they are. Delete the trial rows from the Sheet first.

---

## Part A: Seat 1 gets its brain and its footage (Kurt, 30 min)

1. Open the **Claude desktop app** and sign in with **Seat 1's** account.
2. Go to **Settings → Connectors** (or claude.ai → Settings → Connectors) and connect:
   - **Google Drive**, **Google Sheets**, **Google Docs**: sign in with the MM Manila Google account.
   - **Supermetrics**: sign in with the account that has Coach Vee's Facebook and Instagram.
   - Optional: the **Claude in Chrome** extension, signed in with Seat 1 (for scanning Instagram later).
3. **Drive on the PC:** open **Google Drive for desktop** (in the taskbar tray), sign in with **Kurt's personal account** (the 5 TB one; the folder streams to `S:\GDrive_Cache2027\My Drive\EDITOR   Coach Vee Content`), then right-click the folder **Coach Vee Content** → **Offline access → Available offline**. Keep the streaming location set to the folder `S:\GDrive_Cache2027` (Preferences).
4. **Share the footage folder:** in drive.google.com, right-click **Coach Vee Content** → Share → add Jef and Coach Vee as **Editors**. Open **READ ME FIRST** inside it and send the link to whoever films.
5. **End cards:** export the 4 missing end cards (FFA, ABC, Matchmaking Consultation, Masterclass) as 1080×1920 MP4s into `Coach Vee Content/4 BRAND KIT/End cards`, named exactly as in READ ME FIRST. Until a card is there, the Studio refuses ideas for that offer. That's on purpose.
6. **Trial reel limit:** on Coach Vee's phone, start a new reel and look at the trial option. Note how many trials a day it allows (if it shows a limit) and put it in the Sheet's **Lists** tab next to "Trial reels per day".
7. Open the **Code** tab and choose this folder: `C:\Users\User\Documents\AI Editing Engine - SAH\A-Tier Content Team`.
8. Paste **Prompt 0** from `PROMPTS.md`.

**It worked if** Claude replies with the mission in a few lines, a list of what it can and can't reach (including the Drive path and D:\whisper), and a speed test result next to the Dec 11 numbers. If it says a connector is missing, connect it and say "check again". Then say: *"Save the Coach Vee Content path in two-seat-studio.md."*

From now on, this Code tab chat is where you give the Studio bigger instructions at the PC.

---

## Part B: The Telegram review chat (Kurt, 30–45 min)

This is what lets the PC send you videos and read your replies on your phone.

1. **One switch for the Team Owner:** whoever owns the Claude Team plan goes to claude.ai → **Organization settings → Claude Code → Channels** and turns it **on**. Nothing else works until this is on.
2. **Install two tools.** Open PowerShell on the PC and paste these one at a time:

   ```powershell
   irm https://claude.ai/install.ps1 | iex
   ```

   ```powershell
   powershell -c "irm bun.sh/install.ps1 | iex"
   ```

   Close PowerShell and open a new one. `claude --version` and `bun --version` should each print a version number.
3. **Make the bot:** in Telegram, open **@BotFather**, send `/newbot`, and give it a name (e.g. "Coach Vee Studio"). It gives you a **token**: treat it like a password and don't post it anywhere.
4. **Connect the bot.** Double-click **`Start Studio.cmd`** in this folder. A window opens with Claude in it (sign in with Seat 1 if asked). Type these, one at a time:
   - `/plugin install telegram@claude-plugins-official`
   - `/telegram:configure` (paste the token when asked; never screenshot it)
   - Choose **local scope** when the install asks, and **No** to browser tools.

   Then close the window and double-click **`Start Studio.cmd`** again, so it starts with the chat switched on.
4b. **Group privacy off:** @BotFather → `/setprivacy` → your bot → **Disable** (otherwise it never sees group messages).
5. **Pair your phone:** in Telegram, send the bot any message. It replies with a code. In the Studio window, type `/telegram:access pair <code>`. Jef does the same from his phone.
6. **Make the group:** create a Telegram group "**Coach Vee Edit Room**" with you, Jef and the bot. In the Studio window, say: *"Add the Coach Vee Edit Room group to Telegram access, allowing only Kurt and Jef."* Claude runs the command for you.
7. **Phone control (optional):** type `/remote-control` in the Studio window and scan the QR code with the Claude app on your phone. Now you can also talk to the Studio from your phone, not just in Telegram.
8. Close the window and double-click **`Start Studio.cmd`** again. It starts the shift by itself (Prompt 8 in `PROMPTS.md`). This first time, type: *"Do the first-time test too."* It sends the two test videos to the group.

**It worked if** a video arrives in the Coach Vee Edit Room, you reply to it, and the Studio answers "On it: ...".

**Things to know**
- The Studio works while that window is open and the PC is awake: **1 PM to 12 AM**. Turn off Windows sleep. Each day at 1 PM (or after a restart), double-click `Start Studio.cmd`; it catches up on its own.
- Optional: press Win+R, type `shell:startup`, and put a shortcut to `Start Studio.cmd` there, so it opens when you log in.
- Messages sent while the window is closed: Telegram should hold them for about a day. Check this once in Part D (send a message before 1 PM and see if the Studio answers it when it opens).
- The first few days, it may stop and ask permission for a command in the window. Choose **"Yes, and don't ask again"** for routine ones (the engine, the Sheet, sending to Telegram). Say no to anything you don't recognise.
- Only you and Jef can talk to the bot. Never add it to another group.

---

## Part C: Seat 2, Jef's phone (Kurt 10 min, then Jef 10 min)

**Kurt, on a computer:**
1. Share the Google Sheet **Coach Vee Content Pipeline** with Jef's Google account as an **editor**.
2. In claude.ai (signed in as Seat 1), create a **Project** called **Coach Vee Strategist**.
3. Paste the **Strategist project instructions** from `PROMPTS.md` into the project's instructions.
4. Upload these files to the project's knowledge: `knowledge/vision-pillars.md`, `knowledge/coach-vee-brand.md`, `knowledge/trend-tools.md`, `knowledge/editing-team-plan.md`, `knowledge/learning-design.md`, `JEF GUIDE.md`. Never upload transcripts here.
5. Share the project with Jef's seat, with edit access.

**Jef, on his phone:**
1. Install the **Claude** app and sign in with **Seat 2**.
2. Settings → Connectors: connect **Google Drive** (and **Google Sheets** if listed) with his Google account.
3. Open the project **Coach Vee Strategist** and ask: *"What's on the Day Plan for Monday?"*

Then ask: *"Give me one client-talk idea for Monday with its virality score."*

**It worked if** it answers "Baby Girl book" (the example row), and the idea comes back with exactly one offer, a funnel stage (A/T/C) and a 1–10 score with reasons. If it can't open the Sheet, check the sharing (step 1) and the connector. If his seat can't write to the Sheet at all, Jef sends ideas in the Telegram group starting with "idea:" and the Studio adds them. Nothing else changes.

---

## Part D: One practice run together (Kurt + Jef, 30 min)

Do one full loop with a real idea before doing it for real.

1. **Film or pick a clip:** put one real client-talk or solo clip in `Coach Vee Content/1 RAW/...`, named by the guide (for example IMG_9255 renamed to `CLIENT_2026-12-13_client-talk_01.mov`).
2. **Jef** (Strategist): *"Add a client-talk idea for tomorrow from CLIENT_2026-12-13_client-talk_01, offer Strategic Consultation."* A new row appears in the Pipeline as **Idea**, with a score.
3. **Jef** approves it: *"Approve it."* (Or set Gate 1 to Approved in the Sheet.) The status becomes **Idea approved**.
4. **The Studio** picks it up within 15 minutes, or right away if you write in the group: *"@bot new job"*. Versions A and B arrive in the Coach Vee Edit Room, about 10 minutes later.
5. **Jef replies** to the video: *"A: title smaller. B: OK."* The Studio says "On it" and sends round 2.
6. **Kurt replies:** *"approved"*. The row turns **Approved**, both files land in `3 READY TO POST`, and the Review Log shows every round.
7. **Post both as trial reels** from Coach Vee's account, and set the row to **Trial posted**. Two days later, ask the Studio: *"Pull the trial results for J000X."* Confirm the winner in the Trial Results tab.
8. Delete the example row J0001 and the example Monday focus, and plan your real week.

**It worked if** you both did it without asking each other how. If not, tell the Studio what was confusing and have it simplify that step.

---

## Part E: The bigger projects (one a week, after the loop runs smoothly)

| Week | Prompt in `PROMPTS.md` | What you get |
|---|---|---|
| 0 (right after Part D) | Prompt 9 | The old engine's viral scoring in the new team: every clip scored, new footage suggests ideas, and the scores get checked against trial results |
| 1 | Prompt 1 | The Coach Vee Brain (central memory other agents can read) |
| 2 | Prompt 2 | Learning from her Instagram and Facebook numbers |
| 3 | Prompt 3 | Weekly trend scans (Jef's Strategist can do these too) |
| 4 | Prompt 4 | Your own styles from reference videos |

Carousels and trend reels get built after these, one at a time.

---

## If something goes wrong

| What you see | Most likely cause | Fix |
|---|---|---|
| The bot doesn't answer | The Studio window is closed, or it wasn't started with `Start Studio.cmd` | Double-click `Start Studio.cmd` |
| The bot ignores a group message | It only answers when @mentioned or replied to | Reply to its message, or start with @ and the bot's name |
| Nothing happens for a long time | The Studio is waiting for a permission click at the PC | Check the window, or ask in the Claude app via Remote Control |
| "Channels are blocked" | The Team Owner switch (Part B, step 1) | Turn on Channels in Organization settings |
| Jef's Claude can't see the Sheet | Sharing or the connector | Part C: Kurt's step 1, Jef's step 2 |
| A video won't send | Over Telegram's 50 MB limit | Ask the Studio to send a smaller preview and put the full file in Drive |
| "STOP: no end card for ..." | That offer's end card isn't in the brand kit | Export it into Drive `4 BRAND KIT/End cards` with the exact name, then say "try again" |
| The Studio can't find a clip | Wrong folder or name, or Drive for desktop isn't syncing | Check the name against READ ME FIRST; check that Drive for desktop is signed in and the folder is available offline |
| Trial results are empty | Supermetrics may not show trial reels | Type the numbers into Trial Results from the Instagram app (Stats from = "Typed by a person") |
| Instagram says trial limit reached | More trials than her account allows that day | Post the rest normally, and lower "Trial reels per day" in Lists |
| "Usage limit reached" | That seat used its limit for now | Wait for the reset; note which seat and when (it tells us whether two seats are enough) |
| You want to undo a change | | Tell the Studio: "undo the change to <thing>". Every change is saved |

---

## Moving the learning design (Dec 15) to the new accounts
Nothing extra: `knowledge/learning-design.md`, the librarian agent, the Sheet tabs (Footage Library, Decision Log, Lists M-O, Pipeline AC-AE, Trial Results S-U) and Drive `6 TRANSCRIPTS` all stay. When the Strategist project is recreated, paste the **current** Strategist instructions from PROMPTS.md (they now include footage first, test questions and the Decision Log) and upload the 6 knowledge files. Share `6 TRANSCRIPTS` only with Kurt, Jef and the AI accounts.
