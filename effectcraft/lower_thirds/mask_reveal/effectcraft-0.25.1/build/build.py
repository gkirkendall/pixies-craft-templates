#!/usr/bin/env python3
"""Build the Mask Reveal Lower Third templates (templates/mask_reveal_<variant>.ectemplate) with EffectCraft's command-line tool.

  python3 effectcraft/lower_thirds/mask_reveal/effectcraft-0.25.1/build/build.py [--variant 16x9] [--effectcraft-cli PATH]

No card: a thin accent bar sweeps across from left to right and the heavy name is revealed just behind it (a track matte that
grows with the bar), then the role fades up under the name. Before Duration the role fades and the name wipes away to the right.
Both texts carry a soft shadow for bright footage. A line wider than Max Width shrinks. Position is the role's bottom-left corner.
Look and motion after Hyperframes' "lt-mask-reveal" (Apache-2.0), rebuilt; nothing copied.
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

COMP = "Mask Reveal Lower Third"
FPS, DURATION = 24, 60
VARIANTS = {"16x9": ((1920, 1080), 72, 28, [130, 958], 60), "9x16": ((1080, 1920), 80, 32, [60, 1640], 80)}
NAME, ROLE, FONT = "Alex Rivera", "Wildlife Photographer", "Montserrat"
ACCENT, NAME_COLOUR, ROLE_COLOUR, SHADOW = "#ffd23f", "#ffffff", "#e7eaf0", 45
# Layout from the name's font size (ns): the name box (top ny), the role under it ending on Position, the sweep bar (width sw)
# spanning the name's height plus a margin m, and the matte band around the name (room for the shadow).
LAYOUT = (f'var P = {CONTROL.format("Position", "Point")}; var nl = thisComp.layer("Name"), rl = thisComp.layer("Role"); '
          'var r0 = nl.sourceRectAtTime(time, false), r1 = rl.sourceRectAtTime(time, false); var hasRole = r1.width >= 1; '
          'var ns = nl.text.sourceText.style.fontSize; var gap = 0.2 * ns, sw = Math.max(4, 0.11 * ns), m = 0.05 * ns; '
          f'var mw = thisComp.width * {CONTROL.format("Max Width", "Slider")} / 100; '
          'var f = Math.min(1, mw / Math.max(r0.width, 1)), g = Math.min(1, mw / Math.max(r1.width, 1)); '
          'var tr = {left: r0.left * f, top: r0.top * f, width: r0.width * f, height: r0.height * f}; '
          'var sr = {left: r1.left * g, top: r1.top * g, width: r1.width * g, height: r1.height * g}; '
          'var L = P[0]; var ry = P[1] - (hasRole ? sr.height : 0); var ny = (hasRole ? ry - gap : P[1]) - tr.height; ')
# Timing: the bar fades in 0.1-0.22 and crosses 0.12-0.67 (ease in and out); the name's matte edge rides under the bar's centre; the
# bar fades 0.6-0.75; the role rises 14 px and fades in 0.55-1.05; out: role fades d-0.55 to d-0.25, the name's matte closes
# from the left d-0.5 to d-0.1.
TIME = time_js(0.5, 0.1)
REVEAL = "var k = io(0.12, 0.67); var x1 = k <= 0 ? L : k >= 1 ? L + tr.width + ns : L + (tr.width - sw) * k + sw / 2, x0 = L + (tr.width + ns) * out; var vw = Math.max(x1 - x0, 0.01); "
RECT = "contents/group/contents/rect"


def build(cli, variant, workdir):
    (w, h), name_size, role_size, position, max_width = VARIANTS[variant]
    p = Project(cli, workdir / f"mask_reveal_{variant}.ecproj", COMP, w, h, FPS, DURATION)
    # Layer order matters for the matte: "Name Mask" sits directly above "Name".
    p.run(("layer.newText", {"text": ROLE, "name": "Role", "font": FONT, "style": "Medium", "size": role_size,
                             "fill": ROLE_COLOUR, "justify": "left"}),
          ("layer.newText", {"text": NAME, "name": "Name", "font": FONT, "style": "Black", "size": name_size,
                             "fill": NAME_COLOUR, "justify": "left"}),
          ("layer.newShape", {"kind": "rect", "name": "Name Mask", "size": [100, 100], "fill": "#ffffff"}),
          ("layer.newShape", {"kind": "rect", "name": "Sweep", "size": [8, 100], "fill": ACCENT}),
          ("layer.newNull", {"name": "Controls"}))
    path = p.add_controls("Controls", [("Position", "Point Control", position), ("Max Width", "Slider Control", max_width),
                                       ("Accent", "Color Control", hex_colour(ACCENT)),
                                       ("Name Colour", "Color Control", hex_colour(NAME_COLOUR)),
                                       ("Role Colour", "Color Control", hex_colour(ROLE_COLOUR)),
                                       ("Shadow", "Slider Control", SHADOW), ("Duration", "Slider Control", 5)])
    p.expression("Name Mask", f"{RECT}/size", LAYOUT + TIME + REVEAL + "[vw, tr.height + 2 * ns]")
    p.expression("Name Mask", f"{RECT}/position", LAYOUT + TIME + REVEAL + "[x0 + vw / 2, ny + tr.height / 2]")
    p.expression("Sweep", f"{RECT}/size", LAYOUT + "[sw, tr.height + 2 * m]")
    p.expression("Sweep", f"{RECT}/position", LAYOUT + TIME + "[L + sw / 2 + (tr.width - sw) * io(0.12, 0.67), ny + tr.height / 2]")
    p.expression("Sweep", "transform/opacity", TIME + "100 * e(0.1, 0.22) * (1 - e(0.6, 0.75))")
    for name in ("Name Mask", "Sweep"):
        p.expression(name, "transform/position", "[0, 0, 0]")
        p.expression(name, "transform/anchor", "[0, 0, 0]")
    p.expression("Sweep", "contents/group/contents/fill/color", CONTROL.format("Accent", "Color"))
    p.run(("layer.setTrackMatte", {"layer": "Name", "matte": "Name Mask", "kind": "alpha"}))
    add_text_colour(p, [("Name", "Name Colour"), ("Role", "Role Colour")])
    add_shadow(p, ["Name", "Role"], 2, 3, 20)
    p.expression("Name", "transform/position", LAYOUT + "[L - tr.left, ny - tr.top, 0]")
    p.expression("Name", "transform/scale", LAYOUT + "[f * 100, f * 100, 100]")
    p.expression("Role", "transform/position", LAYOUT + TIME + "[L - sr.left, ry - sr.top + 14 * (1 - e(0.55, 1.05)), 0]")
    p.expression("Role", "transform/scale", LAYOUT + "[g * 100, g * 100, 100]")
    p.expression("Role", "transform/opacity", TIME + "100 * e(0.55, 1.05) * (1 - o(d - 0.55, d - 0.25))")
    expose(p, COMP, [("Name", "Name"), ("Role", "Role")], [("Name", "Name Font"), ("Role", "Role Font")], path,
           ("Position", "Max Width", "Accent", "Name Colour", "Role Colour", "Shadow", "Duration"))
    out = p.export(HERE / "templates" / f"mask_reveal_{variant}.ectemplate", f"Mask Reveal Lower Third {variant}")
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
