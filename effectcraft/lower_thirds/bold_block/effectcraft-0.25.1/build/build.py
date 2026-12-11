#!/usr/bin/env python3
"""Build the Bold Block Lower Third templates (templates/bold_block_<variant>.ectemplate) with EffectCraft's command-line tool.

  python3 effectcraft/lower_thirds/bold_block/effectcraft-0.25.1/build/build.py [--variant 16x9] [--effectcraft-cli PATH]

A solid dark block wipes in from the left, the heavy capital name slams up inside it with an overshoot, and an accent tag carrying
the role in capitals pops up under the name. Before Duration the text fades and the block wipes away to the right. The block fits
the longer line; a line wider than Max Width shrinks. Position is the block's bottom-left corner. Look and motion after
Hyperframes' "lt-bold-block" (Apache-2.0), rebuilt; nothing copied.
"""
import argparse
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parents[1]
ROOT = next(p for p in HERE.parents if (p / "tools" / "ecbuild.py").is_file())
sys.path.insert(0, str(ROOT / "tools"))
from ecbuild import Project, find_cli, hex_colour  # noqa: E402
from ltbuild import CONTROL, time_js, add_text_colour, expose  # noqa: E402

COMP = "Bold Block Lower Third"
FPS, DURATION = 24, 60
VARIANTS = {"16x9": ((1920, 1080), 58, 24, [120, 964], 60), "9x16": ((1080, 1920), 66, 28, [60, 1640], 80)}
NAME, ROLE = "Alex Rivera", "Wildlife Photographer"
NAME_FONT, ROLE_FONT = ("Montserrat", "Black"), ("Space Mono", "Bold")
BLOCK, ACCENT, NAME_COLOUR, TAG_TEXT = "#141518", "#ffd23f", "#ffffff", "#141518"
# Layout from the name's font size (ns): block padding, the tag (its text padded kpx, kpy), the block (left L, top T, BW, BH).
LAYOUT = (f'var P = {CONTROL.format("Position", "Point")}; var nl = thisComp.layer("Name"), kl = thisComp.layer("Role"); '
          'var r0 = nl.sourceRectAtTime(time, false), r1 = kl.sourceRectAtTime(time, false); var hasTag = r1.width >= 1; '
          'var ns = nl.text.sourceText.style.fontSize, ks = kl.text.sourceText.style.fontSize; '
          'var padL = 0.52 * ns, padR = 0.59 * ns, padT = 0.31 * ns, padB = 0.38 * ns, gap = 0.21 * ns, kpx = 0.67 * ks, kpy = 0.29 * ks; '
          f'var mw = thisComp.width * {CONTROL.format("Max Width", "Slider")} / 100 - padL - padR; '
          'var f = Math.min(1, mw / Math.max(r0.width, 1)), g = Math.min(1, (mw - 2 * kpx) / Math.max(r1.width, 1)); '
          'var tr = {left: r0.left * f, top: r0.top * f, width: r0.width * f, height: r0.height * f}; '
          'var sr = {left: r1.left * g, top: r1.top * g, width: r1.width * g, height: r1.height * g}; '
          'var KW = sr.width + 2 * kpx, KH = sr.height + 2 * kpy; '
          'var BW = padL + Math.max(tr.width, hasTag ? KW : 0) + padR; var BH = padT + tr.height + (hasTag ? gap + KH : 0) + padB; '
          'var L = P[0], T = P[1] - BH; var ky = T + padT + tr.height + gap; ')
# Timing: block wipes in 0.1-0.45 (quartic), name slams up 30 px 0.34-0.76 (after the block is open) (overshoot 1.6), tag pops up 40 px 0.5-0.95
# (overshoot 2); out: text fades d-0.45 to d-0.25, the block's left edge wipes to its right edge d-0.45 to d-0.05.
TIME = time_js(0.45, 0.05)
RECT = "contents/group/contents/rect"


def build(cli, variant, workdir):
    (w, h), name_size, role_size, position, max_width = VARIANTS[variant]
    p = Project(cli, workdir / f"bold_block_{variant}.ecproj", COMP, w, h, FPS, DURATION)
    p.run(("layer.newShape", {"kind": "rect", "name": "Block", "size": [100, 100], "fill": BLOCK}),
          ("layer.newShape", {"kind": "rect", "name": "Tag", "size": [100, 40], "fill": ACCENT}),
          ("layer.newText", {"text": NAME, "name": "Name", "font": NAME_FONT[0], "style": NAME_FONT[1], "size": name_size,
                             "fill": NAME_COLOUR, "justify": "left"}),
          ("layer.newText", {"text": ROLE, "name": "Role", "font": ROLE_FONT[0], "style": ROLE_FONT[1], "size": role_size,
                             "fill": TAG_TEXT, "justify": "left"}),
          ("layer.newNull", {"name": "Controls"}))
    path = p.add_controls("Controls", [("Position", "Point Control", position), ("Max Width", "Slider Control", max_width),
                                       ("Accent", "Color Control", hex_colour(ACCENT)), ("Block Colour", "Color Control", hex_colour(BLOCK)),
                                       ("Name Colour", "Color Control", hex_colour(NAME_COLOUR)),
                                       ("Tag Text Colour", "Color Control", hex_colour(TAG_TEXT)), ("Duration", "Slider Control", 5)])
    for layer in ("Name", "Role"):
        p.expression(layer, "text/sourceText", "String(value).toUpperCase()")
    # The visible part of the block: from x0 to x1 (in: x1 grows; out: x0 moves to the right edge).
    span = "var x1 = L + BW * e4(0.1, 0.6), x0 = L + BW * out; var vw = Math.max(x1 - x0, 0.01); "
    p.expression("Block", f"{RECT}/size", LAYOUT + TIME + span + "[vw, BH]")
    p.expression("Block", f"{RECT}/position", LAYOUT + TIME + span + "[x0 + vw / 2, T + BH / 2]")
    tag = "var tdy = 40 * (1 - bk(0.5, 0.95, 2)); var top = e(0.5, 0.62) * (1 - o(d - 0.45, d - 0.25)); "
    p.expression("Tag", f"{RECT}/size", LAYOUT + "[hasTag ? KW : 0.01, KH]")
    p.expression("Tag", f"{RECT}/position", LAYOUT + TIME + tag + "[L + padL + KW / 2, ky + KH / 2 + tdy]")
    p.expression("Tag", "transform/opacity", TIME + tag + "100 * top")
    for name in ("Block", "Tag"):
        p.expression(name, "transform/position", "[0, 0, 0]")
        p.expression(name, "transform/anchor", "[0, 0, 0]")
    p.expression("Block", "contents/group/contents/fill/color", CONTROL.format("Block Colour", "Color"))
    p.expression("Tag", "contents/group/contents/fill/color", CONTROL.format("Accent", "Color"))
    add_text_colour(p, [("Name", "Name Colour"), ("Role", "Tag Text Colour")])
    p.expression("Name", "transform/position", LAYOUT + TIME + "[L + padL - tr.left, T + padT - tr.top + 30 * (1 - bk(0.34, 0.76, 1.6)), 0]")
    p.expression("Name", "transform/scale", LAYOUT + "[f * 100, f * 100, 100]")
    p.expression("Name", "transform/opacity", TIME + "100 * e(0.34, 0.55) * (1 - o(d - 0.45, d - 0.25))")
    p.expression("Role", "transform/position", LAYOUT + TIME + tag + "[L + padL + kpx - sr.left, ky + kpy - sr.top + tdy, 0]")
    p.expression("Role", "transform/scale", LAYOUT + "[g * 100, g * 100, 100]")
    p.expression("Role", "transform/opacity", TIME + tag + "100 * top")
    expose(p, COMP, [("Name", "Name"), ("Role", "Role")], [("Name", "Name Font"), ("Role", "Role Font")], path,
           ("Position", "Max Width", "Accent", "Block Colour", "Name Colour", "Tag Text Colour", "Duration"))
    out = p.export(HERE / "templates" / f"bold_block_{variant}.ectemplate", f"Bold Block Lower Third {variant}")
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
