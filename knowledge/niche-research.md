# Niche research: Coach Vee vs similar creators

First pass: Dec 15, 2026, from the public Instagram reels grids (view counts as shown) and the reel pages. Redo monthly.

## The method (from Brody Glanville's reel, Dec 13, 2026)

1. Pick creators in the same niche that Coach Vee takes inspiration from.
2. Pull their reels with the numbers (views, likes, comments, shares, saves).
3. Find the outliers: the reels doing far better than that creator's own median.
4. Link the numbers to the words: which ideas, hooks and wording perform.
5. Write hooks, then run each hook through a checklist of things AI should never do, rewriting until it passes every check.

His version uses an Apify scraper. Ours uses Claude in Chrome reading the reels grid (logged in), plus Whisper on downloaded reels for the words. The Supermetrics "Instagram Public Data" login would also work, but it isn't connected and the trial ends Dec 16.

## The numbers

| Creator | Followers | Reels read | Median views | Median ÷ followers | Top reel |
|---|---|---|---|---|---|
| @coachveeph (Coach Vee) | 117K | 48 | 23.5K | 0.2× | 2.8M ("They may be cheating if they're no longer doing this with you", collab) |
| @emilylyoness (Emily Lyons, matchmaker) | 862K | 108 | 1.0M | 1.2× | 18.9M |
| @jillianturecki (Jillian Turecki, relationship teacher) | 4.2M | 48 | 1.2M | 0.3× | 17.1M |

Coach Vee's recent winners: 783K (Dec 13, "Don't settle for less than you deserve", trending "Stop the wedding" audio over a scene), 315K (podcast collab, 3-month rule), 256K.

## What Emily does (why her median beats her follower count)

- **Re-enacted client sessions.** Her pinned note says the conversations are real, but the videos are re-enactments with actors: "I would never record a client." This is the answer to our voice-change problem. Coach Vee's client stories can be re-enacted, or told by Coach Vee herself, instead of pitch-shifting a real client.
- **Story-title hooks on screen**, in title case, stating a conflict: "He Found Out She Makes More Money Than Him. Now He Wants To Cancel." (10.5M), "He Googled His Date. Then He Wanted To Cancel." (10.5M pinned), "She's On Her First Date Since Her Divorce…", "Helped His Ex-Wife Get Married".
- **One conflict per video and a turn**: the client says something revealing, Emily names it calmly ("that's not an apology, that's a counter offer"), and the client shifts. The comments argue about the client, which drives comments and shares.
- **Emotional range**: sobriety (18.9M), grief and a widower dating again (8.2M), money and ego (10.5M), unfollowing an ex for a girlfriend (5.1M).
- **Captions are short reflections**, not sales copy. The offer lives in the bio, not every caption.
- **Length** 66–118 s for the 5 downloaded. Our final edits are capped at 59 s, so we take her structure, not her length.

## What this means for our system

1. Client talks: re-enact or retell instead of pitch-shifting. Pitch shifting stays only as a light fallback (about 0.94×), never a male-sounding voice.
2. Hook = a story title in title case on screen for the whole first beat, stating the conflict.
3. Version A and version B must be different stories of the same moment (e.g. A = in order, conflict reveal at the end; B = start on the punchline, then rewind), not just different fonts.
4. Music bed under every reel (4 BRAND KIT/Music), ducked under speech. Final reels stay at 59 s or less (Kurt's rule, Dec 15).
5. Score new ideas against these outliers (Prompt 9 scoring).

## To do next time
- Add more peers (Matthew Hussey's grid didn't load; try again), plus Filipino dating creators.
- Read likes, comments and shares per top reel, not only views.
- Transcribe the top 10 outliers to get their hook wording.
