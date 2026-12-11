# Word Captions: test result (2026-12-11)

Run: `python3 effectcraft/captions/word_captions/effectcraft-0.25.1/tests/run.py --effectcraft-cli <path>` (EffectCraft 0.25.1; no
GPU; tesseract reads the text back). It renders single transparent frames of the default Words, with Shadow 0 except in the
shadow case, and writes `tests/out/` (frames, `sheet.png`; not committed).

| Case (16x9 and 9x16) | What passes |
|---|---|
| Each style at 3.2 s ("limestone" spoken) | the line reads back; Slam shows "LIMESTONE" alone |
| Accents bright green | the green area holds the spoken word (Pill, Highlight), the words spoken so far (Gradient), the emphasis word (Editorial at 5.0 s) |
| Editorial | words not yet spoken are dimmer than spoken ones |
| Pill at 1.1, 2.0 and 5.0 s | the expected lines (4 words per line, a new line after a full stop; 9x16: 2) |
| Place | 16x9 centred on Position; 9x16 left of the Shorts buttons and above the channel row |
| examples/long.values.json | the words shrink to fit Max Width, the pill's padding included |

Also: every style draws nothing at 0.2 s (before the first word) or at 6.3 s (after the last); Words Per Line 2 makes two-word
lines; Size 150 draws a short line larger; Shadow draws a shadow; Font changes Pill and not Editorial, Serif Font the reverse;
Duration 3 renders a 3 s clip.

Found on the way: an Expression Selector whose expression has a syntax error selects everything, so a broken Editorial dimmed
every word (now each selector is a plain expression); the Gradient Ramp's points are in layer pixels, not fractions; tesseract
can't read dark text on the yellow marker or letters inside the gradient, so those two are read in plain colours, and the picked
word is read from inside the green area alone; Pill's padding pushed very long words 9 px past Max Width (the padding now counts).

## Tested versions

Written by `tools/verify.py`; newest last.

| Date | EffectCraft | Result | Checks |
|---|---|---|---|
| 2026-12-11 | 0.25.1 | pass | 48/48 |
| 2026-12-11 | 0.26.0 | pass | 48/48 |
