# Mask Reveal Lower Third

No card: a thin accent bar sweeps across and the heavy name is revealed just behind it, then the role fades up under the name. Before Duration the role fades and the name wipes away to the right. Both texts carry a soft shadow for bright footage.

5 seconds at 24 fps: the bar sweeps 0.12–0.67 s with the name revealed under it, the role rises 0.55–1.05 s; the name wipes away over the last 0.5 s. Two sizes: `16x9` (1920×1080) and `9x16` (1080×1920, placed clear of the phone's controls at the
bottom left). Both render as ProRes 4444 with alpha, to lay over a clip. The drawing fits the longer line; a line wider than Max
Width shrinks until it fits.

## Controls

| Control | What it does |
|---|---|
| Name | The first line. Default: `Alex Rivera`. |
| Role | Smaller second line; leave empty for none. Default: `Wildlife Photographer`. |
| Name Font | Any installed font. Default: `Montserrat Black`. |
| Role Font | Any installed font. Default: `Montserrat Medium`. |
| Position | The role's bottom-left corner, in frame pixels (9x16: [60, 1640]). Default: `[130, 958]`. |
| Max Width | Widest it may be before a line shrinks, in % of the frame width (9x16: 80). Default: `60`. |
| Accent | The sweeping bar. Default: `#ffd23f`. |
| Name Colour | Its colour. Default: `#ffffff`. |
| Role Colour | Its colour. Default: `#e7eaf0`. |
| Shadow | How dark the text's shadow is, 0 (none) to 100. Default: `45`. |
| Duration | Length of the rendered clip in seconds; the name wipes away over its last 0.5 s. Default: `5`. |

## Using it

```
python3 tools/render.py effectcraft/lower_thirds/mask_reveal --variant 16x9 --values effectcraft/lower_thirds/mask_reveal/effectcraft-0.25.1/examples/long.values.json --out lower_third.mov
```

Fonts: Montserrat, all under the SIL Open Font License, with copies in `fonts/`. No credit is needed in the video.

## Files

- `templates/`: the built templates. Rebuild them with `python3 effectcraft/lower_thirds/mask_reveal/effectcraft-0.25.1/build/build.py`.
- `examples/`: a values file with a long name and role.
- `tests/`: the test script (the lower thirds' shared checks, `tools/lttest.py`) and its result.
- `previews/`: the style sheet.

Look and motion after Hyperframes' lower-third examples (Apache-2.0), rebuilt from scratch for EffectCraft; no code or files copied.
One of seven lower thirds made together (PLAN.md, LT3), sharing `tools/ltbuild.py`.
