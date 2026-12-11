#!/usr/bin/env python3
"""Test tools/craft_reel.py, the program behind VVT's craft.reel task (vibevidturbo/PLAN_template_videos.md). Free: nothing renders.

  python3 tools/tests/test_craft_reel.py

Checks the three commands it runs (spec, full-size video, check), the chapter parsing, that the full showreel names every
template, and that it refuses a --which other than showreel and a missing footage folder before running anything.
"""
import argparse
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import build_showreel  # noqa: E402
import craft_reel  # noqa: E402

results = []


def check(name, ok, detail=""):
    results.append(bool(ok))
    print(f"{'ok  ' if ok else 'FAIL'} {name}" + ("" if ok else f": {detail}"))


def run(*args):
    r = subprocess.run([sys.executable, ROOT / "tools" / "craft_reel.py", *map(str, args)], capture_output=True, text=True)
    return r.returncode, r.stdout, r.stderr


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        a = argparse.Namespace(size="9x16", only=None, footage=tmp / "f", music=tmp / "m", effectcraft_cli="ec")
        build, make, check_cmd = craft_reel.commands(a, tmp / "out", python="py")
        check("build: the size and the spec in --out", build[1:] == [str(ROOT / "tools" / "build_showreel.py"), "--size", "9x16",
                                                                 "--check-repeats", "--out", str(tmp / "out" / "spec.json")], build)
        check("make: full size into reel.mp4 with the footage, music and CLI",
              make[2] == str(tmp / "out" / "spec.json") and "--full-size" in make and make[-1] == str(tmp / "out" / "reel.mp4")
              and make[make.index("--footage") + 1] == str(tmp / "f") and make[make.index("--music") + 1] == str(tmp / "m")
              and make[make.index("--effectcraft-cli") + 1] == "ec", make)
        check("check: the finished video, full size, a showreel's length",
              check_cmd[2:4] == ["--check", str(tmp / "out" / "reel.mp4")] and "--full-size" in check_cmd
              and float(check_cmd[check_cmd.index("--max-seconds") + 1]) >= 300, check_cmd)
        a.only = ["locator", "basic"]
        build, _, _ = craft_reel.commands(a, tmp / "out", python="py")
        check("--only passes on", build[-3:] == ["--only", "locator", "basic"], build)

        out = "x: 63 shots, about 4:54\nChapters (check each against the video):\n0:00 Locator\n0:14 Route Leg\n"
        check("chapters parsed", craft_reel.chapter_lines(out) == ["0:00 Locator", "0:14 Route Leg"], craft_reel.chapter_lines(out))
        check("no chapters without the heading", craft_reel.chapter_lines("x: 3 shots") == [])
        card = {"card": "effectcraft/maps/locator", "values": {"file": "{work}/loc/locator04_9x16.values.json"}}
        same = [card, {"card": "effectcraft/maps/locator", "values": "{work}/b/locator04_9x16.values.json"}]
        try:
            build_showreel.check_repeats(same)
            caught = False
        except SystemExit as e:
            caught = "two shots in a row" in str(e)
        check("the repeat check catches one map card in two shots in a row (step 3b)", caught)
        check("all 20 templates are in the order", len(craft_reel.templates_in_order()) == 20 == len(build_showreel.ORDER))

        # The real spec of the full showreel names one chapter per template (no render: build_showreel.py only).
        r = subprocess.run([sys.executable, ROOT / "tools" / "build_showreel.py", "--size", "16x9", "--out", tmp / "s.json"],
                           capture_output=True, text=True)
        segs = __import__("json").loads((tmp / "s.json").read_text())["segments"]
        cards = [build_showreel.background(g) for g in segs if "card" in g]
        check("the Sydney Cove map appears once (step 3b)", cards.count("locator card locator04.values.json") == 1, cards)
        check("the full 16x9 showreel has 20 chapters", r.returncode == 0 and len(craft_reel.chapter_lines(r.stdout)) == 20, r.stdout[-400:])

        (tmp / "f").mkdir()
        (tmp / "m").mkdir()
        code, _, err = run("--which", "locator", "--size", "16x9", "--footage", tmp / "f", "--music", tmp / "m",
                           "--effectcraft-cli", "ec", "--out", tmp / "o1")
        check("refuses --which other than showreel", code != 0 and "only showreel" in err and not (tmp / "o1").exists(), err)
        code, _, err = run("--which", "showreel", "--size", "16x9", "--footage", tmp / "nope", "--music", tmp / "m",
                           "--effectcraft-cli", "ec", "--out", tmp / "o2")
        check("refuses a missing footage folder", code != 0 and "no such folder" in err and not (tmp / "o2").exists(), err)
    print(f"\n{sum(results)} of {len(results)} checks pass")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
