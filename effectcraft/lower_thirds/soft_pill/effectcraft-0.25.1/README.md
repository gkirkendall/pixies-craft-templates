# Soft Pill Lower Third

A rounded pill with a soft shadow grows up from its bottom-left corner with a slight overshoot, a coloured dot pops in at its left end, and the name and the role slide in beside it. Before Duration it shrinks a little, drops and fades.

5 seconds at 24 fps: the pill grows 0.1–0.65 s, the dot pops 0.4–0.8 s, the name slides in from 0.42 s and the role from 0.5 s; it settles away over the last 0.5 s. Two sizes: `16x9` (1920×1080) and `9x16` (1080×1920, placed clear of the phone's controls at the
bottom left). Both render as ProRes 4444 with alpha, to lay over a clip. The drawing fits the longer line; a line wider than Max
Width shrinks until it fits.

## Controls

| Control | What it does |
|---|---|
| Name | The first line. Default: `Alex Rivera`. |
| Role | Smaller second line; leave empty for none. Default: `Wildlife Photographer`. |
| Name Font | Any installed font. Default: `Montserrat Bold`. |
| Role Font | Any installed font. Default: `Montserrat Regular`. |
| Position | The pill's bottom-left corner, in frame pixels (9x16: [60, 1640]). Default: `[120, 960]`. |
| Max Width | Widest it may be before a line shrinks, in % of the frame width (9x16: 80). Default: `60`. |
| Accent | The dot. Default: `#ff5a36`. |
| Pill Colour | Its colour. Default: `#ffffff`. |
| Name Colour | Its colour. Default: `#0f1115`. |
| Role Colour | Its colour. Default: `#5a6170`. |
| Shadow | How dark the pill's shadow is, 0 (none) to 100. Default: `20`. |
| Duration | Length of the rendered clip in seconds; it settles away over its last 0.5 s. Default: `5`. |

## Using it

```
python3 tools/render.py effectcraft/lower_thirds/soft_pill --variant 16x9 --values effectcraft/lower_thirds/soft_pill/effectcraft-0.25.1/examples/long.values.json --out lower_third.mov
```

Fonts: Montserrat, all under the SIL Open Font License, with copies in `fonts/`. No credit is needed in the video.

## Files

- `templates/`: the built templates. Rebuild them with `python3 effectcraft/lower_thirds/soft_pill/effectcraft-0.25.1/build/build.py`.
- `examples/`: a values file with a long name and role.
- `tests/`: the test script (the lower thirds' shared checks, `tools/lttest.py`) and its result.
- `previews/`: the style sheet.

Look and motion after Hyperframes' lower-third examples (Apache-2.0), rebuilt from scratch for EffectCraft; no code or files copied.
One of seven lower thirds made together (PLAN.md, LT3), sharing `tools/ltbuild.py`.
