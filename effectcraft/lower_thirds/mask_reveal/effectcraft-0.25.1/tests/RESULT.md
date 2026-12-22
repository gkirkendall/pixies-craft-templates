# Mask Reveal Lower Third: test result (2026-12-11)

Run: `python3 effectcraft/lower_thirds/mask_reveal/effectcraft-0.25.1/tests/run.py --effectcraft-cli <path>` (EffectCraft 0.25.1; no GPU;
tesseract reads the text back). It renders single transparent frames, with the shadow off where there is a Shadow control, and
writes `tests/out/` (frames, `sheet.png`; not committed). The checks are the lower thirds' shared ones (`tools/lttest.py`).

| Case (16x9 and 9x16) | What passes |
|---|---|
| Name alone, role alone | each reads back as supplied (in capitals where the template shows them so) |
| Name and role | the drawing's bottom-left corner sits on Position, within 12 px |
| No role | still on Position, and shorter |
| examples/long.values.json | fits Max Width |

Also: nothing drawn at 0 s or on the last frame; a bright green Accent draws the accent; Shadow draws a soft shadow (where there
is one); Name Font and Role Font each take another font (Inter Bold) and reach only their own text; Duration 3 renders a 3 s clip.

Found on the way: read together, tesseract lost dark text on a coloured tag and Side Rule's condensed capitals, so the test renders
the name and the role one at a time and reads each plain and inverted. Mask Reveal showed a sliver of the name at 0 s and on the
last frame; its matte now starts and ends closed.

## Tested versions

Written by `tools/verify.py`; newest last.

| Date | EffectCraft | Result | Checks |
|---|---|---|---|
| 2026-12-11 | 0.25.1 | pass | 17/17 |
| 2026-12-11 | 0.25.1 | pass | 17/17 |
| 2026-12-11 | 0.26.0 | pass | 17/17 |
| 2026-12-22 | 0.27.0 | pass | 17/17 |
