#!/usr/bin/env python3
"""Build the Soft Pill Lower Third templates (templates/soft_pill_<variant>.ectemplate) with EffectCraft's command-line tool.

  python3 effectcraft/lower_thirds/soft_pill/effectcraft-0.25.1/build/build.py [--variant 16x9] [--effectcraft-cli PATH]

A rounded white pill with a soft shadow grows up from its bottom-left corner with a slight overshoot, a coloured dot pops in at
its left end, and the name and the role slide in beside it. Before Duration the pill shrinks a little, drops and fades. The pill
fits the longer line; a line wider than Max Width shrinks. Position is the pill's bottom-left corner. Look and motion after
Hyperframes' "lt-soft-pill" (Apache-2.0), rebuilt; nothing copied.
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

COMP = "Soft Pill Lower Third"
FPS, DURATION = 24, 60
VARIANTS = {"16x9": ((1920, 1080), 46, 25, [120, 960], 60), "9x16": ((1080, 1920), 56, 30, [60, 1640], 80)}
NAME, ROLE, FONT = "Alex Rivera", "Wildlife Photographer", "Montserrat"
PILL, ACCENT, NAME_COLOUR, ROLE_COLOUR, SHADOW = "#ffffff", "#ff5a36", "#0f1115", "#5a6170", 20
# Layout from the name's font size (ns): padding, the dot (diameter dd) and the gap after it; the pill (left L, top T, width PW,
# height PH). The whole pill scales by s about its bottom-left corner (L, P[1]) and moves down dy: X(x) and Y(y) map a point.
LAYOUT = (f'var P = {CONTROL.format("Position", "Point")}; var nl = thisComp.layer("Name"), rl = thisComp.layer("Role"); '
          'var r0 = nl.sourceRectAtTime(time, false), r1 = rl.sourceRectAtTime(time, false); var hasRole = r1.width >= 1; '
          'var ns = nl.text.sourceText.style.fontSize; var padL = 0.57 * ns, padR = 0.87 * ns, padY = 0.43 * ns, dd = 0.39 * ns, '
          'dg = 0.48 * ns, gap = 0.2 * ns; '
          f'var mw = thisComp.width * {CONTROL.format("Max Width", "Slider")} / 100 - padL - dd - dg - padR; '
          'var f = Math.min(1, mw / Math.max(r0.width, 1)), g = Math.min(1, mw / Math.max(r1.width, 1)); '
          'var tr = {left: r0.left * f, top: r0.top * f, width: r0.width * f, height: r0.height * f}; '
          'var sr = {left: r1.left * g, top: r1.top * g, width: r1.width * g, height: r1.height * g}; '
          'var TH = tr.height + (hasRole ? gap + sr.height : 0); var PW = padL + dd + dg + Math.max(tr.width, hasRole ? sr.width : 0) + padR; '
          'var PH = TH + 2 * padY; var L = P[0], T = P[1] - PH; var tx = L + padL + dd + dg; ')
# Timing: pill 0.1-0.65 (scale 0.88 → 1 with overshoot 1.7, up 18 px, fade in), dot 0.4-0.8 (overshoot 3), name 0.42-0.87,
# role 0.5-0.95 (slide 10 px from the left); out d-0.5 to d-0.15: scale to 0.94, down 14 px, fade.
MOVE = ("var s = (0.88 + 0.12 * bk(0.1, 0.65, 1.7)) * (1 - 0.06 * out); var dy = 18 * (1 - e(0.1, 0.65)) + 14 * out; "
        "var fade = e(0.1, 0.4) * (1 - out); function X(x) { return L + (x - L) * s; } function Y(y) { return P[1] + (y - P[1]) * s + dy; } ")
RECT = "contents/group/contents/rect"


def build(cli, variant, workdir):
    (w, h), name_size, role_size, position, max_width = VARIANTS[variant]
    p = Project(cli, workdir / f"soft_pill_{variant}.ecproj", COMP, w, h, FPS, DURATION)
    p.run(("layer.newShape", {"kind": "rect", "name": "Pill", "size": [100, 100], "fill": PILL}),
          ("layer.newShape", {"kind": "rect", "name": "Dot", "size": [18, 18], "fill": ACCENT}),
          ("layer.newText", {"text": NAME, "name": "Name", "font": FONT, "style": "Bold", "size": name_size, "fill": NAME_COLOUR, "justify": "left"}),
          ("layer.newText", {"text": ROLE, "name": "Role", "font": FONT, "style": "Regular", "size": role_size, "fill": ROLE_COLOUR, "justify": "left"}),
          ("layer.newNull", {"name": "Controls"}))
    T = time_js()
    path = p.add_controls("Controls", [("Position", "Point Control", position), ("Max Width", "Slider Control", max_width),
                                       ("Accent", "Color Control", hex_colour(ACCENT)), ("Pill Colour", "Color Control", hex_colour(PILL)),
                                       ("Name Colour", "Color Control", hex_colour(NAME_COLOUR)),
                                       ("Role Colour", "Color Control", hex_colour(ROLE_COLOUR)),
                                       ("Shadow", "Slider Control", SHADOW), ("Duration", "Slider Control", 5)])
    p.expression("Pill", f"{RECT}/size", LAYOUT + T + MOVE + "[PW * s, PH * s]")
    p.expression("Pill", f"{RECT}/position", LAYOUT + T + MOVE + "[X(L + PW / 2), Y(T + PH / 2)]")
    p.expression("Pill", f"{RECT}/roundness", LAYOUT + T + MOVE + "PH * s / 2")
    # The dot: a circle (a square rectangle rounded by half its side), popping in from nothing.
    dot = "var k = bk(0.4, 0.8, 3) * s; "
    p.expression("Dot", f"{RECT}/size", LAYOUT + T + MOVE + dot + "[Math.max(dd * k, 0.01), Math.max(dd * k, 0.01)]")
    p.expression("Dot", f"{RECT}/position", LAYOUT + T + MOVE + "[X(L + padL + dd / 2), Y(T + PH / 2)]")
    p.expression("Dot", f"{RECT}/roundness", LAYOUT + T + MOVE + dot + "Math.max(dd * k, 0.01) / 2")
    for name in ("Pill", "Dot"):
        p.expression(name, "transform/position", "[0, 0, 0]")
        p.expression(name, "transform/anchor", "[0, 0, 0]")
        p.expression(name, "transform/opacity", LAYOUT + T + MOVE + "100 * fade")
    p.expression("Pill", "contents/group/contents/fill/color", CONTROL.format("Pill Colour", "Color"))
    p.expression("Dot", "contents/group/contents/fill/color", CONTROL.format("Accent", "Color"))
    add_shadow(p, ["Pill"], 1, 16, 46, "#0f1115")
    add_text_colour(p, [("Name", "Name Colour"), ("Role", "Role Colour")])
    ty = "var ty = T + padY; "
    p.expression("Name", "transform/position", LAYOUT + T + MOVE + ty + "[X(tx - tr.left - 10 * (1 - e(0.42, 0.87))), Y(ty - tr.top), 0]")
    p.expression("Role", "transform/position", LAYOUT + T + MOVE + ty + "[X(tx - sr.left - 10 * (1 - e(0.5, 0.95))), Y(ty + tr.height + gap - sr.top), 0]")
    p.expression("Name", "transform/scale", LAYOUT + T + MOVE + "[f * s * 100, f * s * 100, 100]")
    p.expression("Role", "transform/scale", LAYOUT + T + MOVE + "[g * s * 100, g * s * 100, 100]")
    p.expression("Name", "transform/opacity", T + "100 * e(0.42, 0.87) * (1 - out)")
    p.expression("Role", "transform/opacity", T + "100 * e(0.5, 0.95) * (1 - out)")
    expose(p, COMP, [("Name", "Name"), ("Role", "Role")], [("Name", "Name Font"), ("Role", "Role Font")], path,
           ("Position", "Max Width", "Accent", "Pill Colour", "Name Colour", "Role Colour", "Shadow", "Duration"))
    out = p.export(HERE / "templates" / f"soft_pill_{variant}.ectemplate", f"Soft Pill Lower Third {variant}")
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
