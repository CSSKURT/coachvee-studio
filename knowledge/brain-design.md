# Coach Vee Brain: the central memory

One place that holds everything worth knowing about Coach Vee, her content and what works, so that every agent (content, marketing, sales, email, chatbots) reads the same truth.

## The decision: Google Drive + Google Sheets first, with a "Brain Pack" for everything else

| Option | Why / why not |
|---|---|
| **Google Sheets + Docs in one Drive folder (chosen)** | The team already works in Google; people can read and fix it on a phone; Claude (any account) connects through the Google connectors; Gemini and ChatGPT can read Google Drive; Supermetrics can write metrics straight into Sheets. Free. |
| **Brain Pack file (chosen, as the bridge)** | One Markdown file, regenerated from the Sheet every week. Any bot that can't connect to Google (Grok, a website chatbot, a custom GPT) gets it as uploaded knowledge or in its instructions. Works with every AI tool. |
| A database with an API (Supabase, Airtable) | Better once many automated agents write to it, or a sales bot needs instant look-ups. More setup and upkeep. **Phase 2**, only when the Sheet becomes the bottleneck. The Sheet's tab layout below maps one-to-one onto database tables, so moving later is easy. |
| Only Claude's own memory | Can't be shared with other agents or people. Not enough on its own. |

## Drive folder layout

```
Coach Vee Brain/                    (shared with the team; owner: the MM Manila Google account)
├── Coach Vee Brain (Google Sheet)  ← the master memory, tabs below
├── Brand Bible (Google Doc)        ← voice, values, story, do's and don'ts, in prose
├── Style References/               ← reference videos and screenshots Kurt uploads (see style-library/)
├── Reports/                        ← weekly learning reports
└── Exports/
    └── coach-vee-brain-pack.md     ← regenerated weekly for bots without Google access
```

## The Sheet's tabs

Every tab starts with a header row. Every row that states a fact has a **Source** column and a **Last checked** date. Rows are added, not overwritten: mark old rows `retired` instead of deleting them.

| Tab | One row per | Key columns |
|---|---|---|
| **README** | — | What the Brain is, the rules for agents (below), who owns each tab, the last update |
| **Profile** | fact | Key, Value, Source, Last checked (handles, audience size, bio, team, website) |
| **Offers** | offer | Offer, Link, Who it's for, Topics that lead to it, Approved CTA lines, Status |
| **Voice & Rules** | rule or phrase | Type (signature phrase / do / don't / sensitive topic / banned claim), Text, Example, Source |
| **Content Library** | posted reel or post | Post ID, URL, Platform, Posted date, Hook, Topic, Offer it leads to, Format (talking head / podcast clip / interview / vlog / trend), Source video, Length (s), Effects, Style preset, Made by (engine / manual), Caption |
| **Performance** | reel × snapshot | Post ID, Pulled on, Days since posting, Plays/views, Reach, Likes, Comments, Shares, Saves, Follows, Avg watch time, then calculated: Shares per 1,000 reach, Saves per 1,000 reach, Score vs median |
| **Learnings** | lesson | Lesson, Evidence (Post IDs), Metric, Size of effect, Confidence (low / medium / high), Status (testing / confirmed / retired), First seen, Last checked |
| **Trends** | trend spotted | Spotted on, Platform, Account, URL, Format in one line, Why it works, Fit for Coach Vee (1–5), Our angle, Risk, Director decision (yes / no / later), Status |
| **Ideas & Scripts** | idea | Idea ID, From (trend / podcast claim / learning / event), Hook, Script draft, Writer, Status, Linked Post ID |
| **Source Library** | claim in a long video | Source (podcast / interview / vlog), Title, URL or file, Timestamp, Claim, Score /50, Risk flag, Used in (Post ID) |
| **Style Presets** | preset | Preset name, Reference IDs, Caption font/colour/position, Pace (cuts per 10 s), Effects allowed, Colour look, Music/audio rule, Approved by Kurt (yes/no) |
| **Style References** | uploaded reference | Ref ID, File link, Creator (credit), What to borrow, What NOT to copy, Analysed on |
| **QC Log** | finished video | Video, Date, Checks passed, Issues found, Fixed?, Approved by |
| **Changelog** | change to the Brain | Date, Agent or person, Tab, What changed |

Speed benchmarks stay in the existing "Shorts Engine Benchmark Log" Sheet; link to it from README instead of copying it.

## Rules for any agent that reads the Brain (copy these into the README tab)

1. The Brain is the source of truth about Coach Vee. When it disagrees with what you remember, the Brain wins. Tell the team if you think it's wrong.
2. Read only what you need: Profile, Offers and Voice & Rules for any writing; Learnings for content decisions.
3. **Only rows with Status = confirmed are facts.** "Testing" lessons are hypotheses.
4. Never put client names, client messages, phone numbers or other personal data in the Brain.
5. Writing: only the Content Operator (the Claude Code project) and the team write to the Brain. Other agents read only, unless the team gives them a tab of their own.
6. Every write gets a Changelog row.

## How each kind of agent connects

| Agent | How it reads the Brain |
|---|---|
| Claude Code (this project, any account) | Google Drive + Google Sheets connectors; a local copy in `brain-cache/` for speed |
| Claude chat or Claude Projects (other accounts) | The Google Drive connector, or the Brain Pack added as project knowledge |
| ChatGPT / custom GPTs | Google Drive connection where available, otherwise the Brain Pack as uploaded knowledge |
| Gemini | Google Drive directly |
| Grok, website chatbot, email-reply bot, other tools | The weekly Brain Pack in their knowledge or instructions |
| Later, automated agents | Phase 2 database API (only when needed) |

Check each tool's current connector options when you set it up. They change often.

## The Brain Pack

A single Markdown file (`Exports/coach-vee-brain-pack.md`, also saved in this project's `brain-cache/`), regenerated every Monday after the analytics review. It contains Profile, Offers, Voice & Rules, confirmed Learnings, top 20 reels by score, and the current approved style presets, with the date at the top. Keep it under about 15,000 words so any bot can take it in.

## How the Brain learns (the loop)

1. **Pull:** every Monday, metrics for every reel posted in the last 90 days go into Performance (one new snapshot per reel; reels 7+ days old count as settled).
2. **Tag:** every new reel gets its features filled in Content Library (hook type, topic, format, length, effects, style).
3. **Compare:** score each reel against the median of its own platform and period, mainly on **shares per 1,000 reach** and **saves per 1,000 reach** (they show people valued it, not just saw it), plus average watch time and follows.
4. **Learn:** when a feature keeps showing up in the top reels and not the bottom ones, write a Learning as "testing". After it holds for at least 3 more reels, mark it "confirmed".
5. **Use:** the Content Operator reads confirmed Learnings when choosing claims, hooks and formats; new reels test the "testing" ones on purpose.
6. **Report:** a short Monday report (results first) for the team.

This isn't model training in the technical sense. The AI doesn't change; the Brain's evidence does. That's more transparent: anyone can see why the system believes what it believes.
