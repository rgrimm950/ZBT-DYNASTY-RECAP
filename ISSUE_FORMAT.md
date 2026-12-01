# ZBT Weekly issue format

One file per week: `issues/week-N.json`. The site computes all scores, lineups, awards, trades, wire moves, standings and next-week matchups from Sleeper data. The issue file holds only the writing.

```json
{
  "week": 13,
  "season": "2026",
  "status": "final",            // "final", or "partial" if games were still pending
  "edition": "Final",           // short label shown on the cover
  "headline": "…",              // 3-8 words
  "dek": "…",                   // one sentence
  "storyline": {                // THE LEAD: the league's big narrative arc, season + this week
    "title": "…",               // a sharp, confident headline for the arc
    "figures": [ { "value": "157.8", "label": "what the number means" } ],  // exactly 3 stat callouts
    "body": [ "…", "…", "…" ]   // 3 short paragraphs, ~60-90 words each, every claim backed by a number
  },
  "lede": "",                   // optional; leave empty when the storyline carries the opening
  "games": [ { "teams": [rosterA, rosterB], "title": "…", "body": "2-4 sentences" } ],  // every matchup, most interesting first
  "power_poll": [ { "team": rosterId, "note": "one sentence with a number" } ],  // all 12 teams, rank order (movement vs last issue is automatic)
  "trades_title": "…", "trades": "…",   // analysis of the week's trades (omit if none)
  "trade_grades": [ { "teams": [a, b], "grades": { "a": "A-", "b": "C" }, "note": "the verdict, 1-2 sentences" } ],  // one per trade, in time order; keys are roster ids as strings; grades A+ to F. When two teams traded more than once, list their grades in the order the trades happened
  "overreaction": { "take": "the hot take, as a quote", "verdict": "Overreaction | Mostly an overreaction | Not an overreaction", "body": "3-5 sentences settling it with numbers" },
  "wire": "…",                  // 1-3 sentences on waivers/FA
  "race": "…",                  // playoff race analysis, 3-5 sentences
  "lookahead": [ { "teams": [a, b], "note": "one sentence" } ],  // every next-week game, biggest first
  "closer": "…",                // one-line sign-off
  "text": "…"                   // the iMessage version (~2,000 chars, plain text)
}
```

Computed by the page (don't write these): scores, lineups, the week in numbers, trade cards, standings, playoff status and the title-odds model (5,000 simulations).

Roster ids: 1 The Ho Slapper, 2 Skatteboo's Army, 3 Lisan Al-Caleb, 4 The House Marv Built, 5 Pickles, 6 JmJms, 7 Grimm Reapers, 8 PUP/ IR, 9 Kwoda, 10 Kayekid, 11 Cmarsh02, 12 Nick Kerr (check league.json teams if names change).

Tone: an expert analyst desk. Official, precise and confident, with a little edge, never jokey. Lead with the storyline: the season arc, such as who is dominant, who is sliding, where the standings and the scoring disagree, and what the week changed. It should hook a reader in the first two sentences.

Rules: only public league data; never anything from gm-briefing.md, deadline-plan-2026.md or other private notes. Neutral toward every team, Grimm Reapers included. Detailed but concise: every claim backed by a number from the data, no invented injuries or news.

Publish (Claude artifact): `python3 -I refresh_data.py <dir>`, copy index.html into `<dir>`, read https://claude.ai/artifact/DFnUrYNLNm5jns2zTjrJMj, then publish index.html to that url with root `<dir>` and files = every data/*.json (league.json, issues.json, week-1..14.json). Don't pass capabilities.

Publish (own domain, once the GitHub repo exists): copy issues/week-N.json into the repo's issues/ folder and push to main. The repo's GitHub Action refreshes data, rebuilds index.html and the host redeploys. If page design changes, copy index.html here to page.html in the repo too.


## Season story (`saga`), every issue

The long-form, season-long narrative that sits right after the storyline. It retells the whole season so far as a story, updated every week, so a reader who missed weeks catches up. The page builds the charts itself: a week-by-week race chart (standings, points, or table), a points-for vs points-against chart, and a trades-per-week chart. Readers step through one chapter at a time; picking a chapter shades its "weeks" on the race chart and highlights its "teams" (roster ids, at most 4, the characters of that chapter) on both charts. Leave "weeks" out of the prologue.

```json
"saga": {
  "label": "The season so far",
  "title": "Sharp season-arc headline",
  "dek": "One sentence framing the chapters.",
  "chapters": [
    {"label": "Prologue · The first two years", "title": "...", "body": ["paragraph", "paragraph"]},
    {"label": "Chapter I · Weeks 1 to 4", "weeks": [1, 4], "teams": [9, 11, 5], "title": "...", "stat": {"value": "147.7", "label": "what the number means"}, "body": ["paragraph", "paragraph"]}
  ],
  "next": "One paragraph on what the remaining schedule decides."
}
```

Write 4 to 6 chapters of 2 paragraphs each: a prologue from league history, then stretches of weeks, with the newest week as the last chapter. Carry the same characters through the chapters (the leader, the chaser, the fallen contender, the climber, the defending champion). Every number comes from the data, and every team is covered neutrally. Re-tell earlier chapters each week, tightening them as the season grows, so the story stays about 800 to 1,000 words (2 short paragraphs per chapter). Let the charts carry the numbers.
