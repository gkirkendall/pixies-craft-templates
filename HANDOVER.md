# Handover

What is waiting on someone, newest first. Remove an item when it is done.

## Upload the two showreels to YouTube (2026-12-11; the owner)

The 20-template showreels (`PLAN_showreel_20.md`, steps 4-6) need uploading. Everything is in `youtube_upload/`
(gitignored: the videos are too big for git):

| Video | File | Description (title on its first line) | Chapters |
|---|---|---|---|
| 16:9, 1920x1080, 4:54 | `showreel.mp4` | `showreel_description.txt` | `showreel_chapters.txt` |
| 9:16, 1080x1920, 4:56 | `showreel_9x16.mp4` | `showreel_9x16_description.txt` | `showreel_9x16_chapters.txt` |

Posters: `showreel_poster.jpg`, `showreel_9x16_poster.jpg`. Provenance: `youtube_upload/PROVENANCE.md`.

- **Do not upload until the music is fixed.** The videos use "Relaxing Flute Tune" (Sound Effects Factory), which got a
  Content ID claim on YouTube on 2026-10-23, and their Credits page names it on screen. The October uploads used the
  owner's trimmed "Emotional Sad Flute" (Pixabay; `pixback_launch/YouTube/Craft_Templates/music/`, gain -18 dB). The fix
  is a re-render of both from the same specs (`demo/showreel.json`, `demo/showreel_9x16.json`) with that track, so the
  music and the Credits line change and nothing else; it waits for the owner's yes, since the videos were approved.
  The descriptions already carry the Emotional Sad Flute credit.
- The 9:16 one is over 3 minutes, so it plays on the watch page, not as a Short.
- Replace the October showreels (16:9 `Z5zQOOVJX9Q`, 9:16 `-0gY3-g0wYc`) or add these beside them: the owner's choice.
- Links never cross formats: 9:16 descriptions elsewhere link only the 9:16 showreel, 16:9 only the 16:9.
- **After the upload:** send the two links. The web page (`tools/page.py`, `index.html`) then links to them instead of
  playing October's 720p showreels from `demo/`, and the old videos leave `demo/`; the other videos' descriptions that
  link the showreel get the new links.
