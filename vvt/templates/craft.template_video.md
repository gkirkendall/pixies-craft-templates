# craft.template_video

Pixie's showreel of every craft template, at full size, in 16:9, 9:16 or both (the default). Each size is one
`craft.reel` attempt (`tools/craft_reel.py`): the spec from `build_showreel.py`, the video from `demo.py --full-size`,
`demo.py --check`, a poster frame and the chapter list (it fails unless there is one chapter per template). Then the
owner watches them and keeps them, or rejects them with a note; there is no rework round, since the reel follows the
repository: a fix goes in the templates (`PLAN_showreel_20.md`).

Parameters: `which` (`showreel`), `sizes` (`["16x9", "9x16"]` by default). Studio-only: see `../README.md`.
