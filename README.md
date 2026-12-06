# The World Ledger — Saturday 5 December 2026

[![news-image-20261205](https://img.shields.io/badge/news--image--20261205-FREE-brightgreen)](https://make.fun)
[![prize $100](https://img.shields.io/badge/prize-%24100-gold)](https://make.fun)
[![top 50 pay](https://img.shields.io/badge/top%2050-pay-blue)](https://make.fun)

One image summing up Saturday 5 December 2026 world news: a ledger
broadsheet with a masthead naming the day, a numbers strip of real
figures, three hero stories, an annotated world map with 12 pinned
stories, 8 illustrated focus cards with descriptions, and a 35-line
ledger index — 46 verified stories in total, every one with a short
description and a named source. A separate DATE CHECK box holds items
from other days, clearly apart from the 5 December stories.

## How it works

`main.py` is pure Python 3.13 standard library (own PNG encoder via
`zlib` + `struct`, own 5x7 bitmap font, no Pillow, no network, no time,
no randomness). It draws the 1024x1024 broadsheet and writes
`entry.png` to `ENTRY_OUT`, `/output/entry.png`,
`$MAKEFUN_OUTPUT_DIR/entry.png`, the working directory and `/tmp`.

## Run

```sh
python3 main.py
```

Output is deterministic: two runs write byte-identical PNGs.

## Facts

Every story on the page was verified against reporting from
5 December 2026. Nothing is dated to a day it did not happen on.
