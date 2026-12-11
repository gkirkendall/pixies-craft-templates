"""Shared pieces for the lower-third builds (LT3 in PLAN.md): timing functions, the Controls layer, text colour and shadow, and
exposing the controls. Each template's build/build.py keeps its own layout and motion; this only saves repeating the plumbing.

  from ltbuild import CONTROL, time_js, add_text_colour, add_shadow, expose
"""
from ecbuild import hex_colour

CONTROL = 'thisComp.layer("Controls").effect("{}")("{}")'


def time_js(out_start=0.5, out_end=0.15):
    """Expression prelude: d (the Duration control) and easing functions, each 0 → 1 between times a and b (seconds).
    e: ease out (cubic); e4: ease out (quartic, snappier); o: ease in (quadratic); io: ease in and out; bk: ease out with an
    overshoot s (GSAP's back.out(s)). `out` is the exit's progress, from d - out_start to d - out_end, eased in."""
    return (f'var d = {CONTROL.format("Duration", "Slider")}; '
            'function cl(a, b) { return Math.min(Math.max((time - a) / (b - a), 0), 1); } '
            'function e(a, b) { var x = cl(a, b); return 1 - Math.pow(1 - x, 3); } '
            'function e4(a, b) { var x = cl(a, b); return 1 - Math.pow(1 - x, 4); } '
            'function o(a, b) { var x = cl(a, b); return x * x; } '
            'function io(a, b) { var x = cl(a, b); return x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2; } '
            'function bk(a, b, s) { var x = cl(a, b) - 1; return 1 + (s + 1) * x * x * x + s * x * x; } '
            f'var out = o(d - {out_start}, d - {out_end}); ')


def add_text_colour(p, pairs):
    """Colour text layers from Color controls with an ec.generate.fill effect (SKILL.md: not a fill expression on the text).
    pairs: [(layer, control name)]. The fill becomes the layer's first effect."""
    p.run(("effect.apply", {"effect": "ec.generate.fill", "layers": [layer for layer, _ in pairs]}))
    for layer, control in pairs:
        p.expression(layer, "effects/#1/color", CONTROL.format(control, "Color"))


def add_shadow(p, layers, index, distance, softness, colour="#000000", control="Shadow"):
    """A drop shadow on each layer, its opacity from the Shadow slider (0 turns it off; the tests do). index: the effect's
    number on those layers (2 when a text fill came first)."""
    p.run(("effect.apply", {"effect": "ec.perspective.dropshadow", "layers": list(layers)}))
    for layer in layers:
        p.set(layer, f"effects/#{index}/color", hex_colour(colour))
        p.set(layer, f"effects/#{index}/direction", 180)
        p.set(layer, f"effects/#{index}/distance", distance)
        p.set(layer, f"effects/#{index}/softness", softness)
        p.expression(layer, f"effects/#{index}/opacity", CONTROL.format(control, "Slider"))


def expose(p, comp, texts, fonts, control_paths, control_names):
    """Essential Graphics: texts [(layer, name)], fonts [(layer, name)], then the Controls layer's controls in the given order."""
    p.run(("essential.setPrimary", {"comp": comp}),
          *[("essential.addProperty", {"comp": comp, "layer": layer, "path": "text/sourceText", "name": name}) for layer, name in texts],
          *[("essential.addProperty", {"comp": comp, "layer": layer, "path": "text/sourceText", "name": name, "as": "font"})
            for layer, name in fonts],
          *[("essential.addProperty", {"comp": comp, "layer": "Controls", "path": control_paths[n], "name": n}) for n in control_names])
