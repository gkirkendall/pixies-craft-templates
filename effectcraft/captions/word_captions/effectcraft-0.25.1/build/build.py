#!/usr/bin/env python3
"""Build the Word Captions templates (templates/word_captions_<variant>.ectemplate) with EffectCraft's command-line tool.

  python3 effectcraft/captions/word_captions/effectcraft-0.25.1/build/build.py [--variant 16x9] [--effectcraft-cli PATH]

Word-by-word captions (CAP1 in PLAN.md). The Words control holds one word per line, its start time in seconds first
("0.40 Welcome"); spaces work as well as new lines, and a word in *stars* is an emphasis word. The words are grouped into short
lines (at most Words Per Line, and a new line after a pause over 1 s or after . ! ?); the line holding the current time shows,
and the word being spoken is styled. A word is spoken from its start to the next word's start (at most 1 s); the last word of a
line holds 0.8 s at most. Nothing shows before the first word or after the last.

Styles: Pill (capitals; an Accent pill slides from word to word behind the spoken one), Highlight (an Accent 2 marker box
behind the spoken word, which turns Spoken Colour), Slam (one capital word at a time, slamming in), Editorial (the Serif Font;
words fade up as spoken; emphasis words in Accent), Gradient (spoken words fill with a gradient from Accent to Accent 2).
Emoji Pop waits for colour emoji in EffectCraft (ECPATCH2 in PLAN.md).

How: one text line whose Source Text expression parses Words; text animators with Expression Selectors (Based On: Words)
style one word by its textIndex; hidden copies of the line measure the spoken word for the box behind it; Gradient shows a
gradient through a copy of the line whose unspoken words are clear (a track matte).
Looks after Hyperframes' caption examples (Apache-2.0), rebuilt here; nothing of them is copied.
"""
import argparse
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parents[1]   # this version folder, e.g. <template>/effectcraft-0.25.1
ROOT = next(p for p in HERE.parents if (p / "tools" / "ecbuild.py").is_file())
sys.path.insert(0, str(ROOT / "tools"))
from ecbuild import Project, find_cli, hex_colour  # noqa: E402

COMP = "Word Captions"
FPS, DURATION = 24, 120   # tools/render.py renders up to the Duration value
STYLES = ["Pill", "Highlight", "Slam", "Editorial", "Gradient"]
# Per variant: frame size, font size, default Position (the line's centre, on its baseline), Max Width (% of the frame width),
# Words Per Line. 9x16: about 67 % down and at most 62 % wide, clear of the Shorts buttons (right 17 %) and channel row (bottom 20 %).
VARIANTS = {"16x9": ((1920, 1080), 76, [960, 880], 80, 4), "9x16": ((1080, 1920), 80, [540, 1290], 62, 2)}
FONT, FONT_STYLE, SERIF, SERIF_STYLE = "Montserrat", "ExtraBold", "C059", "Bold"
TEXT, SPOKEN, ACCENT, ACCENT2, SHADOW, SIZE = "#ffffff", "#111111", "#ff3d77", "#ffd60a", 60, 100
WORDS = ("0.30 Welcome\n0.72 to\n0.88 the\n1.02 Great\n1.40 Ocean\n1.80 Road.\n2.70 Twelve\n3.10 limestone\n3.70 giants\n"
         "4.15 rise\n4.45 from\n4.62 the\n4.80 *Southern*\n5.35 Ocean.")
CONTROL = 'thisComp.layer("Controls").effect("{}")("{}")'
RECT = "contents/group/contents/rect"
SEL = "text/animators/animator{}/selectors/expressionSelector/amount"

# Parse Words into W [{t: start, e: end, w: word, em: emphasis}], group the lines LN [[first, after last]], and find the line li
# and the word wi being spoken now (-1 when none); k: the spoken word's place in its line (0-based). st: the Style (1-based).
PARSE = (f'var st = Math.round({CONTROL.format("Style", "Menu")}); '
         'var src = String(thisComp.layer("Words").text.sourceText); var tk = src.split(/\\s+/), R = [], cur = null, i; '
         'for (i = 0; i < tk.length; i++) { var t = tk[i]; if (!t) continue; '
         'if (/^\\d+(\\.\\d+)?$/.test(t) && !(cur && cur.w === null)) { cur = {t: parseFloat(t), w: null}; R.push(cur); } '
         'else if (cur && cur.w === null) cur.w = t; } '
         'var W = []; for (i = 0; i < R.length; i++) if (R[i].w !== null) W.push({t: R[i].t, w: R[i].w.replace(/\\*/g, ""), '
         'em: /^\\*.+\\*[.,!?;:]*$/.test(R[i].w)}); '
         'for (i = 0; i < W.length; i++) W[i].e = i + 1 < W.length ? Math.min(W[i + 1].t, W[i].t + 1.0) : W[i].t + 0.8; '
         f'var N = Math.max(1, Math.round({CONTROL.format("Words Per Line", "Slider")})), LN = [], s0 = 0; '
         'for (i = 1; i <= W.length; i++) if (i == W.length || i - s0 >= N || W[i].t - W[i - 1].t > 1.0 || /[.!?]$/.test(W[i - 1].w)) '
         '{ LN.push([s0, i]); s0 = i; } '
         'var li = -1, wi = -1; for (i = 0; i < LN.length; i++) if (time >= W[LN[i][0]].t && time < W[LN[i][1] - 1].e) { li = i; break; } '
         'if (li >= 0) for (i = LN[li][0]; i < LN[li][1]; i++) if (time >= W[i].t && time < W[i].e) wi = i; '
         'var a0 = li >= 0 ? LN[li][0] : 0, k = wi - a0; '
         'var up = st == 1 || st == 3; function wd(j) { return up ? W[j].w.toUpperCase() : W[j].w; } '
         'function txt(a, b) { var r = []; for (var j = a; j < b; j++) r.push(wd(j)); return r.join(" "); } '
         'function cl(a, b) { return Math.min(Math.max((time - a) / (b - a), 0), 1); } '
         'function e4(a, b) { var x = cl(a, b); return 1 - Math.pow(1 - x, 4); } '
         'function bk(a, b, s) { var x = cl(a, b) - 1; return 1 + (s + 1) * x * x * x + s * x * x; } ')
# The line's text for the sans layer: the whole line, or for Slam the spoken word alone; nothing in Editorial.
LINE_TEXT = 'li < 0 || st == 4 ? "" : st == 3 ? (wi < 0 ? "" : wd(wi)) : txt(LN[li][0], LN[li][1])'
# Placement of a line layer (lay): its anchor is the line's centre on the baseline (Slam: the middle of its capitals), at
# Position; S scales by Size and shrinks a line wider than Max Width (Pill and Highlight: with the box's padding). X(x) is a
# local x in the frame.
PLACE = ('var r = lay.sourceRectAtTime(time, false), fs = lay.text.sourceText.style.fontSize; '
         f'var P = {CONTROL.format("Position", "Point")}, Z = {CONTROL.format("Size", "Slider")} / 100; '
         f'var mw = thisComp.width * {CONTROL.format("Max Width", "Slider")} / 100 - (st == 1 || st == 2 ? 0.55 * fs * Z : 0); '
         'var S = Z * Math.min(1, mw / Math.max(r.width * Z * (st == 3 ? 1.6 : 1), 1)); var cx = r.left + r.width / 2; '
         'function X(x) { return P[0] + (x - cx) * S; } ')
SLAM = 'var sl = wi < 0 ? 1 : 1.6 * (1 + 0.5 * (1 - e4(W[wi].t, W[wi].t + 0.14))); '
# A line pops in when its first word starts (Pill, Highlight, Gradient).
POP = 'var pop = li < 0 ? 1 : 0.9 + 0.1 * bk(W[a0].t, W[a0].t + 0.22, 1.7); '


def line_transform(p, layer, source):
    """Position, anchor, scale, rotation and opacity of a line layer placed like the sans line (source: whose text it measures)."""
    lay = f'var lay = thisComp.layer("{source}"); '
    p.expression(layer, "transform/anchor", PARSE + lay + PLACE + "[cx, st == 3 ? -0.36 * fs : 0, 0]")
    p.expression(layer, "transform/position", PARSE + lay + PLACE + "[P[0], st == 3 ? P[1] - 0.36 * fs * S * 1.6 : P[1], 0]")
    p.expression(layer, "transform/scale", PARSE + lay + PLACE + SLAM + POP +
                 "var m = st == 3 ? sl : st == 4 ? 1 : pop; [S * m * 100, S * m * 100, 100]")
    p.expression(layer, "transform/rotation", PARSE + "wi < 0 || st != 3 ? 0 : (wi % 2 ? 1 : -1) * (2 + 4 * (1 - e4(W[wi].t, W[wi].t + 0.14)))")


def animator(p, layer, n, prop, value_expr, selector_expr, value=None):
    """Text animator number n on layer with one property, its value an expression (or a fixed value), selected per word by
    selector_expr (an amount 0-100 from textIndex, 1-based within the shown text)."""
    p.run(("layer.addTextAnimator", {"layer": layer, "properties": [prop]}))
    anim = f"text/animators/animator{'' if n == 1 else f'#{n}'}"
    tree = p.tree(layer)  # the new animator's uid, for addTextSelector
    groups = next(g for g in tree["properties"]["children"] if g.get("match") == "text")
    anims = next(g for g in groups["children"] if g.get("match") == "animators")["children"]
    p.run(("layer.addTextSelector", {"layer": layer, "animator": anims[n - 1]["uid"], "kind": "expression"}))
    if value_expr:
        p.expression(layer, f"{anim}/properties/{prop}", value_expr)
    elif value is not None:
        p.set(layer, f"{anim}/properties/{prop}", value)
    p.set(layer, f"{anim}/selectors/expressionSelector/basedOn", 2)   # Words
    p.expression(layer, f"{anim}/selectors/expressionSelector/amount", PARSE + f"var v = ({selector_expr}); [v, v, v]")


def build(cli, variant, workdir):
    (w, h), size, position, max_width, per_line = VARIANTS[variant]
    p = Project(cli, workdir / f"word_captions_{variant}.ecproj", COMP, w, h, FPS, DURATION)
    text = lambda name, font=FONT, style=FONT_STYLE, s=size: ("layer.newText", {"text": "x", "name": name, "font": font, "style": style,
                                                                                "size": s, "fill": TEXT, "justify": "left"})
    # Bottom to top: the box, the sans line, the gradient and its matte, the serif line, the measuring copies, the data, controls.
    p.run(("layer.newShape", {"kind": "rect", "name": "Box", "size": [100, 100], "fill": ACCENT}),
          text("Line"),
          ("layer.newSolid", {"name": "Gradient", "color": ACCENT, "width": w, "height": h}),
          text("Gradient Matte"),
          text("Serif", SERIF, SERIF_STYLE),
          text("Measure Word"), text("Measure To Word"), text("Measure Previous"), text("Measure To Previous"),
          ("layer.newText", {"text": WORDS, "name": "Words", "font": "Inter", "style": "Regular", "size": 20, "fill": TEXT}),
          ("layer.newNull", {"name": "Controls"}))
    path = p.add_controls("Controls", [("Style", "Dropdown Menu Control", (STYLES, "Pill")),
                                       ("Words Per Line", "Slider Control", per_line),
                                       ("Position", "Point Control", position), ("Size", "Slider Control", SIZE),
                                       ("Max Width", "Slider Control", max_width),
                                       ("Text Colour", "Color Control", hex_colour(TEXT)),
                                       ("Spoken Colour", "Color Control", hex_colour(SPOKEN)),
                                       ("Accent", "Color Control", hex_colour(ACCENT)),
                                       ("Accent 2", "Color Control", hex_colour(ACCENT2)),
                                       ("Shadow", "Slider Control", SHADOW), ("Duration", "Slider Control", 6.5)])
    for name in ("Words", "Measure Word", "Measure To Word", "Measure Previous", "Measure To Previous"):
        p.expression(name, "transform/opacity", "0")
    # The text of each line layer. The measuring copies take the sans line's style (font, size) with their own text.
    p.expression("Line", "text/sourceText", PARSE + LINE_TEXT)
    p.expression("Gradient Matte", "text/sourceText", 'thisComp.layer("Line").text.sourceText')
    p.expression("Serif", "text/sourceText", PARSE + 'li < 0 || st != 4 ? "" : txt(LN[li][0], LN[li][1])')
    copy = 'thisComp.layer("Line").text.sourceText.style.setText({})'
    p.expression("Measure Word", "text/sourceText", PARSE + copy.format('wi < 0 ? "" : wd(wi)'))
    p.expression("Measure To Word", "text/sourceText", PARSE + copy.format('wi < 0 ? "" : txt(a0, wi + 1)'))
    p.expression("Measure Previous", "text/sourceText", PARSE + copy.format('k < 1 ? "" : wd(wi - 1)'))
    p.expression("Measure To Previous", "text/sourceText", PARSE + copy.format('k < 1 ? "" : txt(a0, wi)'))
    line_transform(p, "Line", "Line")
    line_transform(p, "Gradient Matte", "Line")
    line_transform(p, "Serif", "Serif")
    # Colours: every word in Text Colour; the spoken word in Spoken Colour on Highlight's marker.
    colour = lambda c: CONTROL.format(c, "Color")
    animator(p, "Line", 1, "fillColor", colour("Text Colour"), "100")
    animator(p, "Line", 2, "fillColor", colour("Spoken Colour"), "st == 2 && textIndex - 1 == k ? 100 : 0")
    # Gradient: the matte shows the spoken words and the ones before them in the line; the gradient runs across the line.
    animator(p, "Gradient Matte", 1, "opacity", None, "textIndex - 1 > k ? 100 : 0", value=0)
    p.run(("layer.setTrackMatte", {"layer": "Gradient", "matte": "Gradient Matte", "kind": "alpha"}))
    p.run(("effect.apply", {"effect": "ec.generate.gradientramp", "layers": ["Gradient"]}))
    ends = PARSE + 'var lay = thisComp.layer("Line"); ' + PLACE
    p.expression("Gradient", "effects/#1/start", ends + "[X(r.left), P[1]]")
    p.expression("Gradient", "effects/#1/end", ends + "[X(r.left + r.width), P[1]]")
    p.expression("Gradient", "effects/#1/startColor", colour("Accent"))
    p.expression("Gradient", "effects/#1/endColor", colour("Accent 2"))
    p.expression("Gradient", "transform/opacity", PARSE + "st == 5 ? 100 : 0")
    # Editorial: Text Colour, emphasis words in Accent, words not yet spoken at 55 %, fading up over 0.18 s as each starts.
    animator(p, "Serif", 1, "fillColor", colour("Text Colour"), "100")
    animator(p, "Serif", 2, "fillColor", colour("Accent"), "W[a0 + textIndex - 1] && W[a0 + textIndex - 1].em ? 100 : 0")
    animator(p, "Serif", 3, "opacity", None, "W[a0 + textIndex - 1] ? 100 * (1 - cl(W[a0 + textIndex - 1].t, W[a0 + textIndex - 1].t + 0.18)) : 0", value=55)
    # The box behind the spoken word (Pill, Highlight): its left and right edges from the measuring copies, sliding from the
    # previous word's box over 0.12 s (popping in on a line's first word).
    box = (PARSE + 'var lay = thisComp.layer("Line"); ' + PLACE + POP +
           'function ed(to, one) { var a = thisComp.layer(to).sourceRectAtTime(time, false), b = thisComp.layer(one).sourceRectAtTime(time, false); '
           'var right = a.left + a.width; return [right - b.width, right]; } '
           'var c = ed("Measure To Word", "Measure Word"), q = k >= 1 ? ed("Measure To Previous", "Measure Previous") : c; '
           'var g = wi < 0 ? 1 : e4(W[wi].t, W[wi].t + 0.12); var pad = (st == 1 ? 0.26 : 0.16) * fs; '
           'var x0 = X(q[0] + (c[0] - q[0]) * g - pad), x1 = X(q[1] + (c[1] - q[1]) * g + pad); '
           'var top = P[1] - (st == 1 ? 0.98 : 0.92) * fs * S, bot = P[1] + (st == 1 ? 0.26 : 0.3) * fs * S; '
           'var sc = k >= 1 ? 1 : pop; var bw = (x1 - x0) * sc, bh = (bot - top) * sc; ')
    p.expression("Box", f"{RECT}/size", box + "[Math.max(bw, 0.01), Math.max(bh, 0.01)]")
    p.expression("Box", f"{RECT}/position", box + "[(x0 + x1) / 2, (top + bot) / 2]")
    p.expression("Box", f"{RECT}/roundness", box + "st == 1 ? bh / 2 : 0.08 * fs * S")
    p.expression("Box", "transform/position", "[0, 0, 0]")
    p.expression("Box", "transform/anchor", "[0, 0, 0]")
    p.expression("Box", "transform/opacity", PARSE + "wi >= 0 && (st == 1 || st == 2) ? 100 : 0")
    p.expression("Box", "contents/group/contents/fill/color", PARSE + f"st == 1 ? {colour('Accent')} : {colour('Accent 2')}")
    # A soft shadow under the words, for footage; Shadow 0 turns it off.
    p.run(("effect.apply", {"effect": "ec.perspective.dropshadow", "layers": ["Line", "Serif"]}))
    for layer in ("Line", "Serif"):
        p.set(layer, "effects/#1/color", hex_colour("#000000"))
        p.set(layer, "effects/#1/direction", 180)
        p.set(layer, "effects/#1/distance", 4)
        p.set(layer, "effects/#1/softness", 18)
        p.expression(layer, "effects/#1/opacity", PARSE + f"st == 2 ? 0 : {CONTROL.format('Shadow', 'Slider')}")
    names = ("Style", "Words Per Line", "Position", "Size", "Max Width", "Text Colour", "Spoken Colour", "Accent", "Accent 2",
             "Shadow", "Duration")
    p.run(("essential.setPrimary", {"comp": COMP}),
          ("essential.addProperty", {"comp": COMP, "layer": "Words", "path": "text/sourceText", "name": "Words"}),
          ("essential.addProperty", {"comp": COMP, "layer": "Line", "path": "text/sourceText", "name": "Font", "as": "font"}),
          ("essential.addProperty", {"comp": COMP, "layer": "Serif", "path": "text/sourceText", "name": "Serif Font", "as": "font"}),
          *[("essential.addProperty", {"comp": COMP, "layer": "Controls", "path": path[n], "name": n}) for n in names])
    out = p.export(HERE / "templates" / f"word_captions_{variant}.ectemplate", f"Word Captions {variant}")
    print(f"built {out.relative_to(ROOT)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--variant", choices=sorted(VARIANTS), help="build one variant (default: all)")
    ap.add_argument("--effectcraft-cli", default="effectcraft-cli")
    a = ap.parse_args()
    cli = find_cli(a.effectcraft_cli)
    with tempfile.TemporaryDirectory() as tmp:
        for v in [a.variant] if a.variant else sorted(VARIANTS):
            build(cli, v, pathlib.Path(tmp))


if __name__ == "__main__":
    main()
