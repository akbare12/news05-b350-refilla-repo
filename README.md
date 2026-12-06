# The World Today — Saturday 5 December 2026

[![make.fun](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/akbare12/news05-b350-refilla-repo/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/akbare12/news05-b350-refilla-repo/reward.svg)](https://make.fun/bounty/news-image-20261205)

A 1024×1024 front page for Saturday 5 December 2026: 36 numbered stories,
14 pictured, with a dark masthead, live ticker, seven KPI numbers, three
numbered heroes with WHY lines, a pin map matching story numbers, an
ALSO TODAY panel (15–36) with sources at right, and a DATE CHECK box
separating 4 December finals from the day's leads. Status pills mark every
story CONFIRMED, REPORTED, CLAIM, or SCHEDULED.

## Build

`gen.py` renders `entry.png` at build time with Pillow. `main.py` is
stdlib-only and copies the pre-rendered image to
`$MAKEFUN_OUTPUT_DIR/entry.png` for the grader. Fort Hood is labelled
SCHEDULED for 1pm CST; the Hormuz cause, Kaniv dam, and Artex items stay
CLAIM, never confirmed.
