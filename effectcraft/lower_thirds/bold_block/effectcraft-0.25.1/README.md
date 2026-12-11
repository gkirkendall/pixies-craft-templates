# Bold Block Lower Third

A solid dark block wipes in from the left, the heavy capital name slams up inside it, and an accent tag carrying the role in capitals pops up under the name. Before Duration the text fades and the block wipes away to the right.

5 seconds at 24 fps: the block wipes in 0.1–0.45 s, the name slams up 0.34–0.76 s, the tag pops up 0.5–0.95 s; it wipes away over the last 0.45 s. Two sizes: `16x9` (1920×1080) and `9x16` (1080×1920, placed clear of the phone's controls at the
bottom left). Both render as ProRes 4444 with alpha, to lay over a clip. The drawing fits the longer line; a line wider than Max
Width shrinks until it fits.

## Controls

| Control | What it does |
|---|---|
| Name | The first line. Default: `Alex Rivera`. |
| Role | Shown in capitals in the accent tag; leave empty for no tag. Default: `Wildlife Photographer`. |
| Name Font | Any installed font. Default: `Montserrat Black`. |
| Role Font | Any installed font. Default: `Space Mono Bold`. |
| Position | The block's bottom-left corner, in frame pixels (9x16: [60, 1640]). Default: `[120, 964]`. |
| Max Width | Widest it may be before a line shrinks, in % of the frame width (9x16: 80). Default: `60`. |
| Accent | The tag. Default: `#ffd23f`. |
| Block Colour | Its colour. Default: `#141518`. |
| Name Colour | Its colour. Default: `#ffffff`. |
| Tag Text Colour | Its colour. Default: `#141518`. |
| Duration | Length of the rendered clip in seconds; it wipes away over its last 0.45 s. Default: `5`. |

## Using it

```
python3 tools/render.py effectcraft/lower_thirds/bold_block --variant 16x9 --values effectcraft/lower_thirds/bold_block/effectcraft-0.25.1/examples/long.values.json --out lower_third.mov
```

Fonts: Montserrat, Space Mono, all under the SIL Open Font License, with copies in `fonts/`. No credit is needed in the video.

## Files

- `templates/`: the built templates. Rebuild them with `python3 effectcraft/lower_thirds/bold_block/effectcraft-0.25.1/build/build.py`.
- `examples/`: a values file with a long name and role.
- `tests/`: the test script (the lower thirds' shared checks, `tools/lttest.py`) and its result.
- `previews/`: the style sheet.

Look and motion after Hyperframes' lower-third examples (Apache-2.0), rebuilt from scratch for EffectCraft; no code or files copied.
One of seven lower thirds made together (PLAN.md, LT3), sharing `tools/ltbuild.py`.
