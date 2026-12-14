# Viral-claims analysis

Before choosing clips, list everything the focus person **claims**. Score each claim's viral potential and flag the risky ones. Clips are then cut around the strongest claims.

## What counts as a claim
Anything the focus person asserts that a viewer could agree with, argue with, save or share:

| `type` | Examples |
|---|---|
| `hot take` | A strong opinion against the grain: "the man always pays", "don't bring the lady-boss attitude on a date" |
| `advice` | A rule or how-to: "go for the woman who gives you a hard time", "compartmentalize: 8 to 5 lady boss, after 5 baby girl" |
| `story` | A personal moment with emotion: the PICC talk with no hug waiting, taking off the wedding ring |
| `science` | Research or an expert cited: "love peaks for up to 18 months, then you return to baseline" |
| `stat` | A number: "we reject 80% of applications", "99% of women want a man who earns the same or more" |
| `myth-buster` | Debunks a common belief: "'you complete me' is a fallacy" |
| `confession` | Admits something unexpected or vulnerable: "I teach love, but my own marriage ended" |
| `credential` | Who they are or what they've done: "first professional matchmakers in the Philippines", "100 matches" |

**What isn't a claim:**
- Host questions.
- Small talk.
- Sponsor reads (e.g. product ads in the episode).
- Anything said by someone other than the focus person. The host's own stories are not claims, even good ones.

## Scoring (0–10 each)
| Key | Meaning | 9–10 looks like |
|---|---|---|
| `hook` | Would the first line stop a scroll? | Opens on a surprising, concrete line ("I was teaching 500 people how to make someone fall in love… while my husband was falling out of love with me") |
| `emotion` | Does it make you feel something (tears, laughter, outrage, awe)? | Voice breaks, tears, a raw admission |
| `controversy` | Will people argue in the comments? | Splits the audience along gender, money or culture lines |
| `relatability` | Will viewers see themselves in it? | Long-distance relationships, breakups, dating rules everyone has heard |
| `shareability` | Would someone send it to a friend or save it? | A quotable rule, a "tag someone who…" line |

`build_page.py` computes the **viral score (0–100)** from these five:
`10 × (0.25·hook + 0.25·emotion + 0.20·controversy + 0.15·relatability + 0.15·shareability)`

**Rules for scoring**
- Score what is actually on camera. A great idea said badly, with lots of filler or mumbling, gets a lower `hook`.
- Use the camera map: if the focus person is on camera less than ~50% of the time during the claim, lower `hook` by 2.
- Be honest about `controversy`. High controversy drives reach, but it also raises the risk.

## Risk flags (`risk` list)
Add a short flag whenever any of these applies. A flag doesn't remove a claim; it tells the user to decide.

- `verify: …`: a stat, research finding, expert or "first/only" claim that should be checked before posting. Say exactly what to check, e.g. "verify: 'love maps' is usually credited to John Money, not Helen Fisher".
- `generalization: …`: a sweeping statement about a nationality, gender or group, e.g. "Filipinas who chase you want a visa".
- `named person: …`: names a real person or client.
- `sensitive: …`: health, grief, divorce, money troubles or other private matters. Note whose privacy is involved.
- `out of context: …`: the clip could mislead without what came before or after.

## claims.json
Write `W/claims.json`:
```json
{"title": "Ep 44 - Coach Vee", "focus": "Coach Vee",
 "claims": [
  {"id": "k1", "start": 2887.3, "end": 2941.0, "type": "confession",
   "claim": "She taught 500 people how to make someone fall in love while her own husband was falling out of love with her.",
   "quote": "I was teaching people how to make somebody fall in love with me while I think my husband was falling out of love with me.",
   "scores": {"hook": 10, "emotion": 10, "controversy": 2, "relatability": 7, "shareability": 9},
   "risk": ["sensitive: her divorce; she shared it on the show"],
   "hook_text": "Love coach siya sa 500 tao... habang nawawala ang asawa niya",
   "title": "She teaches love. Her own marriage was ending."}
 ]}
```
**Field rules**
- `start`/`end` should cover the claim plus enough set-up to stand on its own: 20–60 s, padded ~0.3 s.
- `quote` is the key line, cleaned up but faithful. Never put words in their mouth.
- `claim` is a one-line neutral paraphrase.
- `hook_text` is the on-screen headline: at most 2 short lines, in the video's language.
- `title` is a suggested post title.
- Aim for **15–40 claims per hour** of video. Merge repeats of the same point into one claim, keeping the best-delivered version.

## From claims to candidates
1. Sort by viral score.
2. Take the top claims until you have the requested number of candidates.
   - Skip any that overlap an already chosen window by more than half.
   - Keep a mix: at least one `story`/`confession`, one `hot take`/`advice`, and one lighter moment if there is one.
3. Write each candidate into `candidates.json` with `"claim": "<id>"`. The project page then shows its type, viral score, score breakdown and risk flags.
4. Refresh the project page (`build_page.py`). The **② Viral Picks** tab then lists every claim, including the ones that didn't make the cut. The user can preview any claim and add it as a clip with one click.

## In the handoff
Add a short **viral report**:
- The top 5 claims, with score and why.
- Every claim flagged `verify` or `generalization` that ended up in a chosen clip, with what to check before posting.
