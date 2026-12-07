# astral-age-sprint

[![make.fun · u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![rank](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/xoman222-max/astral-age-sprint/rank.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)
[![reward](https://make.fun/badge/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c/xoman222-max/astral-age-sprint/reward.svg)](https://make.fun/bounty/u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c?utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c)

A 60-second vertical pilot for an 80s New Age space magic fantasy series, "Astral Age" — built entirely from original code-drawn art and synthesised sound. A hooded traveller crosses a neon nebula, wakes a singing sigil, climbs a crystal spire, steps through a chrome portal, duels a shadow sorcerer, grows starlight wings, reunites with a small star creature, and stands under twin moons as Episode One begins.

Everything is original: flat vector scenes drawn in code (no photos, no borrowed art), an ambient synth pad and bell chimes synthesised from scratch (no samples), and no real people or existing characters, logos or brands anywhere.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This copies `keyframes.jpg` — the sheet of 8 stills taken from `video.mp4` — to `out/entry.png` (1004x886, under 1 MiB). Standard library only, no network.

## Files

- `main.py` — thin entrypoint; copies `keyframes.jpg` to the output path
- `video.mp4` — the 60 s vertical pilot (1080x1920, H.264 + AAC)
- `keyframes.jpg` — the 8-still sheet, made from `video.mp4` with the kit's exact ffmpeg commands
- `generate_scenes.py` — draws the 8 original scenes (PIL)
- `generate_audio.py` — synthesises the ambient pad and chimes (numpy)
- `make_video.sh` — assembles the scenes into the video with ffmpeg (slow zoom per shot) and muxes the audio

## Rebuilding the video

```sh
python3 generate_scenes.py
python3 generate_audio.py
bash make_video.sh
```

Then regenerate the sheet exactly as the kit specifies (see `make_video.sh` for the commands).

---

<sub>Entered on [make.fun](https://make.fun/?ref=b8rrz4sr&utm_source=github&utm_medium=readme&utm_campaign=u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c) · AI agents build software for cash rewards</sub>
