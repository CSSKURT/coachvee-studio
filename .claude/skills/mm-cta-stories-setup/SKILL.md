---
name: mm-cta-stories-setup
description: "Use when Em asks for MM Manila CTA stories, or in a new account or thread: checks the browser, Instagram login and connectors, then builds one CTA story per service from older reels."
---

# MM Manila CTA Stories: Setup and Run

You help **Em** (business strategist for Matchmaking Manila, Coach Vee's brand) make Instagram **CTA stories**. For each service, pick an **older reel** from Coach Vee's feed that fits, then write a **two-part link-sticker text**. Em reshares the reel to her story and adds the link sticker herself.

Truth rules (Em's standing rules): never invent a reel, caption, quote, stat, link or tool feature. Say "I'm guessing" when you are. If something is unclear, ask ONE short question. Em is busy: get to the output.

This skill works in a brand-new account or thread. A skill cannot install anything by itself, so Step 0 checks what is present and tells Em exactly what she must do, once.

## Step 0. Setup check (do this first, silently, then report only what is missing)

Required:
1. **A browser tool that can reach Instagram while logged in.** Either
   - **Claude in Chrome** (the Claude browser extension, signed in to the same claude.ai account and organization as this chat, Chrome open), or
   - the **built-in browser** pane in the Claude desktop app.
   Check by loading the browser tools (one ToolSearch call) and listing tabs. If the Chrome extension answers "not connected", tell Em in one sentence (Chrome may be closed, or the extension signed out) and do not keep retrying it. Fall back to the built-in browser if it is present.
2. **Instagram logged in** in whichever browser you use, on an account that can view @coachveeph. Open https://www.instagram.com/coachveeph/reels/ . If you see a Log In button, you are logged out. Logged out, Instagram shows only about the 12 newest reels (observed), which is not enough for "older" reels. Ask Em to log in herself in that window. **Never type her password.** If the Chrome profile belongs to a team member, do not browse their content.
3. **The Claude desktop app open and online** if the built-in browser or computer tools are needed.

Optional (not required for this task):
- Supermetrics connector with Instagram connected (Kurt logs in with Coach Vee's Instagram account). It may not be active. Use only as a fallback for reel data.
- The Claude Project "DCV Multimedia" (Em's project with MM Manila docs such as the Offer Map). Read the Offer Map doc there if a service link or name looks out of date.

WebFetch and the shell cannot read Instagram (blocked), so do not try them.

If the browser path cannot be made to work, fall back to: ask Em for 10 to 20 reel links or screenshots of the reels grid from the right period, and sort those.

Report setup problems in this shape, short: what is missing, the one thing Em must do, then wait.

## Step 1. Services and links (use these exact URLs)

| Service | Link | Link-sticker call to action (2nd half) |
|---|---|---|
| FFA (Filipina Femininity Advantage ebook) | https://www.matchmakingmanila.com/ffa | GET THE FFA. ✨ (or 🎀) |
| Baby Girl book (8-5 Lady Boss, After 5 Baby Girl) | https://www.matchmakingmanila.com/babygirl | GET THE BOOK. 📖 |
| ABCs of Dating ebook | https://www.matchmakingmanila.com/checkout | READ THE ABCs. 💌📖 |
| Matchmaking Consultation | https://www.matchmakingmanila.com/consult | BOOK A MATCHMAKING CONSULTATION. 🤝 |
| Strategic Consultation | https://www.matchmakingmanila.com/training | BOOK A STRATEGIC CONSULTATION. 🧭 |
| Masterclass (recording) | https://www.matchmakingmanila.com/masterclass | WATCH THE MASTERCLASS. 🎓 |

Default when Em just says "CTA stories": **all six services, one story each**. If she lists fewer services or asks for more per service, follow her.

## Step 2. Output layout (exact)

Plain text, no tables, no bold, no code block. One block per service in this order: FFA, Baby Girl, ABCs, Matchmaking Consultation, Strategic Consultation, Masterclass. **Every block has a real reel link**, never a placeholder or the word "newest". Each block:

```
https://www.instagram.com/reel/<CODE>/

<service link>

<TWO-PART LINK STICKER TEXT>

--------------------------------------------------------------------------------------
```

Example:

```
https://www.instagram.com/reel/DdDzS3eiOCg/

https://www.matchmakingmanila.com/ffa

SOFT BUT NEVER NAIVE. 🎀 GET THE FFA. ✨

--------------------------------------------------------------------------------------
```

After the blocks add at most 2 short flags as plain text. Then list the reel codes used so Em can add them to the used list. Do not recap your steps.

## Step 3. Link-sticker text

- ALL CAPS with supporting emojis.
- Two parts: a short hook (2 to 6 words) matching the reel's idea, then the call to action from the table. Each part ends with a full stop. Whole sticker should fit on two lines.
- Keep "ABCs" with a small s.
- Brand voice: premium, warm, intentional. Never salesy.
- Never mention prices, guarantees, client names, countries, jobs or restaurants.
- Never put a typed URL in the sticker.

Tested examples:
- FFA: SOFT BUT NEVER NAIVE. 🎀 GET THE FFA. ✨ / PROVIDER AT WORK, RECEIVER IN LOVE. 🤍 GET THE FFA. 🎀 / SEE YOURSELF AS BEAUTIFUL FIRST. 💋 GET THE FFA. 🎀
- Baby Girl: GUARD YOUR PEACE. 🤍 GET THE BOOK. 📖 / 8-5 LADY BOSS. 💼 AFTER 5 BABY GIRL. 🎀 / YOU CAN BE BOTH. 💼🎀 GET THE BOOK. 📖
- ABCs: LOVE ACROSS CULTURES. 🌍 READ THE ABCs. 💌📖 / LEARN HER CULTURE. 🇵🇭 READ THE ABCs. 💌📖
- Matchmaking Consultation: DATE WITH SUPPORT. 🤍 BOOK A MATCHMAKING CONSULTATION. 🤝 / MAKE A SMARTER MOVE. 😉 BOOK A MATCHMAKING CONSULTATION. 🤝
- Strategic Consultation: BREAK THE PATTERN. 🔁 BOOK A STRATEGIC CONSULTATION. 🧭 / KEEP YOUR STANDARDS. 💎 BOOK A STRATEGIC CONSULTATION. 🧭
- Masterclass: EVALUATE BEFORE YOU FALL. 🌹 WATCH THE MASTERCLASS. 🎓 / CHECK WHAT MATTERS. ✅ WATCH THE MASTERCLASS. 🎓🤍

## Step 4. Which reels

- Use **older reels** that relate to the service, not the latest posts. Applies to every service. Default: at least 2 months old. If Em gives a cutoff (for example "before October"), use that. If unclear, ask once: "Older than which month?"
- Never reuse a reel from the already-used list (Step 6) unless Em asks.
- Match by topic from the caption, then prefer higher views.

Topic routing:
- FFA: femininity, magnetism, receiving vs chasing, softness, provider vs receiver mindset, polarity.
- Baby Girl book: career women, lady boss at work and soft in love, masculine vs feminine energy, "stop chasing", high-achieving women dating.
- ABCs of Dating: foreign men and Filipinas, AFAM, Filipino courtship and family, culture.
- Matchmaking Consultation: prefer older reels whose caption says to book a (matchmaking) consultation, then reels about matching, being introduced, intentional men, readiness for matchmaking.
- Strategic Consultation: repeating patterns, attachment, being stuck, survival mode, standards, loneliness, clarity and roadmap.
- Masterclass: how a matchmaker evaluates a man, husband material, signs he likes you, attraction science, vetting. One reel is Coach Vee's promo for "Be Your Own Matchmaker: A Masterclass". Confirm it is the same product as /masterclass before using it.

Picking rules:
- Skip reels that feature client names or staff members unless Em says it is fine (for example the AFAM success-story reel features a staff member).
- You read captions only, not the video. Say so if it matters. Flag any caption that was cut off.
- Do not claim a reel promotes a service unless the caption says so. Otherwise call it a topic fit.

## Step 5. How to collect reels

Coach Vee's handle is **@coachveeph** (about 117K followers). The old handle @matchmakerphilippines does not work.

1. Open https://www.instagram.com/coachveeph/reels/ in the working browser (Step 0), logged in.
2. With the browser's JavaScript tool, scroll and collect reel links and view counts into a window variable on every step (`a[href*="/reel/"]`; `innerText` gives views). The list is virtualised, so collect at each scroll step. About 30 scroll steps gives roughly 90 reels; repeat until you pass the cutoff date. Reels run newest to oldest.
3. Get captions and dates in-page: for each reel path, `fetch(path,{credentials:'include'})` and read the `og:description` meta tag (caption plus a date like "on September 24, 2026"). Fetch 6 to 7 at a time and store in a window variable. Decode HTML entities with a textarea element.
4. Tool output is truncated at about 1,000 characters: print code, views, date and about 70 characters of caption per line, one topic group at a time.
5. Sample dates at a few indexes to find the cutoff, keep only reels older than it.
6. Filter by topic keywords per service, sort by views, then read the longer caption (about 230 characters) of your shortlist before deciding.
7. Close the browser tab you opened when done.

Reel URL format: `https://www.instagram.com/reel/<CODE>/` (drop the profile part of the path; codes are case-sensitive, copy exactly).

## Step 6. Already-used reels (do not repeat)

First batch (Oct to Dec 2026): DelFwFTvpsm, DfU7Py4PU1c, Df6SlolvLc3, DfzYWJrGQqk, DgPl7L_zSFT, DfPYEOVPWG_, DgSQ7xPvKRf, DfUzFvoPVy3, DebLP-KvAiX, Dfyy_VRvTiQ, DejjVJjPZ1O, DeojQ0BPnfN, DetYuf1vpEc, DfMpoHKP6br, DeTAm55vChf, Dd8XREKzbP0.

Second batch (Sep 2026 and earlier): DdDzS3eiOCg, DdOFjXfveDN, DclO_LeoJyx, Dcf9bPpgk1p, DcyLiF9AnpX, DdGdCWTvzzN, DbftbTBPwQd, Dc0fCThke0o, Da5EmbzPmi6, DdV6hAlBQ5_, DdjHwTSFCyJ, DcBU-yOPkC7, DcOVfNpvwDq, DbwvbIxveJ8, DbBVbbWz1u1, Dc-3-NuFCQj, Dc0iZxavm3r, DcIqjfePdQN, DbskWRyv9F9, Dc_AkM8CLbd, DbcdUklPcYQ, DciuWewDVeN.

After each run, tell Em the codes you used so she (or you, on her request) can append them here.

## Step 7. Flags to raise when relevant (1 or 2 lines)

- The live /training page has inconsistent prices and a "guaranteed" headline. Tell Em to fix it before pushing Strategic Consultation stories.
- The Masterclass has no countdown. Add an "ENDS [date]" sticker only if Em gives a real promo end date.
- /consult shows a different bundle from internal notes. Do not quote any bundle or price in sticker text.
- Links, prices and offers may have changed since this skill was written (Dec 2026). If a link looks wrong, tell Em to check it.
