#!/usr/bin/env python3
"""Build the Clean Bar Lower Third templates (templates/clean_bar_<variant>.ectemplate) with EffectCraft's command-line tool.

  python3 effectcraft/lower_thirds/clean_bar/effectcraft-0.25.1/build/build.py [--variant 16x9] [--effectcraft-cli PATH]

A white card with rounded right corners and a soft shadow wipes open from the left, an accent tab on its left edge grows
downward, then the name and the role rise into place one after the other. Before Duration the card drops a little and fades.
The card fits the longer line; a line wider than Max Width shrinks. Position is the card's bottom-left corner.
Look and motion after Hyperframes' "lt-clean-bar" (Apache-2.0), rebuilt here; nothing of it is copied.
"""
import argparse
import pathlib
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parents[1]   # this version folder, e.g. <template>/effectcraft-0.25.1
ROOT = next(p for p in HERE.parents if (p / "tools" / "ecbuild.py").is_file())
sys.path.insert(0, str(ROOT / "tools"))
from ecbuild import Project, find_cli, hex_colour  # noqa: E402

COMP = "Clean Bar Lower Third"
FPS, DURATION = 24, 60   # tools/render.py renders up to the Duration value
# Per variant: frame size, name and role font sizes, default Position (the card's bottom-left corner) and Max Width (% of the frame width).
# 9x16: bottom left, above the Shorts channel row and left of the side buttons.
VARIANTS = {"16x9": ((1920, 1080), 52, 27, [120, 970], 60), "9x16": ((1080, 1920), 62, 33, [60, 1640], 75)}
NAME, ROLE, FONT = "Alex Rivera", "Wildlife Photographer", "Montserrat"
CARD, ACCENT, NAME_COLOUR, ROLE_COLOUR, SHADOW = "#ffffff", "#ff5a36", "#0f1115", "#5a6170", 18
CONTROL = 'thisComp.layer("Controls").effect("{}")("{}")'
# The layout, shared by every layer: the name and role boxes (each shrunk by f or g if wider than Max Width less the padding),
# padding, the tab's width and the corner radius from the name's font size (ns); the card (left L, top T, width CW, height CH)
# above and right of Position.
LAYOUT = (f'var P = {CONTROL.format("Position", "Point")}; var nl = thisComp.layer("Name"), rl = thisComp.layer("Role"); '
          'var r0 = nl.sourceRectAtTime(time, false), r1 = rl.sourceRectAtTime(time, false); var hasRole = r1.width >= 1; '
          'var ns = nl.text.sourceText.style.fontSize; var tab = 0.23 * ns, padL = 0.58 * ns, padR = 0.77 * ns, padT = 0.42 * ns, '
          'padB = 0.46 * ns, gap = 0.3 * ns, R = 0.3 * ns; '
          f'var mw = thisComp.width * {CONTROL.format("Max Width", "Slider")} / 100 - tab - padL - padR; '
          'var f = Math.min(1, mw / Math.max(r0.width, 1)), g = Math.min(1, mw / Math.max(r1.width, 1)); '
          'var tr = {left: r0.left * f, top: r0.top * f, width: r0.width * f, height: r0.height * f}; '
          'var sr = {left: r1.left * g, top: r1.top * g, width: r1.width * g, height: r1.height * g}; '
          'var CW = tab + padL + Math.max(tr.width, hasRole ? sr.width : 0) + padR; '
          'var CH = padT + tr.height + (hasRole ? gap + sr.height : 0) + padB; var L = P[0], T = P[1] - CH; ')
# Timing (seconds from the start; out: before Duration d): card wipe 0.1-0.65, tab 0.28-0.73, name 0.45-0.95, role 0.55-1.05 (after the card is 95 % open, so no text shows past its edge);
# out: everything drops 18 px and fades from d-0.5 to d-0.15. e(a, b) eases out 0 → 1 between a and b, o(a, b) eases in.
TIME = (f'var d = {CONTROL.format("Duration", "Slider")}; '
        'function e(a, b) { var x = Math.min(Math.max((time - a) / (b - a), 0), 1); return 1 - Math.pow(1 - x, 3); } '
        'function o(a, b) { var x = Math.min(Math.max((time - a) / (b - a), 0), 1); return x * x; } '
        'var out = o(d - 0.5, d - 0.15), drop = 18 * out; ')
RECT = "contents/group/contents/rect"


def build(cli, variant, workdir):
    (w, h), name_size, role_size, position, max_width = VARIANTS[variant]
    p = Project(cli, workdir / f"clean_bar_{variant}.ecproj", COMP, w, h, FPS, DURATION)
    p.run(("layer.newShape", {"kind": "rect", "name": "Card", "size": [100, 100], "fill": CARD}),
          ("layer.newShape", {"kind": "rect", "name": "Tab", "size": [100, 100], "fill": ACCENT}),
          ("layer.newText", {"text": NAME, "name": "Name", "font": FONT, "style": "Bold", "size": name_size, "fill": NAME_COLOUR,
                             "justify": "left"}),
          ("layer.newText", {"text": ROLE, "name": "Role", "font": FONT, "style": "Regular", "size": role_size,
                             "fill": ROLE_COLOUR, "justify": "left"}),
          ("layer.newNull", {"name": "Controls"}))
    path = p.add_controls("Controls", [("Position", "Point Control", position), ("Max Width", "Slider Control", max_width),
                                       ("Accent", "Color Control", hex_colour(ACCENT)),
                                       ("Card Colour", "Color Control", hex_colour(CARD)),
                                       ("Name Colour", "Color Control", hex_colour(NAME_COLOUR)),
                                       ("Role Colour", "Color Control", hex_colour(ROLE_COLOUR)),
                                       ("Shadow", "Slider Control", SHADOW), ("Duration", "Slider Control", 5)])
    # The card wipes open: its visible width grows to CW. The white body starts after the tab and has the rounded right corners;
    # the tab has the rounded left ones, so together they read as one card. The tab grows downward from the card's top.
    vis = "var k = e(0.1, 0.65); var VW = CW * k; "
    p.expression("Card", f"{RECT}/size", LAYOUT + TIME + vis + "[Math.max(VW - tab, 0.01), CH]")
    p.expression("Card", f"{RECT}/position", LAYOUT + TIME + vis + "[L + tab + Math.max(VW - tab, 0.01) / 2, T + CH / 2 + drop]")
    p.expression("Tab", f"{RECT}/size", LAYOUT + TIME + "var th = CH * e(0.28, 0.73); [tab, Math.max(th, 0.01)]")
    p.expression("Tab", f"{RECT}/position", LAYOUT + TIME + "var th = CH * e(0.28, 0.73); [L + tab / 2, T + th / 2 + drop]")
    p.set("Card", f"{RECT}/perCorner", True)
    p.set("Tab", f"{RECT}/perCorner", True)
    for corner in ("topRightRoundness", "bottomRightRoundness"):
        p.expression("Card", f"{RECT}/{corner}", LAYOUT + "Math.min(R, CH / 2)")
    for corner in ("topLeftRoundness", "bottomLeftRoundness"):
        p.expression("Tab", f"{RECT}/{corner}", LAYOUT + TIME + "Math.min(R, tab, CH * e(0.28, 0.73) / 2)")
    for name in ("Card", "Tab"):
        p.expression(name, "transform/position", "[0, 0, 0]")
        p.expression(name, "transform/anchor", "[0, 0, 0]")
        p.expression(name, "transform/opacity", TIME + "100 * (1 - out)")
    p.expression("Card", "contents/group/contents/fill/color", CONTROL.format("Card Colour", "Color"))
    p.expression("Tab", "contents/group/contents/fill/color", CONTROL.format("Accent", "Color"))
    # A soft shadow under the card; Shadow 0 turns it off (the tests do).
    p.run(("effect.apply", {"effect": "ec.perspective.dropshadow", "layers": ["Card"]}))
    p.set("Card", "effects/#1/color", hex_colour("#0f1115"))
    p.set("Card", "effects/#1/direction", 180)
    p.set("Card", "effects/#1/distance", 14)
    p.set("Card", "effects/#1/softness", 44)
    p.expression("Card", "effects/#1/opacity", CONTROL.format("Shadow", "Slider"))
    # The name and the role rise 22 px into place, the role 0.1 s after the name.
    p.run(("effect.apply", {"effect": "ec.generate.fill", "layers": ["Name", "Role"]}))
    p.expression("Name", "transform/position", LAYOUT + TIME + "[L + tab + padL - tr.left, T + padT - tr.top + 22 * (1 - e(0.45, 0.95)) + drop, 0]")
    p.expression("Role", "transform/position", LAYOUT + TIME + "[L + tab + padL - sr.left, T + padT + tr.height + gap - sr.top + 22 * (1 - e(0.55, 1.05)) + drop, 0]")
    p.expression("Name", "transform/scale", LAYOUT + "[f * 100, f * 100, 100]")
    p.expression("Role", "transform/scale", LAYOUT + "[g * 100, g * 100, 100]")
    p.expression("Name", "transform/opacity", TIME + "100 * e(0.45, 0.95) * (1 - out)")
    p.expression("Role", "transform/opacity", TIME + "100 * e(0.55, 1.05) * (1 - out)")
    p.expression("Name", "effects/#1/color", CONTROL.format("Name Colour", "Color"))
    p.expression("Role", "effects/#1/color", CONTROL.format("Role Colour", "Color"))
    p.run(("essential.setPrimary", {"comp": COMP}),
          ("essential.addProperty", {"comp": COMP, "layer": "Name", "path": "text/sourceText", "name": "Name"}),
          ("essential.addProperty", {"comp": COMP, "layer": "Role", "path": "text/sourceText", "name": "Role"}),
          ("essential.addProperty", {"comp": COMP, "layer": "Name", "path": "text/sourceText", "name": "Name Font", "as": "font"}),
          ("essential.addProperty", {"comp": COMP, "layer": "Role", "path": "text/sourceText", "name": "Role Font", "as": "font"}),
          *[("essential.addProperty", {"comp": COMP, "layer": "Controls", "path": path[n], "name": n})
            for n in ("Position", "Max Width", "Accent", "Card Colour", "Name Colour", "Role Colour", "Shadow", "Duration")])
    out = p.export(HERE / "templates" / f"clean_bar_{variant}.ectemplate", f"Clean Bar Lower Third {variant}")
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
