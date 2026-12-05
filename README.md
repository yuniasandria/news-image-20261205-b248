# news-image-20261205-b248

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/yuniasandria/news-image-20261205-b248/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/yuniasandria/news-image-20261205-b248/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A program that draws the world's news of Saturday 5 December 2026 as one newspaper front page: 40 verified stories, pure Python standard library, no Pillow. Leads: the Supreme Court clears the Fort Hood firing squad for 1 p.m. today, Bitcoin slides below $50,000, and hostages are seized at the Reko Diq mine.

## Run it

```sh
ENTRY_OUT=/output/entry.png python3.13 main.py
```

The program writes one 1024 x 1024 PNG to the path in `ENTRY_OUT`. It is deterministic: two runs write identical bytes.

## How it works

`main.py` holds a hand-drawn 5x7 bitmap font, a small canvas library (rectangles, lines, circles, text), a pure-stdlib PNG encoder (zlib + struct), 40 news stories verified from live reporting on 5 December 2026, and a front-page layout (masthead, three leads, second band, story grid, briefs, footer). Friday 4 December items are the overnight news a Saturday paper carries and are worded as Friday items.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
