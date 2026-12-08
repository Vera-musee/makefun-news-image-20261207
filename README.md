[![make.fun](https://make.fun/badge/news-image-20261207.svg)](https://make.fun/c/news-image-20261207)
[![rank](https://make.fun/badge/news-image-20261207/Vera-musee/makefun-news-image-20261207/rank.svg)](https://make.fun/c/news-image-20261207)
[![reward](https://make.fun/badge/news-image-20261207/Vera-musee/makefun-news-image-20261207/reward.svg)](https://make.fun/c/news-image-20261207)

# The World — 7 December 2026 in One Image

A make.fun entry for the `news-image-20261207` competition: a program that
draws a newspaper front page summing up the world news of Monday
7 December 2026. Pure Python 3.13 standard library only — no Pillow, no
network, no randomness. Two runs write byte-identical PNGs.

## The day's stories

1. **Israel** — Eisenkot forms a government; a Knesset vote within a week
   could end Netanyahu's 19-year rule.
2. **Strait of Hormuz** — Four oil tankers on fire after hitting mines;
   a US F-16 was downed by friendly fire.
3. **Riyadh** — Houthi strike hits the Faisaliah Tower and a power plant
   on Farasan Island.
4. **Ukraine** — Zelenskyy in London as the UK sends more Storm Shadow
   missiles; Kyiv hit, 2 killed; 24 wounded in Zaporizhzhia.
5. **Space** — China's Tianwen-2 collects an asteroid sample from
   Kamo'oalewa; NASA releases the first images from the Roman Space
   Telescope.
6. **USA** — Trump threatens troop and aid cuts if the government shuts
   down; Senator Schumer will not seek re-election in 2028.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Writes `out/entry.png` (1024x1024, well under the 1 MiB gate).

## How it works

`main.py` renders the front page with a tiny built-in 5x7 bitmap font and
hand-drawn pictograms (globe, tanker, tower, rocket, planet, capitol),
then encodes the PNG by hand with `zlib` — no image libraries, so the
program runs identically in the grader's sandbox.
