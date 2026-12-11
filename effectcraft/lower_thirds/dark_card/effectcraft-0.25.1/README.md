# Dark Card Lower Third

A charcoal card with rounded corners and a deep shadow slides up and fades in; the name rises, an accent underline draws itself under it, and the role fades in. Before Duration the card slides down and fades.

5 seconds at 24 fps: the card slides up 0.1–0.6 s, the name rises from 0.26 s, the underline draws 0.42–0.92 s, the role fades in from 0.56 s; it slides down and fades over the last 0.5 s. Two sizes: `16x9` (1920×1080) and `9x16` (1080×1920, placed clear of the phone's controls at the
bottom left). Both render as ProRes 4444 with alpha, to lay over a clip. The drawing fits the longer line; a line wider than Max
Width shrinks until it fits.

## Controls

| Control | What it does |
|---|---|
| Name | The first line. Default: `Alex Rivera`. |
| Role | Smaller second line; leave empty for none. Default: `Wildlife Photographer`. |
| Name Font | Any installed font. Default: `Montserrat Bold`. |
| Role Font | Any installed font. Default: `Montserrat Regular`. |
| Position | The card's bottom-left corner, in frame pixels (9x16: [60, 1640]). Default: `[120, 970]`. |
| Max Width | Widest it may be before a line shrinks, in % of the frame width (9x16: 75). Default: `60`. |
| Accent | The underline. Default: `#f5b942`. |
| Card Colour | Its colour. Default: `#16181d`. |
| Name Colour | Its colour. Default: `#ffffff`. |
| Role Colour | Its colour. Default: `#aeb6c2`. |
| Shadow | How dark the card's shadow is, 0 (none) to 100. Default: `40`. |
| Duration | Length of the rendered clip in seconds; it slides down and fades over its last 0.5 s. Default: `5`. |

## Using it

```
python3 tools/render.py effectcraft/lower_thirds/dark_card --variant 16x9 --values effectcraft/lower_thirds/dark_card/effectcraft-0.25.1/examples/long.values.json --out lower_third.mov
```

Fonts: Montserrat, all under the SIL Open Font License, with copies in `fonts/`. No credit is needed in the video.

## Files

- `templates/`: the built templates. Rebuild them with `python3 effectcraft/lower_thirds/dark_card/effectcraft-0.25.1/build/build.py`.
- `examples/`: a values file with a long name and role.
- `tests/`: the test script (the lower thirds' shared checks, `tools/lttest.py`) and its result.
- `previews/`: the style sheet.

Look and motion after Hyperframes' lower-third examples (Apache-2.0), rebuilt from scratch for EffectCraft; no code or files copied.
One of seven lower thirds made together (PLAN.md, LT3), sharing `tools/ltbuild.py`.
