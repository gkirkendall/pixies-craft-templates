#!/usr/bin/env python3
"""Build the Kicker Name Lower Third templates (templates/kicker_name_<variant>.ectemplate) with EffectCraft's command-line tool.

  python3 effectcraft/lower_thirds/kicker_name/effectcraft-0.25.1/build/build.py [--variant 16x9] [--effectcraft-cli PATH]

No card: a small accent tag (the kicker, carrying the Role text in capitals) drops in, the heavy capital name slams up under it
with an overshoot, and an accent line draws itself under the name. Before Duration the line retracts, the name lifts away and the
tag rises out. A name wider than Max Width shrinks. Position is the line's bottom-left corner. Look and motion after Hyperframes'
"lt-kicker-name" (Apache-2.0), rebuilt; nothing copied.
"""
import argparse
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parents[1]
ROOT = next(p for p in HERE.parents if (p / "tools" / "ecbuild.py").is_file())
sys.path.insert(0, str(ROOT / "tools"))
from ecbuild import Project, find_cli, hex_colour  # noqa: E402
from ltbuild import CONTROL, time_js, add_text_colour, add_shadow, expose  # noqa: E402

COMP = "Kicker Name Lower Third"
FPS, DURATION = 24, 60
VARIANTS = {"16x9": ((1920, 1080), 70, 22, [130, 958], 60), "9x16": ((1080, 1920), 78, 26, [60, 1640], 80)}
NAME, ROLE = "Alex Rivera", "Featured Artist"
NAME_FONT, ROLE_FONT = ("Montserrat", "Black"), ("Space Mono", "Bold")
ACCENT, NAME_COLOUR, TAG_TEXT, SHADOW = "#46e5b7", "#ffffff", "#141518", 50
# Layout from the name's font size (ns): the tag (kicker) box, the name, the line (height bh) at the bottom.
LAYOUT = (f'var P = {CONTROL.format("Position", "Point")}; var nl = thisComp.layer("Name"), kl = thisComp.layer("Role"); '
          'var r0 = nl.sourceRectAtTime(time, false), r1 = kl.sourceRectAtTime(time, false); var hasTag = r1.width >= 1; '
          'var ns = nl.text.sourceText.style.fontSize, ks = kl.text.sourceText.style.fontSize; '
          'var kpx = 0.64 * ks, kpy = 0.36 * ks, gap = 0.2 * ns, bh = Math.max(3, 0.07 * ns); '
          f'var mw = thisComp.width * {CONTROL.format("Max Width", "Slider")} / 100; '
          'var f = Math.min(1, mw / Math.max(r0.width, 1)), g = Math.min(1, (mw - 2 * kpx) / Math.max(r1.width, 1)); '
          'var tr = {left: r0.left * f, top: r0.top * f, width: r0.width * f, height: r0.height * f}; '
          'var sr = {left: r1.left * g, top: r1.top * g, width: r1.width * g, height: r1.height * g}; '
          'var L = P[0]; var by = P[1] - bh; var ny = by - gap - tr.height; '
          'var KW = sr.width + 2 * kpx, KH = sr.height + 2 * kpy; var ky = ny - gap - KH; ')
# Timing: tag drops 0.1-0.52 (overshoot 2), name slams up 0.32-0.77 (overshoot 1.5), line draws 0.5-1.0; out: line retracts
# d-0.55 to d-0.25, name lifts 16 px and fades d-0.5 to d-0.18, tag rises 40 px and fades d-0.48 to d-0.18.
TAG_MOVE = "var kdy = -40 * (1 - bk(0.1, 0.52, 2)) - 40 * o(d - 0.48, d - 0.18); var kop = e(0.1, 0.3) * (1 - o(d - 0.48, d - 0.18)); "
RECT = "contents/group/contents/rect"


def build(cli, variant, workdir):
    (w, h), name_size, role_size, position, max_width = VARIANTS[variant]
    p = Project(cli, workdir / f"kicker_name_{variant}.ecproj", COMP, w, h, FPS, DURATION)
    p.run(("layer.newShape", {"kind": "rect", "name": "Tag", "size": [100, 40], "fill": ACCENT}),
          ("layer.newShape", {"kind": "rect", "name": "Line", "size": [100, 5], "fill": ACCENT}),
          ("layer.newText", {"text": NAME, "name": "Name", "font": NAME_FONT[0], "style": NAME_FONT[1], "size": name_size,
                             "fill": NAME_COLOUR, "justify": "left"}),
          ("layer.newText", {"text": ROLE, "name": "Role", "font": ROLE_FONT[0], "style": ROLE_FONT[1], "size": role_size,
                             "fill": TAG_TEXT, "justify": "left"}),
          ("layer.newNull", {"name": "Controls"}))
    T = time_js()
    path = p.add_controls("Controls", [("Position", "Point Control", position), ("Max Width", "Slider Control", max_width),
                                       ("Accent", "Color Control", hex_colour(ACCENT)),
                                       ("Name Colour", "Color Control", hex_colour(NAME_COLOUR)),
                                       ("Tag Text Colour", "Color Control", hex_colour(TAG_TEXT)),
                                       ("Shadow", "Slider Control", SHADOW), ("Duration", "Slider Control", 5)])
    for layer in ("Name", "Role"):
        p.expression(layer, "text/sourceText", "String(value).toUpperCase()")
    p.expression("Tag", f"{RECT}/size", LAYOUT + "[hasTag ? KW : 0.01, KH]")
    p.expression("Tag", f"{RECT}/position", LAYOUT + T + TAG_MOVE + "[L + KW / 2, ky + KH / 2 + kdy]")
    p.expression("Tag", "transform/opacity", T + TAG_MOVE + "100 * kop")
    p.expression("Line", f"{RECT}/size", LAYOUT + T + "var k = e4(0.5, 1.0) * (1 - o(d - 0.55, d - 0.25)); [Math.max(tr.width * k, 0.01), bh]")
    p.expression("Line", f"{RECT}/position", LAYOUT + T + "var k = e4(0.5, 1.0) * (1 - o(d - 0.55, d - 0.25)); [L + tr.width * k / 2, by + bh / 2]")
    p.expression("Line", f"{RECT}/roundness", LAYOUT + "bh / 2")
    for name in ("Tag", "Line"):
        p.expression(name, "transform/position", "[0, 0, 0]")
        p.expression(name, "transform/anchor", "[0, 0, 0]")
        p.expression(name, "contents/group/contents/fill/color", CONTROL.format("Accent", "Color"))
    add_text_colour(p, [("Name", "Name Colour"), ("Role", "Tag Text Colour")])
    add_shadow(p, ["Name"], 2, 3, 22)
    p.expression("Name", "transform/position", LAYOUT + T +
                 "[L - tr.left, ny - tr.top + 34 * (1 - bk(0.32, 0.77, 1.5)) - 16 * o(d - 0.5, d - 0.18), 0]")
    p.expression("Name", "transform/scale", LAYOUT + "[f * 100, f * 100, 100]")
    p.expression("Name", "transform/opacity", T + "100 * e(0.32, 0.6) * (1 - o(d - 0.5, d - 0.18))")
    p.expression("Role", "transform/position", LAYOUT + T + TAG_MOVE + "[L + kpx - sr.left, ky + kpy - sr.top + kdy, 0]")
    p.expression("Role", "transform/scale", LAYOUT + "[g * 100, g * 100, 100]")
    p.expression("Role", "transform/opacity", T + TAG_MOVE + "100 * kop")
    expose(p, COMP, [("Name", "Name"), ("Role", "Role")], [("Name", "Name Font"), ("Role", "Role Font")], path,
           ("Position", "Max Width", "Accent", "Name Colour", "Tag Text Colour", "Shadow", "Duration"))
    out = p.export(HERE / "templates" / f"kicker_name_{variant}.ectemplate", f"Kicker Name Lower Third {variant}")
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
