#!/usr/bin/env python3
"""Build the Dark Card Lower Third templates (templates/dark_card_<variant>.ectemplate) with EffectCraft's command-line tool.

  python3 effectcraft/lower_thirds/dark_card/effectcraft-0.25.1/build/build.py [--variant 16x9] [--effectcraft-cli PATH]

A charcoal card with rounded corners and a deep shadow slides up and fades in; the name rises, an accent underline draws itself
under it, and the role fades in. Before Duration the card slides down and fades. The card fits the longer line; a line wider
than Max Width shrinks. Position is the card's bottom-left corner. Unlike Basic (a flat bar sliding in from the left), it rises
from below and carries the underline. Look and motion after Hyperframes' "lt-dark-card" (Apache-2.0), rebuilt; nothing copied.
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

COMP = "Dark Card Lower Third"
FPS, DURATION = 24, 60
VARIANTS = {"16x9": ((1920, 1080), 48, 25, [120, 970], 60), "9x16": ((1080, 1920), 58, 31, [60, 1640], 75)}
NAME, ROLE, FONT = "Alex Rivera", "Wildlife Photographer", "Montserrat"
CARD, ACCENT, NAME_COLOUR, ROLE_COLOUR, SHADOW = "#16181d", "#f5b942", "#ffffff", "#aeb6c2", 40
LAYOUT = (f'var P = {CONTROL.format("Position", "Point")}; var nl = thisComp.layer("Name"), rl = thisComp.layer("Role"); '
          'var r0 = nl.sourceRectAtTime(time, false), r1 = rl.sourceRectAtTime(time, false); var hasRole = r1.width >= 1; '
          'var ns = nl.text.sourceText.style.fontSize; var padL = 0.67 * ns, padR = 0.79 * ns, padT = 0.5 * ns, padB = 0.54 * ns, '
          'gap = 0.25 * ns, uh = Math.max(2, 0.083 * ns), R = 0.29 * ns; '
          f'var mw = thisComp.width * {CONTROL.format("Max Width", "Slider")} / 100 - padL - padR; '
          'var f = Math.min(1, mw / Math.max(r0.width, 1)), g = Math.min(1, mw / Math.max(r1.width, 1)); '
          'var tr = {left: r0.left * f, top: r0.top * f, width: r0.width * f, height: r0.height * f}; '
          'var sr = {left: r1.left * g, top: r1.top * g, width: r1.width * g, height: r1.height * g}; '
          'var TW = Math.max(tr.width, hasRole ? sr.width : 0); var CW = padL + TW + padR; '
          'var CH = padT + tr.height + gap + uh + (hasRole ? gap + sr.height : 0) + padB; var L = P[0], T = P[1] - CH; '
          'var uy = T + padT + tr.height + gap; ')
# Timing: card up 0.1-0.6, name 0.26-0.71, underline 0.42-0.92, role 0.56-1.01; out: down 24 px and fade, d-0.5 to d-0.15.
MOVE = "var dy = 60 * (1 - e(0.1, 0.6)) + 24 * out; var fade = e(0.1, 0.6) * (1 - out); "
RECT = "contents/group/contents/rect"


def build(cli, variant, workdir):
    (w, h), name_size, role_size, position, max_width = VARIANTS[variant]
    p = Project(cli, workdir / f"dark_card_{variant}.ecproj", COMP, w, h, FPS, DURATION)
    p.run(("layer.newShape", {"kind": "rect", "name": "Card", "size": [100, 100], "fill": CARD}),
          ("layer.newShape", {"kind": "rect", "name": "Underline", "size": [100, 4], "fill": ACCENT}),
          ("layer.newText", {"text": NAME, "name": "Name", "font": FONT, "style": "Bold", "size": name_size, "fill": NAME_COLOUR, "justify": "left"}),
          ("layer.newText", {"text": ROLE, "name": "Role", "font": FONT, "style": "Regular", "size": role_size, "fill": ROLE_COLOUR, "justify": "left"}),
          ("layer.newNull", {"name": "Controls"}))
    T = time_js()
    path = p.add_controls("Controls", [("Position", "Point Control", position), ("Max Width", "Slider Control", max_width),
                                       ("Accent", "Color Control", hex_colour(ACCENT)), ("Card Colour", "Color Control", hex_colour(CARD)),
                                       ("Name Colour", "Color Control", hex_colour(NAME_COLOUR)),
                                       ("Role Colour", "Color Control", hex_colour(ROLE_COLOUR)),
                                       ("Shadow", "Slider Control", SHADOW), ("Duration", "Slider Control", 5)])
    p.expression("Card", f"{RECT}/size", LAYOUT + "[CW, CH]")
    p.expression("Card", f"{RECT}/position", LAYOUT + T + MOVE + "[L + CW / 2, T + CH / 2 + dy]")
    p.expression("Card", f"{RECT}/roundness", LAYOUT + "R")
    p.expression("Underline", f"{RECT}/size", LAYOUT + T + "[Math.max(TW * e4(0.42, 0.92), 0.01), uh]")
    p.expression("Underline", f"{RECT}/position", LAYOUT + T + MOVE + "[L + padL + TW * e4(0.42, 0.92) / 2, uy + uh / 2 + dy]")
    p.expression("Underline", f"{RECT}/roundness", LAYOUT + "uh / 2")
    for name in ("Card", "Underline"):
        p.expression(name, "transform/position", "[0, 0, 0]")
        p.expression(name, "transform/anchor", "[0, 0, 0]")
        p.expression(name, "transform/opacity", T + MOVE + "100 * fade")
    p.expression("Card", "contents/group/contents/fill/color", CONTROL.format("Card Colour", "Color"))
    p.expression("Underline", "contents/group/contents/fill/color", CONTROL.format("Accent", "Color"))
    add_shadow(p, ["Card"], 1, 18, 50)
    add_text_colour(p, [("Name", "Name Colour"), ("Role", "Role Colour")])
    p.expression("Name", "transform/position", LAYOUT + T + MOVE + "[L + padL - tr.left, T + padT - tr.top + 14 * (1 - e(0.26, 0.71)) + dy, 0]")
    p.expression("Role", "transform/position", LAYOUT + T + MOVE + "[L + padL - sr.left, uy + uh + gap - sr.top + dy, 0]")
    p.expression("Name", "transform/scale", LAYOUT + "[f * 100, f * 100, 100]")
    p.expression("Role", "transform/scale", LAYOUT + "[g * 100, g * 100, 100]")
    p.expression("Name", "transform/opacity", T + "100 * e(0.26, 0.71) * (1 - out)")
    p.expression("Role", "transform/opacity", T + "100 * e(0.56, 1.01) * (1 - out)")
    expose(p, COMP, [("Name", "Name"), ("Role", "Role")], [("Name", "Name Font"), ("Role", "Role Font")], path,
           ("Position", "Max Width", "Accent", "Card Colour", "Name Colour", "Role Colour", "Shadow", "Duration"))
    out = p.export(HERE / "templates" / f"dark_card_{variant}.ectemplate", f"Dark Card Lower Third {variant}")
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
