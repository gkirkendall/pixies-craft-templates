---
version: 0.6.1
status: APPROVED 2026-12-11 ("Approve PLAN_showreel_20.md")
---

# The new showreel, made by Tomo (16:9 and 9:16)

## What the owner asked (2026-12-11)

- "I would like Tomo to start creating the Pixie Template Videos, No supported verions of Effectcraft in the videos this
  time". Asked where: "The title page". Then about the outro: "possibly the outro as well".
- The first video: "13 Free Motion Templates for EffectCraft (Showreel, Vertical)" (YouTube `-0gY3-g0wYc`), "in 16:9
  and 9:16". "Change it to include the new effects".

## What was checked

- **Version text on the title page:** "For EffectCraft 0.13–0.25.1 (tested)" comes from `tools/demo.py` `title_page()`,
  on every reel that has a title page (the showreels, every template's own reel, the trip kit).
- **Version text on the outro:** none. `end_page()` shows the credits, three links (templates, ArtCraft,
  getartcraft.com/apps/effectcraft), the sponsor and the independent-project line. **Proposed: the outro stays as it is.**
  The owner's "possibly" is answered by this check; say if some other line should go.
- **Which effects are new:** the showreel (`tools/build_showreel.py` `ORDER`, `ORDER_9X16`) has the 13 templates of
  October. Seven lower thirds were added since, each with its own reel: Bold Block, Clean Bar, Dark Card, Kicker Name,
  Mask Reveal, Side Rule, Soft Pill. The new showreel has **20 templates** (Word Captions is a pro template and stays out).
- **Length:** today's showreels run 200 s (16:9) and 201.5 s (9:16). With 20 templates at about 14 s each they will run
  about 5 minutes. The 9:16 one is already laid out for the YouTube watch page (8–85% band), which is right for a vertical
  video over 3 minutes.
- **Tomo cannot make it today:** Tomo works only through the studio's VVT tools, and `demo.py` is not one of them.

## The steps

1. **The title page loses the version line** (`tools/demo.py`): the line "For EffectCraft … (tested)" is removed; the
   EffectCraft links stay. The title page's layout closes up the gap. Applies to every reel made from now on; the reels
   already published are not re-made by this step. The tests that read the title page (`tools/tests/test_pages.py`,
   OCR) are updated.
2. **The showreel order takes the seven new lower thirds**, in both orders, after the existing lower thirds, so the
   lower thirds stay one chapter group. The 9:16 order still opens on the lower thirds (frame 0 names the video). The
   title page's count is computed ("20 free motion templates"). Each template keeps its own reel's shots.
2b. **More photos, so the showreel isn't repetitive** (owner, 2026-12-11: "To keep it from getting too repetitive";
   added after approval, waiting for the owner's yes). Today 63 shots share the seven Australia photos: Uluru 17 times,
   Tjoritja 14, Sydney Cove 13. **The photos (owner, 2026-12-11):** 20 of the owner's Scotland photos in
   `~/projects/craft-templates-footage/scotland/` (castles, churches, standing stones, a rainbow, landscapes, two church
   interiors; 17 landscape, 3 portrait), each with its Live Photo original in a `Photos (n)` folder (not used). The
   showreel uses the JPGs.
   **People removed from the five the owner marked** (`*_remove_people.jpg`: IMG_4688, 4762, 4768, 4791, 4795), by the
   playbook's rule for removals (failure log 2026-10-04): only a crop around each person goes through Qwen Edit 2511
   (local, free, one reference), then it is pasted back with a soft edge, so the rest of the photo is untouched. The
   prompt describes what is there ("the gravel path continues empty to the church door"), never what to leave out.
   **IMG_4688 first, as the test,** opened for the owner at full size and as a before/after; the other four only after the
   owner's yes, one at a time, each opened. About 5 to 10 minutes each. The cleaned copy is written next to the marked
   one without the suffix (`IMG_4688.jpg`); the marked original is kept. **The cleaned copy keeps the photo's metadata:** every
   field is copied from the Live Photo original (`exiftool -TagsFromFile <heic> -all:all`), and the date, time zone,
   GPS, camera and lens are compared afterwards. (Checked 2026-12-11: the 20 JPGs match their originals except the
   time zone, +01:00, which they lack; the owner decides whether it is copied into them.) The owner checks each for leftover people,
   shadows and repeated textures; a rejected one is left out of the showreel rather than patched again and again. `build_showreel.py` gets a list `SWAP`: (template, shot number) to a photo, so no photo appears more
   than about 5 times and never in two shots in a row. Each template's own reel keeps its photos. The end page's
   photo credit stays "Photos and Pixie © Gregory Kirkendall" (the owner's own photos only). `--check-repeats` prints
   each photo's count and fails on two in a row.
   **2b DONE (2026-12-11).** All five cleaned photos approved by the owner (IMG_4688, 4762, 4768, 4791, 4795; St Conan's
   Kirk for 4762, 4768 and 4791, owner, the GPS agrees; work and verdicts in `craft-templates-footage/scotland/_cleanup/
   PROVENANCE.md`). `SWAP` gives the 17 landscape Scotland photos, every fifth in turn so photos of one place are not
   neighbours, to the 30 shots whose text names no place: the seven new lower thirds, Glint, Corner Logo and two
   sign-offs. Shots whose text names a place (Uluru, the Northern Territory, Point Ritchie, the credits), the maps and
   Fill the Frame keep their Australia photos, so no label sits on the wrong country. `--check-repeats` on both sizes:
   Uluru 7 (all but one labelled "Uluru" or in a title about it), Tjoritja 6, Hilda's Lookout 5, Sydney Cove 4, each
   Scotland photo 1 or 2; no photo in two shots in a row. A two-template test reel in both sizes looked right (fit with
   blurred sides; lower thirds clear of the phone's controls).
3. **A VVT template for template videos** (in `vibevidturbo`, its own plan file `PLAN_template_videos.md`, written with
   this one's approval): module `craft` with one task, `reel`, a program executor that runs `build_showreel.py` (or a
   template's own demo spec) and `demo.py` with the studio's EffectCraft CLI 0.26.0, footage and music from fixed
   studio folders; template `craft.template_video` with params `which` (`showreel` or a template id) and `size`
   (`16x9`, `9x16`, `both`), and an approval step that shows the finished video before it is kept. It stays a studio-only
   template (the creators' studio is not offered it; it makes Pixie's own videos). The studio is then pinned to it.
   **3 DONE (2026-12-11):** `vibevidturbo/PLAN_template_videos.md` (complete): `tools/craft_reel.py`, `vvt/` (module
   `craft`, template `craft.template_video`, loaded only into the owner's studio), VVT v1.8.62's worker `--folder` and
   `--program`, studio-rs `--vvt-worker-folder`, the studio repinned (`v0.1.8`). The videos come out at full size
   (1920x1080, 1080x1920; the October ones are 720p). A two-template 9x16 test reel made with the studio's runtime
   passed `--check` and was opened for the owner.
   **3b (owner, 2026-12-11: "sydney cove map is shown twice in a row", in the test reel; approved "1 yes 2 yes"):**
   (1) `--check-repeats` compares every shot's background, map cards as well as photos, and fails on the same one in
   two shots in a row; `craft_reel.py` runs it on every reel, test reels included. (2) Basic Lower Third's
   "See-through bar" shot (its label "Sydney Cove") gets the Sydney Cove photo instead of the Locator's Sydney Cove
   map card, so that map appears once in each showreel (Sydney Cove photo 4 shots to 5). The test reel is made again
   and opened. **3b DONE (2026-12-11):** `CARD_TO_PHOTO` and `background()` in `build_showreel.py`; both full reels: Sydney
   Cove map once, the Sydney Cove photo 5 times, "no photo or map in two shots in a row"; `test_craft_reel.py` 12 of 12
   (a repeated map card fails); the test reel remade (Opera House photo under the Sydney Cove lower third) and opened.
4. **Tomo makes the two showreels**, asked through Tomo's route (until Tomo's ears and voice are built, step 3 of
   `PLAN_creator_studio_helper.md`): "Make the showreel with all the templates, widescreen and vertical." Tomo starts the
   job, waits, shows the result, and the owner approves by saying yes (the transcript is kept). Each video is opened for
   the owner when it lands.
   **4 DONE (2026-12-11):** Tomo made both in VVT job #1006 (`craft.template_video` 1.1.0, both sizes side by side, about
   17 minutes). Its first answer was a refusal, caused by the template's own description ("not a template for
   creators"), reworded in v0.6.117; the project "Showreel" was created. The owner kept them ("keep the showreels");
   the studio then still wanted a set phrase, so Tomo asked for "yes" (fixed the same day: Tomo step 2c, a yes in any
   words). Tomo's spend: $0.40. Transcript: `demo/showreel_tomo_transcript.md`.
5. **Checks before the owner sees them:** both finished videos show all 20 templates (owner, 2026-12-11: "as long as
   the final videos show all the templates"): the chapter list of each has 20 lines, one per template, each checked
   against a frame at its time; `demo.py --check` on both, the title page without any version (OCR), the 9:16
   one with translucent bars over the top 8% and the bottom 15% on frames from the start, middle and end, and the
   chapter list (one per template, each at least 10 s) written for the YouTube description.
   **5 DONE (2026-12-11):** 20 chapters each, every one matched against a frame 3 s in (the pill names the chapter's
   template, in order); shortest chapter 12 s; `demo.py --check` passed in the job; the 16x9 title page read by OCR
   ("Pixie's Craft Templates / 20 free motion templates / Showreel", no version); the 9x16 with red bars over the top 8%
   and bottom 15% on 8 frames from start to end: nothing in them; no photo or map in two shots in a row.
6. **Commit** the two videos, posters, specs and chapter lists to this repo (tag the next `v0.6.x`); the web page shows
   the new showreel. Uploading to YouTube is the owner's: replace or add, the owner's choice. A title for the new upload
   is proposed: "20 Free Motion Templates for EffectCraft (Showreel) | Pixie's Craft Templates" and "(Showreel,
   Vertical)".
   **6 (2026-12-11):** the videos go to YouTube, not into the repo (owner: "no 720p reel", "They are going to youtube",
   then yes to keeping them out of git): `youtube_upload/` (gitignored; owner: "They should be under pixies-craft-templates with the descriptions") holds `showreel.mp4` (1920x1080, 4:54,
   77 MB) and `showreel_9x16.mp4` (1080x1920, 4:56, 56 MB) with posters, chapter lists, both YouTube descriptions and PROVENANCE.md; `HANDOVER.md` lists the upload. **The music must
   change before the upload:** "Relaxing Flute Tune" was claimed by Content ID in October (see HANDOVER.md). The repo gets
   the specs, `showreel_chapters.txt`, `showreel_9x16_chapters.txt` and Tomo's transcript. Until the uploads, the page
   still plays October's 720p showreels; when the owner gives the two YouTube links, the page links to them instead
   (and the old videos leave `demo/`). `test_pages` 14 of 14 with the new reels.
   Next is the owner's: the YouTube uploads.

## Cost

No paid generation: everything renders locally with EffectCraft. Tomo's own model calls: about $0.30 to $0.60 on
Tomo's key (the daily stop is $3).

## Not in this plan

- Re-making the 20 templates' own reels without the version line: the next request, if wanted, through the same VVT
  template (one at a time, each approved).
- The YouTube uploads themselves.

## Changelog

- 0.6.1 (2026-12-11): the upload files in youtube_upload/ (gitignored) with descriptions; HANDOVER.md; the music problem.

- 0.6.0 (2026-12-11): steps 4-6 done: both showreels made by Tomo, checked, kept by the owner, kept out of git for YouTube.

- 0.5.2 (2026-12-11): step 3b, map cards in the repeat check; Basic's Sydney Cove shot on the photo.

- 0.5.1 (2026-12-11): step 5 checks that both videos show all 20 templates.

- 0.5.0 (2026-12-11): step 2b done: the Scotland photos swapped into shots whose text names no place.

- 0.4.1 (2026-12-11): cleaned copies keep the metadata; the JPGs lack only the time zone.
- 0.4.0 (2026-12-11): step 2b names the Scotland photos and the people removal (waiting for the owner's yes).
- 0.3.0 (2026-12-11): step 2b, more photos (waiting for the owner's yes).
- 0.2.0 (2026-12-11): approved by the owner.
- 0.1.0 (2026-12-11): first draft.
