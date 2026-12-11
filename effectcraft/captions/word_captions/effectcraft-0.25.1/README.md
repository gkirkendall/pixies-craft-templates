# Word Captions

Word-by-word captions: a voice's words in short lines, with the word being spoken picked out. Five styles in one template.

Two sizes: `16x9` (1920×1080, the line centred low in the frame) and `9x16` (1080×1920, the line about two thirds down and
at most 62 % wide, clear of the phone's Shorts buttons on the right and the channel row at the bottom). Both render as ProRes
4444 with alpha, to lay over the video. 24 fps; set Duration to the voice's length.

## The words

The **Words** control holds one word per line, its start time in seconds first:

```
0.30 Welcome
0.72 to
0.88 the
1.02 Great
```

Spaces work as well as new lines. A word in `*stars*` is an emphasis word (Editorial shows it in Accent; the other styles just
drop the stars). The words are grouped into lines of at most **Words Per Line**, and a new line starts after a pause of more
than 1 s or after a word ending in `.`, `!` or `?`. A word counts as spoken from its start to the next word's start (1 s at
most); a line's last word stays up 0.8 s at most. Nothing shows before the first word or after the last.

Word times can come from anywhere. A VVT step that listens to the voice and writes them is planned
(`vibevidturbo/PLAN_word_times.md`).

## Styles

| Style | Look |
|---|---|
| Pill | The line in capitals; an Accent pill slides from word to word behind the spoken one |
| Highlight | A square Accent 2 marker behind the spoken word, which turns Spoken Colour |
| Slam | One word at a time, large and in capitals, slamming in from 1.5 times its size with a slight tilt |
| Editorial | The Serif Font; words not yet spoken at 55 %, fading up as each is spoken; emphasis words in Accent |
| Gradient | Spoken words fill with a gradient from Accent to Accent 2; the rest stay Text Colour |

Emoji Pop, the sixth style planned, waits until EffectCraft draws colour emoji (ECPATCH2 in PLAN.md).

## Controls

| Control | What it does |
|---|---|
| Words | One word per line, its start time in seconds first (`0.40 Welcome`); spaces work too. Default: a 14-word example. |
| Font | Any installed font; every style but Editorial. Default: `Montserrat ExtraBold`. |
| Serif Font | Any installed font; Editorial only. Default: `C059 Bold`. |
| Style | Pill, Highlight, Slam, Editorial or Gradient. Default: `Pill`. |
| Words Per Line | Most words on one line (9x16: 2). Default: `4`. |
| Position | The line's centre, on its baseline, in frame pixels (9x16: [540, 1290]). Default: `[960, 880]`. |
| Size | Text size in % of the default. Default: `100`. |
| Max Width | Widest a line may be before it shrinks, in % of the frame width (9x16: 62). Default: `80`. |
| Text Colour | The words. Default: `#ffffff`. |
| Spoken Colour | The spoken word on Highlight's marker. Default: `#111111`. |
| Accent | Pill's pill, Editorial's emphasis words, the gradient's start. Default: `#ff3d77`. |
| Accent 2 | Highlight's marker, the gradient's end. Default: `#ffd60a`. |
| Shadow | How dark the soft shadow under the words is, 0 (none) to 100. Default: `60`. |
| Duration | Length of the rendered clip in seconds; set it to the voice's length. Default: `6.5`. |

## Using it

```
python3 tools/render.py effectcraft/captions/word_captions --variant 9x16 --values my_words.values.json --out captions.mov
```

with `my_words.values.json` such as `{"Words": "0.30 Hello\n0.70 world", "Style": "Highlight", "Duration": 2}`.

Fonts: Montserrat and C059, both under the SIL Open Font License (C059 also under AGPL and LPPL), with copies in `fonts/`; no credit is
needed in the video.

## Files

- `templates/`: the built templates. Rebuild them with `python3 effectcraft/captions/word_captions/effectcraft-0.25.1/build/build.py`.
- `examples/`: a values file of very long words (they shrink to fit Max Width).
- `tests/`: the test script and its result.
- `previews/`: the style sheet.

How it works: one text line whose Source Text expression reads Words; text animators with Expression Selectors (Based On:
Words) style one word by its place in the line; hidden copies of the line measure the spoken word for the box behind it;
Gradient shows a gradient through a copy of the line whose unspoken words are clear. Looks after Hyperframes' caption examples
(Apache-2.0), rebuilt from scratch for EffectCraft; no code or files copied. CAP1 in PLAN.md.
