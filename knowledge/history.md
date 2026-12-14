# History: what was done before this project (Dec 8–13, 2026)

This is the memory of the first Claude chat (an earlier Claude account), written for the chat that takes over.

## Timeline
| When | What happened |
|---|---|
| Dec 8–9 | The SAH team kit ("YouTube to Shorts - Team Kit") arrived with the youtube-to-shorts skill. |
| Dec 10 | Installed the engine on Kurt's Windows PC at `S:\yt-shorts`, with Windows fixes. First speed test on the 84-min Saw Whut episode (session S1). Boss report made: `Boss Report\Stage 1 Speed Test - Report.png`. |
| Dec 10–11 night | Built the benchmark system: SQLite database, a Google Sheet with a live dashboard and charts, and a local dashboard. |
| Dec 11, 02:10–06:16 | Overnight batch (session S2): 5 more videos, stability, the graphics-chip encoder, Whisper tweaks, and the captions-vs-Whisper test on Kurt's 3 podcasts. 75 jobs, 0 failures. |
| Dec 11 | Claude analysed the 3 podcasts and made 3 Shorts with effects, each checked frame by frame. |
| Dec 11–12 | Documents: a complete record, a recap, a beginner's guide, a 12-slide deck for Sir Tony, a WhatsApp update with result images, and a progress report that AI assistants can read. |
| Dec 12 | Kurt sent the progress update to Sir Tony and Sir Mark (WhatsApp, plus a PDF on Google Drive). |
| Dec 13 | The boss shifted focus to **video quality and learning what works**. This project was created to carry on. |

## Key results
| Measure | Before (Dec 10) | Now (Dec 11) | Result |
|---|---|---|---|
| Podcast in → first finished Short (PC time) | about 63 min | 6.7–8.2 min | about 8× faster |
| PC time to prepare 1 hour of video | 41 min | 2.8–3.9 min | about 10× faster |
| Claude finding the best moments | 2.7 min | 42–51 s | about 3× faster |
| Overnight reliability | not tested | 75 of 75 jobs | 0 failures |

How: YouTube's own captions instead of Whisper transcription (the main reason), Whisper on 6 threads for videos without captions, and a contact-sheet check after every render. Tested and rejected: two Whisper settings (10% and 44% slower). Tested and promising: the graphics-chip encoder (about 9% faster; quality not yet compared). We never tested why Claude's analysis got faster.

## The 3 Shorts made (in `S:\yt-shorts\projects\<podcast>\Shorts - <podcast>\`)
| Short | Podcast | Hook | Effects | Length |
|---|---|---|---|---|
| Short 1 | Bare It All | "Mas nililigawan daw ang average-looking" | snap zoom, glass card ("Emotional availability is rare.") | 27.2 s |
| Short 2 | Talk Sheets | "Kuripot siya sa'yo? Baka sa iba siya giver" | snap zoom, checklist (Let you lead / Follow you / Listen to you / Never insult you) | 25.8 s |
| Short 3 | Almost Honest | "Ayaw mong magselos? Pumili ka ng hindi catch" | snap zoom, frame break on "not a catch" | 28.1 s |

Only 1 Short per podcast was made (3 in total). Each podcast has 5–7 more scored claims ready for Shorts.

## Documents and where they are
| Document | Where |
|---|---|
| Complete record of the Dec 10–11 work | https://claude.ai/artifact/1ve8nmeNCtKfqe9oFxAqj1 |
| Recap for reporting | https://claude.ai/artifact/3FGYVpdw2LP66fMvyZ6LHP |
| Beginner's guide | https://claude.ai/artifact/VmAiQvtaNLDaZPAt4xZUx5 |
| Deck for Sir Tony (12 slides, with speaking notes) | https://claude.ai/artifact/WcqC323QdgM1DmHxcX32LX |
| Progress report (results first, AI-readable) | https://claude.ai/artifact/5At9PNbpe57Yg3ASZDFaCZ, plus `WhatsApp report\Shorts engine progress report.md` |
| WhatsApp result images | `C:\Users\User\Documents\AI Editing Engine - SAH\WhatsApp report\` |
| Resume notes from the overnight session | `C:\Users\User\Documents\AI Editing Engine - SAH\RESUME - Dec 11 night.md` |
| Vision deck (Kurt's PDF) | `D:\Kurt\Downloads\The AI A-Tier Content Team — Systematizing Coach Vee's Content Pipeline.pdf` |

The claude.ai links belong to the first Claude account. If the new account can't open them, the local Markdown copies and the benchmark Sheet hold the same numbers.

## Decisions and preferences learned
- Reports to the bosses: results first, as before → now; **no goals, targets or deadlines**; "work in progress".
- The deck for Sir Tony still mentions the January goal and the pilot dates. Don't reuse those slides without removing them.
- Permission from the partner shows is not a blocker; the team already posts reels from them.
- Kurt wants every test recorded so any AI or manager can check the numbers. Never hand-type numbers into the Sheet.
- Kurt's daily task tracker uses rows with a Task and a short Details column. Give him tracker-ready lines when he asks.
- Kurt has used skills from another AI editor of his own; ask him about them when they're relevant.

## Open items carried over
- Fix the `&gt;&gt;` speaker marker in caption transcripts.
- Set Whisper's language automatically.
- Compare the graphics-chip encoder's picture quality.
- Speed up the camera map (now the slowest PC step, about 4–6 min per podcast).
- Measure the team's time per Short (old way: about 47.5 people-minutes per reel, estimated by Kurt).
- Delete the leftover `D:\yt-shorts` folder from the first install attempt (Kurt, by hand).
