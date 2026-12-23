# Studio editing team: refined plan (DRAFT, Dec 13, 2026)

Status (Dec 13, evening): **built and tested, waiting for Kurt's notes.** This adds to `two-seat-studio.md`. Where the two disagree, this file wins.

What exists now:
- **Talking-reel skill** (`.claude/skills/talking-reel`): Finisher A = `styles/house.json`, Finisher B = `styles/bold-modern.json`. Test: `S:\yt-shorts\review\TEST-clienttalk\` (v1A 49 s, v1B 30 s, and `compare_with_OUTPUT433.jpg`).
- **Drive repository** "Coach Vee Content", with folders, a READ ME FIRST naming guide and 2 end cards (Strategic Consultation, Baby Girl).
- **Pipeline Sheet:** a Client talk type, virality columns X–AB, a Trial Results tab, statuses "Trial posted" and "Shared to followers", and 3 ideas a day × 2 versions in Lists.
- **Subagents** (Dec 13, night): `.claude/agents/` story-editor, finisher, qc-checker, results-analyst. Filler reels now also end on the offer's card.
- **Prompts:** Prompt 8 (the Studio shift, Producer) and the Strategist instructions (scores, offer map, A/T/C topics) are updated in `PROMPTS.md`.

## 1. Decisions (Kurt, Dec 13)

| Topic | Decision |
|---|---|
| Where editing happens | Only on the Studio seat (the PC). The Studio makes the **story cut and the polish**. Kurt and Jef only review. |
| Daily output | 3 ideas × 2 versions = **6 trial reels a day**: 1 interview/podcast reel, 1 filler reel, 1 Coach Vee and client talk. |
| How versions differ | **Clean test (Dec 15):** A and B differ in **one storytelling question** (hook type, story order, length, on-screen hook, or format). Title, music and Kurt's house look stay the same. See `learning-design.md`. |
| Offer rule (strict) | An idea has **one** offer. Every version ends with that offer's end card and CTA, and nothing else. |
| Idea review (Strategist seat) | Each idea comes with: a score against Coach Vee's past winners, trend momentum, an AI virality score from 1 to 10 with the reasons, and offer fit. |
| Client talks | Coach Vee sits at a laptop and the client is heard, not seen. **Always disguise the client's voice** and cut anything that identifies them: names, country, job, workplace. |
| Results | The Studio pulls stats automatically (Supermetrics, if it covers trial reels). **A person confirms** which version gets shared to followers. |
| Output size | **1080×1920**, 30 fps, audio at -14 LUFS. |
| Raw footage | One shared Google Drive repository (see section 5). |

## 2. Kurt's house style

Learned from OUTPUT417–446 in `D:\Kurt\Downloads` and from the Katana Lab chat. Frame grids are in `S:\yt-shorts\review\kurt-refs\`.

**Story**
- Talking reels run 40–60 s and are almost always one continuous shot (0 scene cuts in 424, 433 and 439).
- The story is **rebuilt, not trimmed**. Example: OUTPUT433 turns a 2:42 raw clip (IMG_9255) into about 40 s. It opens on the strongest line, "it's not fair for your partner to make him or her the source of your happiness", which sits about 20 s into the raw. It then jumps forward and back to build the argument.

**Title**
- Sits at the top in tall, condensed serif capitals in ivory ("HER SECRET DATE TEST", "STOP MAKING HIM…").
- An optional second line in italic script ("can he handle it?").
- Can sit behind Coach Vee's head (skill `mm-title-behind-head`, using MediaPipe).

**Captions**
- 2–4 words at a time in white bold sans (Inter), in the lower middle of the frame.
- 1–2 key words per line in **red italic serif** ("stabbed", "love life", "romantic movies").
- Captions never cover her chin or face. Katana moves them from y 1130 to y 1200 during punch-ins.

**Polish**
- "Fresh" colour grade with no vignette.
- Subtle under-eye retouch that tracks her face.
- Punch-ins alternate between 100% and 115% each sentence, centred on her face.
- Audio levelled to -14 LUFS.

**Privacy**
- Client faces are blurred (424, 439) and client voices are filtered.
- Cleavage blur only when asked.

**Ending**
- The offer's end card: "System in Love" for the Strategic Consultation, or the "8–5 Lady Boss, After 5 Baby Girl" book card for /babygirl.
- Sometimes a falling-hearts overlay.

**Filler reels** (OUTPUT425, 18 s)
- Slow, editorial photos of Coach Vee with thin serif words ("Lady Boss", "Baby Girl", "You are both."), ending on the book card.
- This is quieter than the filler template v1 we built (bold Anton, boxes). v1 needs a house style that matches this.

**Topic mining** (from Katana)
- Topics are tagged by funnel stage: **A** = Awareness, **T** = Trust, **C** = Conversion.
- Each topic gets a code (A1, T2…), a hook, IN→OUT timestamps, its offer and privacy flags.

## 3. Offer map (one offer per idea)

| Offer | Link | Topics it fits |
|---|---|---|
| Baby Girl book | matchmakingmanila.com/babygirl | Lady-boss dating struggles, polarity, receiving |
| FFA ebook / ebook + coaching | matchmakingmanila.com/ffa | Femininity, magnetism, receiving vs chasing |
| ABCs of Dating ebook | matchmakingmanila.com/checkout | Love across cultures, foreigners and Filipinas |
| Matchmaking Consultation | matchmakingmanila.com/consult | "Is matchmaking for me?", readiness, vetting |
| Strategic Consultation | matchmakingmanila.com/training | Stuck, repeating patterns, not ready for matchmaking |
| Masterclass | matchmakingmanila.com/masterclass | Dating with a system, attraction science, standards |
| Three e-books bundle "Love. Self. Life." (added Dec 18) | matchmakingmanila.com (card shows the home page) | Broad self-work in one offer: dating basics (Love), femininity (Self), lady boss balance (Life); good for moving on / self-love talks |

End cards ready (Dec 18): Strategic Consultation, Baby Girl, Masterclass, Matchmaking Consultation (1-on-1), Three e-books. Still missing: FFA and ABCs on their own.

The Katana chat found some problems on the live pages (prices that don't match, a "guaranteed" headline, broken privacy links). They're listed there for Weng and Em.

## 4. The editing team (subagents on the Studio seat)

| Role | Job |
|---|---|
| **Producer** (the main Studio session) | Reads approved ideas from the Pipeline, writes each job's brief, hands the work to the subagents below, sends versions to Telegram, logs every round. Prompt 8 in `PROMPTS.md`. |
| **Story editor** (`.claude/agents/story-editor.md`) | Finds the raw clip, gets word timings, works out who speaks, writes **two cuts that differ only in the row's test question** into recipe.json, and cuts out anything that identifies a client. |
| **Finisher** (`.claude/agents/finisher.md`, one run per version) | Version A in the house style (section 2), version B in the second look. A and B render at the same time. |
| **QC checker** (`.claude/agents/qc-checker.md`) | Runs the checklist in `engine-and-qc.md`, plus: captions match the audio, the offer matches the idea, the client is disguised, nothing identifies a client, the safe zones are clear, A and B differ only in the test question. |
| **Results analyst** (`.claude/agents/results-analyst.md`) | Pulls trial numbers 48–72 h after posting, suggests a winner with the reason, drafts the lesson for the Brain. A person confirms. |

**Shift:** the Studio window is open 1 PM to 12 AM (Kurt opens it with `Start Studio.cmd`, which starts the shift by itself). It checks every 15 minutes, catches up on start (replies, open revisions, approved ideas, due results), posts a 9 PM summary and a closing note. The Strategist stays on claude.ai, so planning works any time.

Daily flow:
1. Ideas are approved.
2. The Studio makes 6 versions and runs QC.
3. It sends them to Telegram, and Kurt or Jef reply with changes.
4. Once Kurt gives the final OK, a person posts each version as a trial reel. Claude never posts.
5. The Studio pulls the stats, a person confirms the winner, and the winner is shared to followers.
6. What won and why goes into the Brain.

**Instagram trial reels (check before day 1)**
- Meta's own page says trial reels are shown to non-followers first. You can share a reel to followers yourself, or let Instagram do it automatically when it performs well: [Instagram creators blog](https://creators.instagram.com/blog/instagram-trial-reels).
- There is **no official daily limit**. A third-party guide says some accounts get about 5 a day and that going over can pause the feature: [Publer](https://publer.com/blog/en/instagram-trial-reels-guide/). Before day 1, check Coach Vee's app for her cap. If it's 5, post 5 trials and 1 normal reel.
- Another third-party source says trial reels need a public account with 1,000+ followers: [SocialPilot](https://www.socialpilot.co/de/blog/instagram-reels-algorithm).

## 5. Drive repository (proposal)

```
Coach Vee Content/
├─ 1 RAW/
│  ├─ Podcasts & Interviews/   POD_
│  ├─ Client Talks/            CLIENT_
│  ├─ Coach Vee Solo/          SOLO_
│  ├─ B-roll & Lifestyle/      BROLL_
│  └─ Photos/                  PHOTO_
├─ 2 REVIEW/          (the Studio puts versions here, one folder per Job ID)
├─ 3 READY TO POST/   (Kurt-approved finals)
├─ 4 BRAND KIT/       (End cards, Music, Watermark)
└─ 5 INSPO REELS/     (reference reels, one subfolder per style)
```

**File name:** `TYPE_YYYY-MM-DD_short-topic_NN.ext`, where YYYY-MM-DD is the date it was filmed (or uploaded, if you're not sure).

- `CLIENT_2026-12-13_client-talk_01.mov` (this is IMG_9255)
- `SOLO_2026-12-14_baby-girl-morning-ritual_01.mov`
- `BROLL_2026-12-14_bgc-cafe-walk_03.mov`
- `POD_2026-12-10_almost-honest-high-value-man.mp4`

YouTube podcasts don't need uploading. Put the link in the Pipeline.

**Rules for the people uploading:**
1. Put the file in the right folder.
2. Name it TYPE_date_topic_number. On a phone, the date and a few topic words are enough; the Studio fixes the rest.
3. Never put a client's name in a file or folder name.
4. Don't rename a file once a Job uses it.

**Moved Dec 15** in **Kurt's personal Google Drive** (5 TB). On the PC: `S:\GDrive_Cache2027\My Drive\EDITOR   Coach Vee Content` (Google Drive for desktop streams it there). It must be shared (Editor) with Jef, Coach Vee and the Google account Claude's connectors use. The first copy in the connector account (id 16o66uL_h9HF6pDkrPKDq31rTAAPtI-9j) is retired.

**On the PC:** Google Drive for desktop must mirror `Coach Vee Content` so the Studio reads the files as normal local files. Drive for desktop is running on this PC, but no drive letter showed up yet (setup step in `two-seat-studio.md`).

## 6. Still to decide or check

- Coach Vee's daily trial cap (check in the app).
- Whether Supermetrics reports trial reels separately.
- Who on the team posts the trials.
- The Finisher B look until the inspo reels arrive (interim: `bold-modern`).
- The 4 missing end cards: FFA, ABC, Matchmaking Consultation, Masterclass.
- A house filler style like OUTPUT425 (editorial photos with thin serif words).
- The exact fonts from Kurt's CTA. Titles use Bodoni Moda Bold + Pinyon Script until he names the real ones.

## First approved reel (J0002, Dec 15, 2026, after 3 rounds)
Kurt's bar, learned from his notes. Every reel must have all of these:
- Background music, ducked under speech, carried louder into the outro.
- A light client voice (pitch 1.07, formants kept), never male-sounding.
- Title behind her head, readable in the first 3 s (auto-fit above the head).
- English captions as whole sentences, tight 2-line blocks, red key words grouped, fast slide-fade-up, no overlaps.
- Lines that breathe (never clipped).
- A green-screen hearts outro that lands after her last line.
- A and B that tell the story differently (in order vs. verdict first). *Since Dec 15: same music, title and look; only the storytelling question differs (clean tests).*

## Decisions at the move to the new account (Kurt, Dec 16, 2026)
- **Studio seat:** runs on the new Claude account; Kurt is the Owner. **Strategist:** rebuilt on the new account, Kurt only for now (Jef joins later).
- **Practice phase:** nothing is posted yet and no results are counted until Kurt says so.
- **Client talks:** clients agreed to have them posted. Voices stay disguised and identifying details are still cut.
- **Music:** released songs are allowed, with reels at 59 s or less. Kurt knows this is his call: a short length does not by itself make a song fair use, and Instagram can still mute or limit a reel. This replaces the Dec 16 morning request for a non-commercial track on J0005.
- **The look from here:** Kurt adds reference reels, the editor replicates their style, Kurt puts his spin on it (`style-library/README.md`). He also wants to change the **colour and the ending**; details to come from him.

### Open jobs at the move (remove this list once they are done)
| Job | Where it stopped | Next |
|---|---|---|
| J0004 client talk | v1A and v1B passed QC with warnings. **Kurt approved both, Dec 16** | Final QC, copy to `3 READY TO POST`, update the Sheet (Gate 3, Approved by, Status) |
| J0003 podcast | v1A and v1B re-rendered Dec 16 10:34 after QC v1 failed both | QC again, then send to Telegram |
| J0005 filler | Recipe ready with "Criminal" from 44.5 s; not rendered | Render A and B, QC, send |
| J0002 client talk | Approved Dec 15, in `3 READY TO POST` | Nothing: not posted (practice phase) |

## The Christmas posting run (Kurt, Dec 18, 2026)

Kurt's words: "the new incoming footage after this run will be videos that we will push out to public by christmas, so it needs to be up to my standards, I will revise and comment on your work as we go along and you need to be able to adapt to style I want, we keep a record of how I want the style of videos to look like, then we need to containerize or simply compact everything into a transferrable skill or folder that can be placed on github so that my manager who is also creating an automated video editor can learn the style of editing I do ... approach everything we will do tonight as something to be remembered and documented or shared later on".

What that means for the Studio:
- **These reels are meant to go public.** The practice phase ends for this run only: every reel must reach Kurt's standard before he approves it. Still, Claude never posts. Kurt gives the final approval; a human posts.
- **Formats this run:** interview / podcast reels and client talk reels (plus Coach Vee solo talks). **Filler reels are paused** (Kurt, Dec 18: he has more notes for them later).
- **Kurt revises, the Studio adapts.** Every look note goes into `knowledge/style-log.md` in his exact words, with what changed and where it lives. The house look (`.claude/skills/talking-reel/styles/house.json`) is the current answer; J0003 round 2 is its newest example.
- **Then package it.** At the end, the house look, the style log, the engine and the rules become one shareable skill/folder on GitHub for Kurt's manager (who is building an automated editor). Write everything so a video editor, not a developer, can follow it. No client footage, transcripts or names in that package.

Footage for this run (Footage Library tab has the details and top moments):

| File (1 RAW) | What | Used so far |
|---|---|---|
| Client Talks / CLIENT_2026-12-15_client-talk_01.MOV | Client session, part 1 | Not yet |
| Client Talks / CLIENT_2026-12-15_client-talk_02.MOV | Client session, part 2 | J0004 |
| Client Talks / CLIENT_2026-12-15_client-talk_03.MOV | Client session, part 3; 04:12-06:04 is a clean solo to camera with her own 1-on-1 CTA. Client voice 00:00-04:11; cut 03:58 | Not yet |
| Coach Vee Solo / SOLO_2026-12-15_moved-on-indifference-not-hate_01.MOV | "If you still hate your ex, they still have power over you"; teases her How to Move On course (no end card yet). False start 00:28-00:32. **Offer: Strategic Consultation** (decided Dec 18, see below) | Not yet |
| Podcasts & Interviews / POD_2026-11-28_dzmm-mari-tres-teleradyo_01.mp4 | DZMM Mari-Tres, Coach Vee co-hosts | Not yet |
| Podcasts & Interviews / PODCAST_2026-02-12_life-over-whiskey-dating-dos-donts_01.mp4 | Life Over Whiskey guest episode | J0003 (many moments left) |

End cards ready: Strategic Consultation, Baby Girl, Masterclass, Matchmaking Consultation (1-on-1), Three e-books "Love. Self. Life." (see section 3).

**Schedule (Kurt, Dec 18):** Dec 23 to 28, **2 public reels a day** (12 in all): **1 interview/podcast reel + 1 reel from Client Talks or Coach Vee Solo** each day. In the Day Plan tab; Lists K2 (ideas per day) is 2 for this run.

**Solo talk offer (decided by the Studio, Kurt asked, Dec 18): Strategic Consultation.** Her message is "if you still hate your ex, they still have power over you; you've moved on when you feel nothing". The viewer it speaks to is still emotionally stuck on an ex. Our offer map sends "stuck, repeating patterns, not ready for matchmaking" to the Strategic Consultation. Not Matchmaking Consultation: someone who still hates an ex isn't ready to be matched yet. Not the e-books: they aren't about moving on. Her closing "this is the science of moving on" is a teaser for a course we have no card for: end the reel before it, at "move on ka na, girl" (01:39).

**Three more interviews to add (Kurt, Dec 18).** YouTube blocks downloads from the Studio PC ("Sign in to confirm you're not a bot"), and the Studio doesn't work around that. Kurt uploaded them (Dec 18) and the Librarian added them: Footage Library rows 9-11, transcripts in 6 TRANSCRIPTS (files are .webm, 4K AV1). Life in Progress has no watermark and no cutaways (easiest to cut); Too Hot and Amigas carry show logos/mic flags and host cutaways. Many stats/credential lines are marked VERIFY in the rows:
- `POD_2026-06-11_too-hot-for-podcast-love-isnt-a-feeling_01.webm`: "Love Isn't a Feeling (And Other Dating Truths with Coach Vee)", Too Hot For Podcast S2E27, Sonder, 28:23, youtu.be/wXpoK4D1E5o
- `POD_2026-02-14_amigas-podcast-dating-in-2026_01.webm`: "Amigas Podcast S2 EP1 Dating in 2026 - The Rules Have Changed", Priscilla Meirelles, 59:14, youtu.be/xDABquZLVO8
- `POD_2025-08-23_life-in-progress-finding-the-one_01.webm`: "How You Can Find 'The One' with Matchmaker & Dating Coach Vanessa", Life in Progress Podcast, Angely Dub, 43:35, youtu.be/moG5Us0k4q0

**Watermark on solo talking reels (Kurt, Dec 23).** Coach Vee solo-to-camera reels carry the "Matchmaker & Dating Coach Vee" watermark, on the upper or the bottom part of the frame. File: Drive `4 BRAND KIT/Watermark/coach-vee-watermark.png` (PC copy `S:/yt-shorts/brand-kit/watermark/`), a transparent PNG with its own soft opacity. It must never cover her face, the title or the captions. Solo reels only, not interviews or client talks. The engine doesn't place it yet: the Studio adds that, and Kurt approves the size and position on a still first.
