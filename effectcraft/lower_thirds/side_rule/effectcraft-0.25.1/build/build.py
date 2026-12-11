#!/usr/bin/env python3
"""Build the Side Rule Lower Third templates (templates/side_rule_<variant>.ectemplate) with EffectCraft's command-line tool.

  python3 effectcraft/lower_thirds/side_rule/effectcraft-0.25.1/build/build.py [--variant 16x9] [--effectcraft-cli PATH]

No card: a vertical accent bar draws itself downward, then a tall condensed capital name (League Gothic) and a mono role slide in
beside it from the left, both with a soft shadow for bright footage. Before Duration the role fades, the name lifts away and the
bar retracts upward. A line wider than Max Width shrinks. Position is the bar's bottom-left corner. Look and motion after
Hyperframes' "lt-side-rule" (Apache-2.0), rebuilt; nothing copied.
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

COMP = "Side Rule Lower Third"
FPS, DURATION = 24, 60
VARIANTS = {"16x9": ((1920, 1080), 92, 26, [130, 960], 60), "9x16": ((1080, 1920), 104, 30, [60, 1640], 80)}
NAME, ROLE = "Alex Rivera", "Wildlife Photographer"
NAME_FONT, ROLE_FONT = ("League Gothic", "Regular"), ("Space Mono", "Regular")
ACCENT, NAME_COLOUR, ROLE_COLOUR, SHADOW = "#46e5b7", "#ffffff", "#e7eaf0", 50
# Layout from the name's font size (ns): the bar (width bw, rounded), the gap to the text, the text block (height TH) whose
# bottom sits on Position; the bar spans the text block.
LAYOUT = (f'var P = {CONTROL.format("Position", "Point")}; var nl = thisComp.layer("Name"), rl = thisComp.layer("Role"); '
          'var r0 = nl.sourceRectAtTime(time, false), r1 = rl.sourceRectAtTime(time, false); var hasRole = r1.width >= 1; '
          'var ns = nl.text.sourceText.style.fontSize; var bw = Math.max(4, 0.087 * ns), bg = 0.28 * ns, gap = 0.17 * ns, ext = 0.06 * ns; '
          f'var mw = thisComp.width * {CONTROL.format("Max Width", "Slider")} / 100 - bw - bg; '
          'var f = Math.min(1, mw / Math.max(r0.width, 1)), g = Math.min(1, mw / Math.max(r1.width, 1)); '
          'var tr = {left: r0.left * f, top: r0.top * f, width: r0.width * f, height: r0.height * f}; '
          'var sr = {left: r1.left * g, top: r1.top * g, width: r1.width * g, height: r1.height * g}; '
          'var TH = tr.height + (hasRole ? gap + sr.height : 0); var L = P[0], B = P[1] - ext, T = B - TH; var tx = L + bw + bg; '
          'var BT = T - ext, BH = TH + 2 * ext; ')
# Timing: bar draws down 0.1-0.6; name slides 24 px in 0.26-0.76, role 0.38-0.88; out: role fades d-0.55 to d-0.25, name lifts
# 14 px and fades d-0.5 to d-0.18, the bar retracts upward d-0.48 to d-0.16.
RECT = "contents/group/contents/rect"


def build(cli, variant, workdir):
    (w, h), name_size, role_size, position, max_width = VARIANTS[variant]
    p = Project(cli, workdir / f"side_rule_{variant}.ecproj", COMP, w, h, FPS, DURATION)
    p.run(("layer.newShape", {"kind": "rect", "name": "Bar", "size": [8, 100], "fill": ACCENT}),
          ("layer.newText", {"text": NAME, "name": "Name", "font": NAME_FONT[0], "style": NAME_FONT[1], "size": name_size,
                             "fill": NAME_COLOUR, "justify": "left"}),
          ("layer.newText", {"text": ROLE, "name": "Role", "font": ROLE_FONT[0], "style": ROLE_FONT[1], "size": role_size,
                             "fill": ROLE_COLOUR, "justify": "left"}),
          ("layer.newNull", {"name": "Controls"}))
    T = time_js()
    path = p.add_controls("Controls", [("Position", "Point Control", position), ("Max Width", "Slider Control", max_width),
                                       ("Accent", "Color Control", hex_colour(ACCENT)),
                                       ("Name Colour", "Color Control", hex_colour(NAME_COLOUR)),
                                       ("Role Colour", "Color Control", hex_colour(ROLE_COLOUR)),
                                       ("Shadow", "Slider Control", SHADOW), ("Duration", "Slider Control", 5)])
    p.expression("Name", "text/sourceText", "String(value).toUpperCase()")
    bar = "var k = e(0.1, 0.6) * (1 - o(d - 0.48, d - 0.16)); var bh = Math.max(BH * k, 0.01); "
    p.expression("Bar", f"{RECT}/size", LAYOUT + T + bar + "[bw, bh]")
    p.expression("Bar", f"{RECT}/position", LAYOUT + T + bar + "[L + bw / 2, BT + bh / 2]")
    p.expression("Bar", f"{RECT}/roundness", LAYOUT + "bw / 2")
    p.expression("Bar", "transform/position", "[0, 0, 0]")
    p.expression("Bar", "transform/anchor", "[0, 0, 0]")
    p.expression("Bar", "contents/group/contents/fill/color", CONTROL.format("Accent", "Color"))
    add_text_colour(p, [("Name", "Name Colour"), ("Role", "Role Colour")])
    add_shadow(p, ["Name", "Role"], 2, 3, 20)
    p.expression("Name", "transform/position", LAYOUT + T +
                 "[tx - tr.left - 24 * (1 - e(0.26, 0.76)), T - tr.top - 14 * o(d - 0.5, d - 0.18), 0]")
    p.expression("Role", "transform/position", LAYOUT + T + "[tx - sr.left - 24 * (1 - e(0.38, 0.88)), T + tr.height + gap - sr.top, 0]")
    p.expression("Name", "transform/scale", LAYOUT + "[f * 100, f * 100, 100]")
    p.expression("Role", "transform/scale", LAYOUT + "[g * 100, g * 100, 100]")
    p.expression("Name", "transform/opacity", T + "100 * e(0.26, 0.76) * (1 - o(d - 0.5, d - 0.18))")
    p.expression("Role", "transform/opacity", T + "100 * e(0.38, 0.88) * (1 - o(d - 0.55, d - 0.25))")
    expose(p, COMP, [("Name", "Name"), ("Role", "Role")], [("Name", "Name Font"), ("Role", "Role Font")], path,
           ("Position", "Max Width", "Accent", "Name Colour", "Role Colour", "Shadow", "Duration"))
    out = p.export(HERE / "templates" / f"side_rule_{variant}.ectemplate", f"Side Rule Lower Third {variant}")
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
