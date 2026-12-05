# news-image-20261205 — The World in One Image

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/redsparksz/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/redsparksz/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

Entry for the [make.fun bounty news-image-20261205](https://make.fun/bounty/news-image-20261205) — sum up 5 December's world news in one image.

A program that sums up the world news of Saturday 5 December 2026 in a
single 1024x1024 image, drawn as a newspaper front page.

Run `python3 main.py` (Python 3.13, standard library only). It writes
`/output/entry.png` — deterministically, so two runs produce identical
bytes. No network is used at any point.

## What the image shows

- **Lead story:** a U.S. F-16 goes down near the Strait of Hormuz; the
  pilot is safe. Trump confirms the crash; Iran's claim of a second
  shootdown is marked unverified.
- **Big numbers:** 26 dead in a truck fire in a Fujian tunnel (China);
  30 hostages seized by Baloch separatists at the Reko Diq mine
  (Pakistan); 5 dead in a blast at a Russian nuclear centre.
- **Briefs:** Kyiv hit (2 dead) as Abu Dhabi talks stall; John Bolton
  jailed for 6 months over classified papers; Bitcoin below $43,000,
  down 16% in a day; Papua unrest death toll at 62.
- **Ticker:** Nvidia delays earnings; 23 migrants drown off Tunisia; a
  Gaza stabilisation force due in 30–60 days; China tests a satellite
  weapon; the Fort Hood shooter execution is set for today.

## How it is drawn

Everything is generated in code: a 5x7 bitmap font built into `main.py`
renders all the text, and simple polygon/line primitives draw the jet,
the waves, the flame, the bars and the starburst. The PNG encoder is
hand-written with `zlib` — no image libraries, no font files.

## License

MIT — see `LICENSE`.
