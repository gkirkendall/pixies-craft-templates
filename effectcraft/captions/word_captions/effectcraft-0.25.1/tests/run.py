#!/usr/bin/env python3
"""Test for Word Captions. Free: no GPU; reads the text back with tesseract (brew install tesseract).

  python3 effectcraft/captions/word_captions/effectcraft-0.25.1/tests/run.py --effectcraft-cli PATH

Renders single transparent frames (Shadow 0 unless the case is about the shadow) of the default Words and checks:
  - each style in both sizes, at 3.2 s ("limestone" being spoken): the line reads back (Slam: the spoken word alone);
  - the spoken word is the one picked out: with the accents bright green, the green area holds the spoken word (Pill,
    Highlight), the words spoken so far (Gradient) or the emphasis word (Editorial, at 5.0 s); Editorial's unspoken words are dimmer;
  - the lines: Pill read at 1.1, 2.0 and 5.0 s gives the expected lines (4 words per line, a new line after . ! ?; 9x16: 2);
    Words Per Line 2 on 16x9 gives two-word lines;
  - place: 16x9 centred on Position; 9x16 inside the phone-safe area (left of the Shorts buttons, above the channel row);
  - timing: every style draws nothing before the first word (0.2 s) or after the last (6.3 s);
  - long words (examples/long.values.json) shrink to fit Max Width; Size 150 draws a short line larger;
  - Shadow draws a shadow; Font changes the sans styles and not Editorial, Serif Font the reverse;
  - Duration 3 renders a 3 s clip.
Results and a contact sheet go to tests/out/.
"""
import argparse
import json
import pathlib
import subprocess
import sys

from PIL import Image, ImageChops, ImageDraw

HERE = pathlib.Path(__file__).resolve().parent
TEMPLATE = HERE.parent
ROOT = next(p for p in TEMPLATE.parents if (p / "tools" / "render.py").is_file())
sys.path.insert(0, str(ROOT / "tools"))
from lttest import _like, _ocr  # noqa: E402

OUT = HERE / "out"
GREEN = "#00ff00"
STYLES = ["Pill", "Highlight", "Slam", "Editorial", "Gradient"]
NOW = 3.2   # "limestone" (3.10-3.70) is being spoken
LINE = {"16x9": "Twelve limestone giants rise", "9x16": "Twelve limestone"}
LINES = {"16x9": {1.1: "Welcome to the Great", 2.0: "Ocean Road.", 5.0: "from the Southern Ocean."},
         "9x16": {1.1: "the Great", 2.0: "Ocean Road.", 5.0: "Southern Ocean."}}
FRAMES = {"16x9": (1920, 1080), "9x16": (1080, 1920)}

ap = argparse.ArgumentParser(description="Test for Word Captions.")
ap.add_argument("--effectcraft-cli", default="effectcraft-cli")
a = ap.parse_args()
OUT.mkdir(parents=True, exist_ok=True)
results, sheet = [], []


def check(name, ok, detail):
    results.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + ": " + detail)


def run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"failed: {' '.join(map(str, cmd))}\n{r.stderr or r.stdout}")
    return r


def frame(variant, values, t, tag, shadow=False):
    values = dict({} if shadow else {"Shadow": 0}, **values)
    vfile = OUT / f"{tag}.values.json"
    vfile.write_text(json.dumps(values))
    png = OUT / f"{tag}.png"
    run([sys.executable, ROOT / "tools" / "render.py", TEMPLATE, "--variant", variant, "--values", vfile, "--out", png,
         "--frame", f"{t:.4f}", "--effectcraft-cli", a.effectcraft_cli])
    return Image.open(png).convert("RGBA")


def read(tag, want):
    """The best of tesseract's readings of a rendered frame, and how like want it is."""
    got = max(_ocr(OUT / f"{tag}.png", OUT), key=lambda g: _like(g, want))
    return " ".join(got.split()), _like(got, want)


def green_box(im):
    """The box of the bright green pixels (the accents set to GREEN)."""
    mask = im.point(lambda v: 0).convert("L")
    px = [(x, y) for y in range(0, im.height, 2) for x in range(0, im.width, 2)
          if (lambda p: p[3] > 200 and p[1] > 180 and p[0] < 90 and p[2] < 90)(im.getpixel((x, y)))]
    del mask
    if not px:
        return None
    xs, ys = [p[0] for p in px], [p[1] for p in px]
    return (min(xs), min(ys), max(xs) + 2, max(ys) + 2)


def read_inside(im, box, tag, want):
    """Read the words inside box only (the rest of the line cleared)."""
    part = Image.new("RGBA", im.size)
    part.paste(im.crop(box), box[:2])
    part.save(OUT / f"{tag}.png")
    return read(tag, want)


def thumb(tag, im):
    t = Image.new("RGBA", im.size, (60, 75, 90, 255))
    t.alpha_composite(im)
    box = im.getchannel("A").getbbox() or (0, 0, im.width, im.height)
    t = t.convert("RGB").crop((0, max(0, box[1] - 60), im.width, min(im.height, box[3] + 60)))
    t.thumbnail((480, 200))
    sheet.append((tag, t))


for variant, (W, H) in FRAMES.items():
    for style in STYLES:
        tag = f"{variant}_{style.lower()}"
        # Plain colours for reading: tesseract loses dark text on the yellow marker and letters inside the gradient.
        plain = {"Highlight": {"Accent 2": "#333333", "Spoken Colour": "#ffffff"}, "Gradient": {"Accent": "#ffffff", "Accent 2": "#ffffff"}}
        thumb(tag, frame(variant, {"Style": style}, NOW, tag + "_look"))
        im = frame(variant, dict(plain.get(style, {}), Style=style), NOW, tag)
        want = "LIMESTONE" if style == "Slam" else LINE[variant].upper() if style == "Pill" else LINE[variant]
        got, r = read(tag, want)
        check(f"{tag} text", r >= 0.85, f"read {got!r} ({r:.0%} like {want!r})")
    # The picked-out word, with the accents bright green.
    green = {"Accent": GREEN, "Accent 2": GREEN}
    for style, t, want in (("Pill", NOW, "LIMESTONE"), ("Highlight", NOW, "limestone"), ("Gradient", NOW, "Twelve limestone"),
                           ("Editorial", 5.0, "Southern")):
        tag = f"{variant}_{style.lower()}_green"
        im = frame(variant, dict(green, Style=style), t, tag)
        box = green_box(im)
        if box is None:
            check(f"{tag} picks out {want!r}", False, "no green drawn")
            continue
        if style in ("Pill", "Highlight"):   # the box: read the text standing on it
            got, r = read_inside(im, box, tag + "_inside", want)
        else:                                # coloured text: read only the green letters
            g = Image.new("RGBA", im.size)
            for y in range(box[1], box[3]):
                for x in range(box[0], box[2]):
                    p = im.getpixel((x, y))
                    if p[3] > 120 and p[1] > 150 and p[0] < 120 and p[2] < 120:
                        g.putpixel((x, y), (255, 255, 255, 255))
            g.save(OUT / f"{tag}_inside.png")
            got, r = read(tag + "_inside", want)
        check(f"{tag} picks out {want!r}", r >= 0.8, f"green {box} reads {got!r} ({r:.0%})")
    # A moment with words not yet spoken on the line (9x16: "Twelve" spoken, "limestone" not yet).
    im = frame(variant, {"Style": "Editorial"}, NOW if variant == "16x9" else 2.9, f"{variant}_editorial_dim")
    box = im.getchannel("A").getbbox()
    mid = (box[0] + box[2]) // 2
    alpha = lambda x0, x1: sum(im.getpixel((x, y))[3] for y in range(box[1], box[3]) for x in range(x0, x1, 2)) / max(1, (x1 - x0) // 2)
    left, right = alpha(box[0], mid), alpha(mid, box[2])
    check(f"{variant} Editorial dims unspoken words", right < 0.85 * left, f"right half {right:.0f} vs left {left:.0f} (alpha per column)")
    for t, want in LINES[variant].items():
        tag = f"{variant}_line_{t}"
        frame(variant, {"Style": "Pill"}, t, tag)
        got, r = read(tag, want.upper())
        check(f"{tag} line", r >= 0.85, f"read {got!r} ({r:.0%} like {want!r})")
    im = frame(variant, {"Style": "Pill"}, NOW, f"{variant}_place")
    box = im.getchannel("A").getbbox()
    if variant == "16x9":
        cx = (box[0] + box[2]) / 2
        check("16x9 centred on Position", abs(cx - 960) <= 20 and box[3] > 880 - 120 and box[1] < 880, f"drawn {box}")
    else:
        check("9x16 inside the phone-safe area", box[0] >= 0 and box[2] <= 0.83 * W and box[1] >= 0.085 * H and box[3] <= 0.80 * H,
              f"drawn {box}; right edge at most {0.83 * W:.0f}, bottom at most {0.80 * H:.0f}")
    im = frame(variant, dict(json.loads((TEMPLATE / "examples" / "long.values.json").read_text()), Style="Pill"), 0.5, f"{variant}_long")
    box = im.getchannel("A").getbbox()
    limit = W * (80 if variant == "16x9" else 62) / 100
    check(f"{variant} long words fit Max Width", box and box[2] - box[0] <= limit + 8, f"width {box and box[2] - box[0]} of {limit:.0f}")
    thumb(f"{variant}_long", im)

for style in STYLES:
    for t in (0.2, 6.3):
        box = frame("16x9", {"Style": style}, t, f"time_{style.lower()}_{t}").getchannel("A").getbbox()
        check(f"{style}: nothing at {t} s", box is None, f"drawn {box}")
frame("16x9", {"Style": "Pill", "Words Per Line": 2}, 1.1, "per_line_2")
got, r = read("per_line_2", "THE GREAT")
check("Words Per Line 2", r >= 0.85, f"read {got!r} ({r:.0%} like 'THE GREAT')")
# A short line ("Ocean Road."), so Size 150 stays inside Max Width.
small = frame("16x9", {"Style": "Highlight"}, 2.0, "size_100").getchannel("A").getbbox()
big = frame("16x9", {"Style": "Highlight", "Size": 150}, 2.0, "size_150").getchannel("A").getbbox()
check("Size 150 draws larger text", big[3] - big[1] > 1.3 * (small[3] - small[1]), f"height {big[3] - big[1]} vs {small[3] - small[1]}")
im = frame("16x9", {"Style": "Slam"}, NOW, "shadow", shadow=True)
dark = sum(1 for p in im.get_flattened_data() if 0 < p[3] < 250 and max(p[:3]) < 60)
check("Shadow draws a shadow", dark > 500, f"{dark} soft dark pixels")
for style, control, other, changes in (("Pill", "Font", "Inter Bold", True), ("Editorial", "Font", "Inter Bold", False),
                                       ("Editorial", "Serif Font", "Noto Serif Regular", True), ("Pill", "Serif Font", "Noto Serif Regular", False)):
    tag = f"font_{style.lower()}_{control.replace(' ', '_').lower()}"
    d = ImageChops.difference(frame("16x9", {"Style": style}, NOW, tag + "_a"), frame("16x9", {"Style": style, control: other}, NOW, tag + "_b"))
    box = d.getbbox(alpha_only=False)
    check(f"{control} {'changes' if changes else 'leaves'} {style}", (box is not None) == changes, f"{other} changes {box or 'nothing'}")
vfile = OUT / "duration.values.json"
vfile.write_text(json.dumps({"Duration": 3}))
clip = OUT / "duration.mov"
run([sys.executable, ROOT / "tools" / "render.py", TEMPLATE, "--variant", "16x9", "--values", vfile, "--out", clip, "--effectcraft-cli", a.effectcraft_cli])
seconds = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip]).stdout.strip())
check("Duration sets the clip length", abs(seconds - 3) <= 0.05, f"Duration 3 rendered {seconds:.2f} s")

s = Image.new("RGB", (2 * 490 + 10, ((len(sheet) + 1) // 2) * 230 + 10), "white")
for i, (tag, t) in enumerate(sheet):
    x, y = 10 + (i % 2) * 490, 10 + (i // 2) * 230
    s.paste(t, (x, y + 20))
    ImageDraw.Draw(s).text((x, y + 4), tag, fill=(0, 0, 0))
s.save(OUT / "sheet.png")
print(f"\n{sum(results)} of {len(results)} checks pass; sheet {OUT / 'sheet.png'}")
sys.exit(0 if all(results) else 1)
