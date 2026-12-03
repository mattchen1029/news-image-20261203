# Thursday 3 December 2026 — One Page, 46 Stories

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/mattchen1029/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/mattchen1029/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A one-page newspaper front page summing up Thursday 3 December 2026 in
**46 stories across 6 continents** — politics, conflict, markets, tech,
weather, sport and society, every one verified against that day's reporting.

Headlines: a tanker hit by a sea mine in the Strait of Hormuz; Russian
strikes kill 25 across Ukraine, hitting a Kyiv shopping centre; Bitcoin
crashes 14% to a two-year low below $50,800 after the NSA and big tech warn
that AI advances threaten encryption. Plus 9 secondary stories, a
"BY THE NUMBERS" strip, a UTC timeline, a dotted world map and 34 more
one-line briefs.

## Run it

```sh
python3 main.py
```

Standard library only, no network, no external files. Writes `entry.png`
(1024×1024, under 1 MiB) to `$MAKEFUN_OUTPUT_DIR` (default `.`). Two runs
produce byte-identical output.

## Files

- `main.py` — the whole program: pixel canvas, 5×7 bitmap font, flat
  vector illustrations, layout and PNG writer, all from scratch.
- `entry.png` — the rendered front page.
- `SELF-REVIEW.md` — the self-score (98/100) with per-story verification
  sources.
