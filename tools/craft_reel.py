#!/usr/bin/env python3
"""Make one of Pixie's template videos at full size, for VVT's craft.reel task (vibevidturbo/PLAN_template_videos.md).

  python3 tools/craft_reel.py --which showreel --size 16x9 --footage DIR --music DIR --effectcraft-cli CLI --out DIR
  python3 tools/craft_reel.py ... --only locator basic          # a test reel of two templates (about a minute)

Runs build_showreel.py for the spec, demo.py for the video at full frame size (1920x1080 or 1080x1920), and demo.py --check on
the result. Writes into --out: spec.json (the spec), reel.mp4, reel_poster.jpg and chapters.txt (one line per template, for the
video's description). A full showreel must have one chapter per template (PLAN_showreel_20.md step 5: "as long as the final
videos show all the templates"), or it fails. Only `--which showreel` is offered for now; a template's own reel is a later request.
"""
import argparse
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
MAX_SECONDS = 600   # the --check limit for a full showreel (about 5 minutes today)


def commands(a, out, python=sys.executable):
    """The three runs, in order: the spec, the video, the check."""
    spec, video = out / "spec.json", out / "reel.mp4"
    build = [python, str(TOOLS / "build_showreel.py"), "--size", a.size, "--check-repeats", "--out", str(spec)]
    if a.only:
        build += ["--only", *a.only]
    make = [python, str(TOOLS / "demo.py"), str(spec), "--footage", str(a.footage), "--music", str(a.music),
            "--effectcraft-cli", a.effectcraft_cli, "--full-size", "--out", str(video)]
    check = [python, str(TOOLS / "demo.py"), "--check", str(video), "--full-size", "--max-seconds", str(MAX_SECONDS)]
    return build, make, check


def chapter_lines(build_output):
    """The chapter lines build_showreel.py prints after "Chapters"."""
    lines = build_output.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("Chapters"):
            return [l for l in lines[i + 1:] if l.strip()]
    return []


def templates_in_order():
    sys.path.insert(0, str(TOOLS))
    import build_showreel
    return [k for k, _ in build_showreel.ORDER]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--which", required=True, help="showreel (a template's own reel is not offered yet)")
    ap.add_argument("--size", required=True, choices=["16x9", "9x16"])
    ap.add_argument("--footage", required=True, type=pathlib.Path, help="the footage folder (australia/, scotland/ in it)")
    ap.add_argument("--music", required=True, type=pathlib.Path, help="the folder holding the showreel's track")
    ap.add_argument("--effectcraft-cli", required=True)
    ap.add_argument("--out", required=True, type=pathlib.Path, help="the folder the files are written to")
    ap.add_argument("--only", nargs="+", metavar="KEY", help="a test reel of these templates only")
    a = ap.parse_args()
    if a.which != "showreel":
        sys.exit(f"--which {a.which!r}: only showreel is offered for now")
    for name, folder in (("--footage", a.footage), ("--music", a.music)):
        if not folder.is_dir():
            sys.exit(f"{name} {folder}: no such folder")
    out = a.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    build, make, check = commands(a, out)

    r = subprocess.run(build, capture_output=True, text=True)
    sys.stdout.write(r.stdout)
    sys.stderr.write(r.stderr)
    if r.returncode:
        sys.exit(f"build_showreel.py failed ({r.returncode})")
    chapters = chapter_lines(r.stdout)
    if not a.only:
        want = len(templates_in_order())
        if len(chapters) != want:
            sys.exit(f"the showreel has {len(chapters)} chapters, not one for each of the {want} templates")
    (out / "chapters.txt").write_text("\n".join(chapters) + ("\n" if chapters else ""))

    for cmd, what in ((make, "demo.py"), (check, "demo.py --check")):
        sys.stdout.flush()
        if subprocess.run(cmd).returncode:
            sys.exit(f"{what} failed")
    for name in ("reel.mp4", "reel_poster.jpg", "chapters.txt", "spec.json"):
        if not (out / name).is_file():
            sys.exit(f"{name} was not written")
    print(f"{out / 'reel.mp4'}: {len(chapters)} chapters")


if __name__ == "__main__":
    main()
