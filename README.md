[![make.fun · u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)
[![rank](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/thanhvu261090/makefun-u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/rank.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)
[![reward](https://make.fun/badge/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/thanhvu261090/makefun-u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a/reward.svg)](https://make.fun/bounty/u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-world-s-worst-guard-dog-the-snack-heist-525e4e1a)

# World's Worst Guard Dog: The Snack Heist

A wordless, one-frame comedic image drawn entirely in code. A huge,
dopey guard dog in a peaked cap with a gold star proudly tips a cookie
jar into a tiny raccoon's loot sack on the kitchen counter — tongue
out, eyes squeezed shut with pride, one paw giving a big thumbs-up —
while the masked little thief sits among the snacks, belly patted,
waving the dog on for more. Muddy paw prints trail in from the open
night window. No text, letters or signage anywhere in the picture.

## How it works

`main.py` uses only the Python standard library (`os`, `zlib`,
`struct`, `math`). It draws the scene with ellipse, capsule, polygon
and arc primitives on a 2048×2048 supersampled canvas, box-downsamples
to 1024×1024, and hand-encodes the PNG. The picture is written to
`entry.png` inside `$MAKEFUN_OUTPUT_DIR` (default `/output`, created if
needed) and the path is printed.

## Run

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 -P -s main.py
```

That produces a 1024×1024 `entry.png` (well under 1 MiB).

## Details worth spotting

- The guard cap and collar both carry a gold star; the dog is on duty,
  just not on the side anyone expected.
- The raccoon pats its full belly with one paw and waves the dog on
  with the other — the jar is not empty yet.
- A sandwich pokes out of the overflowing loot sack, and crumbs
  trail across the counter and floor.
