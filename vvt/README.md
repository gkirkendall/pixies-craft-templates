# Pixie's VVT module and template (studio-only)

`modules/craft.yaml` (task `craft.reel`, the program `tools/craft_reel.py`) and `templates/craft.template_video.yaml`
make Pixie's showreel through VVT, so Tomo can make it in the owner's studio
(`vibevidturbo/PLAN_template_videos.md`, `PLAN_showreel_20.md` step 3). They are Pixie's own videos, so these files are
never part of VVT's `content/`: a creator's studio has them on disk (in its copy of this repo) but never loads them,
and could not run them without the footage and music folders.

## Load them into the owner's studio (once, and again after either file changes)

With the studio stopped, from `~/projects/vatrium`:

```
vatrium-studio-runtime/bin/vvt-server init --db-path=vatrium-studio-runtime/data/vvt-home/vvt.db \
  --load=vatrium-studio-runtime/craft-templates/vvt
```

Loading again changes nothing; a changed template becomes its next version; a changed module needs a new `version:`.

The template's description says it is loaded only in Pixie's studio: an earlier wording ("not a template for
creators") made Tomo refuse the owner (2026-12-11).

## What the studio's worker needs

The studio starts it with these (`studio-rs --vvt-worker-folder`):

- `--craft-templates=<runtime>/craft-templates` (already passed) and the studio's `--effectcraft-cli`;
- `--folder=craft_footage=$HOME/projects/craft-templates-footage` (`australia/`, `scotland/`; only on the owner's Mac);
- `--folder=craft_music=$HOME/projects/mpt-local-motion/tests/m0/music` (the track's licence forbids redistributing it);
- `--program=craft-python=<runtime>/python/bin/python3` (the studio's venv with Pillow).

A step waits ("no worker has …") until a worker with those folders is connected.

## Test without VVT

```
caffeinate -i -s python3 tools/craft_reel.py --which showreel --size 16x9 --only locator basic \
  --footage ~/projects/craft-templates-footage --music ~/projects/mpt-local-motion/tests/m0/music \
  --effectcraft-cli <studio>/bin/effectcraft-cli --out /tmp/reel-test
```

Tests: `python3 tools/tests/test_craft_reel.py` (free, nothing renders).
