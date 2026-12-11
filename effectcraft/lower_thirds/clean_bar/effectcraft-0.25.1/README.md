# Clean Bar Lower Third

A white card with a coloured tab on its left edge wipes open from the left; the name and the role rise into it. Before Duration it slides down and fades.

5 seconds at 24 fps: the card wipes open 0.1–0.65 s, the tab grows down 0.28–0.73 s, the name rises from 0.45 s and the role from 0.55 s; it slides down and fades over the last 0.5 s. Two sizes: `16x9` (1920×1080) and `9x16` (1080×1920, placed clear of the phone's controls at the
bottom left). Both render as ProRes 4444 with alpha, to lay over a clip. The drawing fits the longer line; a line wider than Max
Width shrinks until it fits.

## Controls

| Control | What it does |
|---|---|
| Name | The first line. Default: `Alex Rivera`. |
| Role | Smaller second line; leave empty for none (the card closes up). Default: `Wildlife Photographer`. |
| Name Font | Any installed font. Default: `Montserrat Bold`. |
| Role Font | Any installed font. Default: `Montserrat Regular`. |
| Position | The card's bottom-left corner, in frame pixels (9x16: [60, 1640]). Default: `[120, 970]`. |
| Max Width | Widest the card may be before a line shrinks, in % of the frame width (9x16: 75). Default: `60`. |
| Accent | The tab on the card's left edge. Default: `#ff5a36`. |
| Card Colour | Its colour. Default: `#ffffff`. |
| Name Colour | Its colour. Default: `#0f1115`. |
| Role Colour | Its colour. Default: `#5a6170`. |
| Shadow | How dark the card's soft shadow is, 0 (none) to 100. Default: `18`. |
| Duration | Length of the rendered clip in seconds; it drops and fades over its last 0.5 s. Default: `5`. |

## Using it

```
python3 tools/render.py effectcraft/lower_thirds/clean_bar --variant 16x9 --values effectcraft/lower_thirds/clean_bar/effectcraft-0.25.1/examples/long.values.json --out lower_third.mov
```

Fonts: Montserrat, all under the SIL Open Font License, with copies in `fonts/`. No credit is needed in the video.

## Files

- `templates/`: the built templates. Rebuild them with `python3 effectcraft/lower_thirds/clean_bar/effectcraft-0.25.1/build/build.py`.
- `examples/`: a values file with a long name and role.
- `tests/`: the test script (the lower thirds' shared checks, `tools/lttest.py`) and its result.
- `previews/`: the style sheet.

Look and motion after Hyperframes' lower-third examples (Apache-2.0), rebuilt from scratch for EffectCraft; no code or files copied.
One of seven lower thirds made together (PLAN.md, LT3), sharing `tools/ltbuild.py`.
