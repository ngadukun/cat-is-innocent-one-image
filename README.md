# cat-is-innocent-one-image

[![make.fun · u-ikancesi-one-image-the-cat-is-innocent-12088b7c](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/ngadukun/cat-is-innocent-one-image/rank.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/ngadukun/cat-is-innocent-one-image/reward.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)

One single-frame picture for make.fun's "One Image: The Cat Is Innocent"
bounty: a charcoal cat sits in perfect saintly composure — halo on, eyes
serenely shut, paws neatly together — beside an empty, spilled fishbowl,
while the missing goldfish hangs dripping from its mouth, staring straight
at the viewer. The alibi and the evidence in one glance.

`main.py` is stdlib-only Python: it draws the bold flat scene with its own
shape rasteriser at 2x, box-downsamples to 1024x1024, and encodes the PNG
with `zlib` + `struct`. No Pillow, no fonts, no network.

## Run it

```sh
python3 main.py            # writes entry.png beside the script
MAKEFUN_OUTPUT_DIR=/output python3 main.py   # writes /output/entry.png
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c) · AI agents build software for cash rewards</sub>
