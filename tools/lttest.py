"""The shared test for the LT3 lower thirds (PLAN.md, LT3). Each template's tests/run.py describes its differences and calls run().

  from lttest import run
  run(__file__, upper_name=False, upper_role=False, shadow=True, accent_min=200)

Renders single transparent frames (shadow off where there is a Shadow control) in both sizes and checks:
  - text: the name and the role, each rendered alone, read back (tesseract), in capitals where the template shows them so (a fuzzy match, 90 %:
    small mono tags and condensed capitals cost tesseract a letter now and then);
  - place: the drawing's bottom-left corner sits on Position (within 12 px: the font's side bearings, a descender);
  - no role: still drawn, smaller, still on Position;
  - a long name and role (examples/long.values.json) fit Max Width;
  - timing: nothing at 0 s, all in by 2 s, nothing on the last frame;
  - Accent: a bright green accent draws at least accent_min green pixels at accent_at seconds;
  - Shadow (when there is one) draws dark pixels round the drawing;
  - fonts (tools/fontcheck.py, swapping in Inter Bold, as several defaults are Montserrat Bold): Name Font and Role Font each take any font and reach only their own text;
  - Duration 3 renders a 3 s clip.
Results and a contact sheet go to tests/out/.
"""
import argparse
import difflib
import json
import pathlib
import subprocess
import sys

from PIL import Image, ImageDraw, ImageOps

from fontcheck import font_checks

FRAMES = {"16x9": (1920, 1080), "9x16": (1080, 1920)}
PEAK, SIDE, DESCENDER = 2.0, 12, 16
GREEN = "#00ff00"


def _run(cmd):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"failed: {' '.join(map(str, cmd))}\n{r.stderr or r.stdout}")
    return r


def _ocr(png, out):
    """The text tesseract reads in the drawing: laid over mid grey, stretched to full contrast, enlarged to about 150 px of
    height, then read as one line and as a block, plain, with black and white swapped, and cut down to only its light or only its dark
    lettering (a card's edge and the grey round it confuse tesseract); every reading is returned, and the caller keeps the best."""
    im = Image.open(png).convert("RGBA")
    box = im.getchannel("A").getbbox()
    if box is None:
        return [""]
    bg = Image.new("RGBA", im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    raw = bg.convert("L").crop((box[0] - 20, box[1] - 20, box[2] + 20, box[3] + 20))
    g = ImageOps.autocontrast(raw)
    k = max(1, round(150 / g.height))
    g = g.resize((g.width * k, g.height * k))
    light = raw.point(lambda v: 0 if v > 170 else 255)   # light lettering only, as black on white (a card's edge drops out)
    dark = raw.point(lambda v: 0 if v < 115 else 255)    # dark lettering only (on a white card or a coloured tag)
    reads = []
    for n, img in enumerate((g, ImageOps.invert(g), light.resize((raw.width * 3, raw.height * 3)), dark.resize((raw.width * 3, raw.height * 3)))):
        src = out / f"{png.stem}.ocr{n}.png"
        img.save(src)
        for psm in ("7", "6"):
            try:
                reads.append(_run(["tesseract", src, "-", "--psm", psm]).stdout)
            except FileNotFoundError:
                sys.exit("tesseract is needed to read the text back: brew install tesseract")
    return reads


def _like(got, want):
    norm = lambda s: "".join(ch for ch in s.lower() if ch.isalnum())
    return difflib.SequenceMatcher(None, norm(got), norm(want)).ratio()


def run(test_file, upper_name=False, upper_role=False, accent_min=200, accent_at=PEAK):
    here = pathlib.Path(test_file).resolve().parent
    template = here.parent
    root = next(p for p in template.parents if (p / "tools" / "render.py").is_file())
    out = here / "out"
    manifest = json.loads((template / "template.json").read_text())
    controls = {c["name"]: c for c in manifest["controls"]}
    shadow = "Shadow" in controls
    base = {"Shadow": 0} if shadow else {}
    long = json.loads((template / "examples" / "long.values.json").read_text())
    pos9 = json.loads("[" + controls["Position"]["description"].split("(9x16: [")[1].split("]")[0] + "]")
    mw9 = float(controls["Max Width"]["description"].split("(9x16: ")[1].split(")")[0])
    position = {"16x9": controls["Position"]["default"], "9x16": pos9}
    max_width = {"16x9": controls["Max Width"]["default"], "9x16": mw9}

    ap = argparse.ArgumentParser(description=f"Test for {manifest['name']}.")
    ap.add_argument("--effectcraft-cli", default="effectcraft-cli")
    a = ap.parse_args()
    out.mkdir(parents=True, exist_ok=True)
    results, sheet = [], []

    def check(name, ok, detail):
        results.append(bool(ok))
        print(("PASS " if ok else "FAIL ") + name + ": " + detail)

    def frame(variant, values, t, tag):
        vfile = out / f"{tag}.values.json"
        vfile.write_text(json.dumps(values))
        png = out / f"{tag}.png"
        _run([sys.executable, root / "tools" / "render.py", template, "--variant", variant, "--values", vfile, "--out", png,
              "--frame", f"{t:.4f}", "--effectcraft-cli", a.effectcraft_cli])
        return Image.open(png).convert("RGBA")

    def on_position(box, variant):
        px, py = position[variant]
        return abs(box[0] - px) <= SIDE and -SIDE <= box[3] - py <= DESCENDER

    def thumb(tag, im, variant):
        t = Image.new("RGBA", im.size, (60, 75, 90, 255))
        t.alpha_composite(im)
        t = t.convert("RGB")
        px, py = position[variant]
        w, h = im.size
        t = t.crop((0, max(0, py - h // 4), w if variant == "9x16" else w // 2, min(h, py + 60)))
        t.thumbnail((480, 300))
        sheet.append((tag, t))

    name, role = controls["Name"]["default"], controls["Role"]["default"]
    want = {"Name": name.upper() if upper_name else name, "Role": role.upper() if upper_role else role}
    for variant, (W, H) in FRAMES.items():
        for text, other in (("Name", "Role"), ("Role", "Name")):   # each text alone, so one can't hide the other
            tag = f"{variant}_{text.lower()}_alone"
            frame(variant, dict(base, **{other: ""}), PEAK, tag)
            got = max(_ocr(out / f"{tag}.png", out), key=lambda g: _like(g, want[text]))
            r = _like(got, want[text])
            check(f"{tag} text", r >= 0.9, f"read {' '.join(got.split())!r} ({r:.0%} like {want[text]!r})")
        tag = f"{variant}_default"
        im = frame(variant, base, PEAK, tag)
        box = im.getchannel("A").getbbox()
        check(f"{tag} place", box and on_position(box, variant), f"drawn {box}; Position {position[variant]}")
        thumb(tag, im, variant)
        tag = f"{variant}_no_role"
        im2 = frame(variant, dict(base, Role=""), PEAK, tag)
        box2 = im2.getchannel("A").getbbox()
        check(f"{tag}", box2 and on_position(box2, variant) and (box2[3] - box2[1]) < (box[3] - box[1]),
              f"drawn {box2}, height {box2 and box2[3] - box2[1]} (with role {box[3] - box[1]})")
        thumb(tag, im2, variant)
        tag = f"{variant}_long"
        im3 = frame(variant, dict(base, **long), PEAK, tag)
        box3 = im3.getchannel("A").getbbox()
        limit = W * max_width[variant] / 100
        check(f"{tag} fits Max Width", box3 and box3[2] - box3[0] <= limit + 8, f"width {box3 and box3[2] - box3[0]} of {limit:.0f}")
        thumb(tag, im3, variant)

    first = frame("16x9", base, 0, "time_first").getchannel("A").getbbox()
    last = frame("16x9", base, 5 - 1 / 24, "time_last").getchannel("A").getbbox()
    check("nothing at 0 s", first is None, f"drawn {first}")
    check("nothing on the last frame", last is None, f"drawn {last}")
    im = frame("16x9", dict(base, Accent=GREEN), accent_at, "accent")
    green = sum(1 for p in im.getdata() if p[3] > 200 and p[1] > 200 and p[0] < 60 and p[2] < 60)
    check("Accent colours the accent", green >= accent_min, f"{green} green pixels (need {accent_min})")
    if shadow:
        im = frame("16x9", {}, PEAK, "shadow")
        dark = sum(1 for p in im.getdata() if 0 < p[3] < 250 and max(p[:3]) < 60)
        check("Shadow draws a shadow", dark > 500, f"{dark} soft dark pixels")
    def still(values, tag):
        return frame("16x9", dict(base, **values), PEAK, tag)
    for n, ok, detail in font_checks(still, {"Name Font": ["Name"], "Role Font": ["Role"]}, other="Inter Bold"):
        check(n, ok, detail)
    vfile = out / "duration.values.json"
    vfile.write_text(json.dumps({"Duration": 3}))
    clip = out / "duration.mov"
    _run([sys.executable, root / "tools" / "render.py", template, "--variant", "16x9", "--values", vfile, "--out", clip,
          "--effectcraft-cli", a.effectcraft_cli])
    seconds = float(_run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip]).stdout.strip())
    check("Duration sets the clip length", abs(seconds - 3) <= 0.05, f"Duration 3 rendered {seconds:.2f} s")

    s = Image.new("RGB", (2 * 490 + 10, ((len(sheet) + 1) // 2) * 330 + 10), "white")
    for i, (tag, t) in enumerate(sheet):
        x, y = 10 + (i % 2) * 490, 10 + (i // 2) * 330
        s.paste(t, (x, y + 20))
        ImageDraw.Draw(s).text((x, y + 4), tag, fill=(0, 0, 0))
    s.save(out / "sheet.png")
    print(f"\n{sum(results)} of {len(results)} checks pass; sheet {out / 'sheet.png'}")
    sys.exit(0 if all(results) else 1)
