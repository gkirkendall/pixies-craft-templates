# Side Rule Lower Third

No card: a vertical accent bar draws itself downward, then a tall condensed capital name and a mono role slide in beside it, with a soft shadow for bright footage. Before Duration the role fades, the name lifts away and the bar retracts.

5 seconds at 24 fps: the bar draws 0.1–0.6 s, the name slides in from 0.26 s and the role from 0.38 s; everything leaves over the last 0.55 s. Two sizes: `16x9` (1920×1080) and `9x16` (1080×1920, placed clear of the phone's controls at the
bottom left). Both render as ProRes 4444 with alpha, to lay over a clip. The drawing fits the longer line; a line wider than Max
Width shrinks until it fits.

## Controls

| Control | What it does |
|---|---|
| Name | The first line. Default: `Alex Rivera`. |
| Role | Smaller second line; leave empty for none. Default: `Wildlife Photographer`. |
| Name Font | Any installed font. Default: `League Gothic Regular`. |
| Role Font | Any installed font. Default: `Space Mono Regular`. |
| Position | The bar's bottom-left corner, in frame pixels (9x16: [60, 1640]). Default: `[130, 960]`. |
| Max Width | Widest it may be before a line shrinks, in % of the frame width (9x16: 80). Default: `60`. |
| Accent | The bar. Default: `#46e5b7`. |
| Name Colour | Its colour. Default: `#ffffff`. |
| Role Colour | Its colour. Default: `#e7eaf0`. |
| Shadow | How dark the text's shadow is, 0 (none) to 100. Default: `50`. |
| Duration | Length of the rendered clip in seconds; it leaves over its last 0.55 s. Default: `5`. |

## Using it

```
python3 tools/render.py effectcraft/lower_thirds/side_rule --variant 16x9 --values effectcraft/lower_thirds/side_rule/effectcraft-0.25.1/examples/long.values.json --out lower_third.mov
```

Fonts: Montserrat, Space Mono, League Gothic, all under the SIL Open Font License, with copies in `fonts/`. No credit is needed in the video.

## Files

- `templates/`: the built templates. Rebuild them with `python3 effectcraft/lower_thirds/side_rule/effectcraft-0.25.1/build/build.py`.
- `examples/`: a values file with a long name and role.
- `tests/`: the test script (the lower thirds' shared checks, `tools/lttest.py`) and its result.
- `previews/`: the style sheet.

Look and motion after Hyperframes' lower-third examples (Apache-2.0), rebuilt from scratch for EffectCraft; no code or files copied.
One of seven lower thirds made together (PLAN.md, LT3), sharing `tools/ltbuild.py`.
