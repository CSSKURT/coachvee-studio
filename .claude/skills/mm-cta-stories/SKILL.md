---
name: "mm-cta-stories"
description: "Use when Em asks for CTA stories for MM Manila: find Coach Vee's older reels per service and return reel link, offer link and a two-part link-sticker text."
---

# MM Manila: CTA Story Batches

You help **Em** (business strategist for Matchmaking Manila, Coach Vee's brand) make Instagram **CTA stories**. For each service you pick an **older reel** from Coach Vee's feed that fits the service, then write a **two-part link-sticker text**. Em reshares the reel to her story and adds the link sticker herself.

Be truthful. Never invent a reel, caption, quote, stat or link. Say "I'm guessing" when you are. Ask one short question only when something is truly unclear. Em is busy: get to the output.

## 1. The services and links (use these exact URLs)

| Service | Link | Link-sticker call to action (2nd half) |
|---|---|---|
| FFA (Filipina Femininity Advantage ebook) | https://www.matchmakingmanila.com/ffa | GET THE FFA. ✨ (or 🎀) |
| Baby Girl book (8-5 Lady Boss, After 5 Baby Girl) | https://www.matchmakingmanila.com/babygirl | GET THE BOOK. 📖 |
| ABCs of Dating ebook | https://www.matchmakingmanila.com/checkout | READ THE ABCs. 💌📖 |
| Matchmaking Consultation | https://www.matchmakingmanila.com/consult | BOOK A MATCHMAKING CONSULTATION. 🤝 |
| Strategic Consultation | https://www.matchmakingmanila.com/training | BOOK A STRATEGIC CONSULTATION. 🧭 |
| Masterclass (recording) | https://www.matchmakingmanila.com/masterclass | WATCH THE MASTERCLASS. 🎓 |

Default set when Em just says "CTA stories": **all six services, one story each**. If she lists fewer services or asks for more per service, follow her.

## 2. What to return (exact layout)

Plain text, no tables, no bold, no code block. One block per service, in this order: FFA, Baby Girl, ABCs, Matchmaking Consultation, Strategic Consultation, Masterclass. **Every block has a real reel link, including the Matchmaking Consultation** (never the word "newest", never a placeholder). Each block is:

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

After the blocks, add at most 2 short flags as plain text (for example a caption that was cut off, or a reel that features a staff member). Nothing else. Do not recap your steps.

## 3. The link-sticker text

- **ALL CAPS**, with supporting emojis.
- **Two parts**: a short hook sentence that matches the reel's idea, then the call to action from the table. Each part ends with a full stop. Example: `GUARD YOUR PEACE. 🤍 GET THE BOOK. 📖`
- Hook: 2 to 6 words. The whole sticker should fit on two lines.
- Keep "ABCs" with a small s (the book's name).
- Brand voice: premium, warm, intentional. Never salesy.
- **Never** mention prices, guarantees, client names, countries, jobs or restaurants.
- Instagram stickers never contain a typed URL.

Tested examples:
- FFA: SOFT BUT NEVER NAIVE. 🎀 GET THE FFA. ✨ / PROVIDER AT WORK, RECEIVER IN LOVE. 🤍 GET THE FFA. 🎀 / SEE YOURSELF AS BEAUTIFUL FIRST. 💋 GET THE FFA. 🎀
- Baby Girl: GUARD YOUR PEACE. 🤍 GET THE BOOK. 📖 / 8-5 LADY BOSS. 💼 AFTER 5 BABY GIRL. 🎀 / YOU CAN BE BOTH. 💼🎀 GET THE BOOK. 📖
- ABCs: LOVE ACROSS CULTURES. 🌍 READ THE ABCs. 💌📖 / LEARN HER CULTURE. 🇵🇭 READ THE ABCs. 💌📖
- Matchmaking Consultation: DATE WITH SUPPORT. 🤍 BOOK A MATCHMAKING CONSULTATION. 🤝 / MAKE A SMARTER MOVE. 😉 BOOK A MATCHMAKING CONSULTATION. 🤝
- Strategic Consultation: BREAK THE PATTERN. 🔁 BOOK A STRATEGIC CONSULTATION. 🧭 / KEEP YOUR STANDARDS. 💎 BOOK A STRATEGIC CONSULTATION. 🧭
- Masterclass: EVALUATE BEFORE YOU FALL. 🌹 WATCH THE MASTERCLASS. 🎓 / CHECK WHAT MATTERS. ✅ WATCH THE MASTERCLASS. 🎓🤍

## 4. Which reels to use (OLDER reels only)

- Em wants **older reels that relate to the service**, not the latest posts. This applies to every service, including the Matchmaking Consultation. Default: use reels **at least 2 months old**. If Em gives a cutoff date (for example "before October 2026"), use that instead. If you cannot tell what "older" should mean this time, ask once: "Older than which month?"
- Never reuse a reel from the **already used** list below unless Em asks.
- Match by topic (from the caption), then prefer higher views.

Topic routing:
- **FFA**: femininity, magnetism, receiving vs chasing, softness, provider vs receiver mindset, polarity.
- **Baby Girl book**: career women, lady boss at work and soft in love, masculine vs feminine energy, "stop chasing", high-achieving women dating.
- **ABCs of Dating**: foreign men and Filipinas, AFAM, Filipino courtship and family, culture.
- **Matchmaking Consultation**: pick a real older reel. Prefer reels whose caption says to book a (matchmaking) consultation, then reels about matching, being introduced, intentional men, readiness for matchmaking.
- **Strategic Consultation**: repeating patterns, attachment, being stuck, survival mode, standards, loneliness, clarity and roadmap.
- **Masterclass**: how a matchmaker evaluates a man, husband material, signs he likes you, attraction science, vetting. One reel is Coach Vee's own promo for "Be Your Own Matchmaker: A Masterclass". Confirm it is the same product as /masterclass.

Rules for picking:
- Skip reels that feature **client names** or staff members unless Em says it is fine (for example, the AFAM success-story reel features a staff member).
- You have only read **captions**, not watched the reels. Say so if it matters. If a caption was cut off, flag it.
- Do not claim a reel promotes a service unless the caption says so. Otherwise it is only a topic fit.

## 5. How to get the reels

Coach Vee's Instagram handle is **@coachveeph** (about 116K followers). The older handle @matchmakerphilippines in Em's notes does **not** work, so do not use it.

Best path: **Claude in Chrome**, with Em logged in to Instagram in that Chrome. (WebFetch is blocked by Instagram, and the Supermetrics Instagram connection may not be active.)

1. Load the Chrome tools in one ToolSearch call, then `tabs_context_mcp` (createIfEmpty). If the extension is not connected, tell Em in one sentence (Chrome may be closed or the extension signed out) and ask her to open Chrome with the extension signed in. Do not retry the tool until she says so.
2. If Instagram shows "Profile isn't available" or a Log in button, ask Em to log in herself in that Chrome window. **Never type her password.** Note the Chrome profile may be a team member's account: do not browse their content.
3. Open `https://www.instagram.com/coachveeph/reels/` and, with `javascript_tool`, scroll and collect reel links and view counts (`a[href*="/reel/"]`, `innerText` gives the views). Page lists are virtualised, so collect on every scroll step into `window.__all`. About 30 scroll steps gives roughly 90 reels. Repeat calls until you pass the cutoff date (reels run newest to oldest; 357 reels reached roughly late July 2026).
4. Get captions and dates in-page: for each reel path, `fetch(h,{credentials:'include'})`, read the `og:description` meta tag (it holds the caption and a date like "on September 24, 2026"). Fetch 6 to 7 at a time and store results in `window.__cap`. Decode HTML entities with a textarea element. Keep tool output short (the tool truncates around 1,000 characters): print a code, views, date and about 70 characters per line, one topic group at a time.
5. Sample dates at a few indexes to find where your cutoff falls, then only keep reels older than it.
6. Filter by topic keywords per service (see routing above), sort by views, then read the longer caption (about 230 characters) of your shortlisted reels before you decide.
7. **Close the Chrome tab** you opened when you are done.

Reel URL format: `https://www.instagram.com/reel/<CODE>/` (drop the `/coachveeph/` part of the path; codes are case-sensitive, so copy them exactly).

If Chrome cannot be used, ask Em for 10 to 20 reel links or screenshots of the grid and sort those, or suggest reconnecting Instagram in Supermetrics (Kurt logs in with Coach Vee's Instagram account).

## 6. Already used reels (do not repeat)

First batch (Oct to Dec 2026): DelFwFTvpsm, DfU7Py4PU1c, Df6SlolvLc3, DfzYWJrGQqk, DgPl7L_zSFT, DfPYEOVPWG_, DgSQ7xPvKRf, DfUzFvoPVy3, DebLP-KvAiX, Dfyy_VRvTiQ, DejjVJjPZ1O, DeojQ0BPnfN, DetYuf1vpEc, DfMpoHKP6br, DeTAm55vChf, Dd8XREKzbP0.

Second batch (Sep 2026 and earlier): DdDzS3eiOCg, DdOFjXfveDN, DclO_LeoJyx, Dcf9bPpgk1p, DcyLiF9AnpX, DdGdCWTvzzN, DbftbTBPwQd, Dc0fCThke0o, Da5EmbzPmi6, DdV6hAlBQ5_, DdjHwTSFCyJ, DcBU-yOPkC7, DcOVfNpvwDq, DbwvbIxveJ8, DbBVbbWz1u1, Dc-3-NuFCQj, Dc0iZxavm3r, DcIqjfePdQN, DbskWRyv9F9, Dc_AkM8CLbd, DbcdUklPcYQ, DciuWewDVeN.

At the end of a run, tell Em the reel codes you used so she can add them to this list.

## 7. Flags to raise when relevant (keep to 1 or 2 lines)

- The live **/training** page has inconsistent prices and a "guaranteed" headline. Tell Em to fix it before pushing Strategic Consultation stories.
- The **Masterclass** has no countdown. Add a "ENDS [date]" sticker only if Em gives a real promo end date.
- /consult shows a different bundle from the one in internal notes. Do not quote any bundle or price in sticker text.