# Kicker Name Lower Third

No card: a small accent tag carrying the role in capitals drops in, the heavy capital name slams up under it with an overshoot, and an accent line draws itself under the name. Before Duration the line retracts, the name lifts away and the tag rises out.

5 seconds at 24 fps: the tag drops 0.1–0.52 s, the name slams up 0.32–0.77 s, the line draws 0.5–1.0 s; everything leaves over the last 0.55 s. Two sizes: `16x9` (1920×1080) and `9x16` (1080×1920, placed clear of the phone's controls at the
bottom left). Both render as ProRes 4444 with alpha, to lay over a clip. The drawing fits the longer line; a line wider than Max
Width shrinks until it fits.

## Controls

| Control | What it does |
|---|---|
| Name | The first line. Default: `Alex Rivera`. |
| Role | Shown in capitals in the accent tag above the name; leave empty for no tag. Default: `Featured Artist`. |
| Name Font | Any installed font. Default: `Montserrat Black`. |
| Role Font | Any installed font. Default: `Space Mono Bold`. |
| Position | The line's bottom-left corner, in frame pixels (9x16: [60, 1640]). Default: `[130, 958]`. |
| Max Width | Widest it may be before a line shrinks, in % of the frame width (9x16: 80). Default: `60`. |
| Accent | The tag and the line. Default: `#46e5b7`. |
| Name Colour | Its colour. Default: `#ffffff`. |
| Tag Text Colour | Its colour. Default: `#141518`. |
| Shadow | How dark the name's shadow is, 0 (none) to 100. Default: `50`. |
| Duration | Length of the rendered clip in seconds; it leaves over its last 0.55 s. Default: `5`. |

## Using it

```
python3 tools/render.py effectcraft/lower_thirds/kicker_name --variant 16x9 --values effectcraft/lower_thirds/kicker_name/effectcraft-0.25.1/examples/long.values.json --out lower_third.mov
```

Fonts: Montserrat, Space Mono, all under the SIL Open Font License, with copies in `fonts/`. No credit is needed in the video.

## Files

- `templates/`: the built templates. Rebuild them with `python3 effectcraft/lower_thirds/kicker_name/effectcraft-0.25.1/build/build.py`.
- `examples/`: a values file with a long name and role.
- `tests/`: the test script (the lower thirds' shared checks, `tools/lttest.py`) and its result.
- `previews/`: the style sheet.

Look and motion after Hyperframes' lower-third examples (Apache-2.0), rebuilt from scratch for EffectCraft; no code or files copied.
One of seven lower thirds made together (PLAN.md, LT3), sharing `tools/ltbuild.py`.
