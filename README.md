# claude-code-project

## ankit-sir-2026

A 45.6 second vertical reel (1080x1920, 30 fps) reviewing Ankit Bhati sir's 2026, designed as an exam answer sheet.

Finished files are in `ankit-sir-2026/output/`:

| File | Use |
|---|---|
| `ankit-sir-2026-review.mp4` | With original background music |
| `ankit-sir-2026-review-no-music.mp4` | Speech and sound effects only, for adding a song inside Instagram |
| `ankit-sir-2026-cover.jpg` | Cover image |

### Change it and build again

Needs ffmpeg, Node with Playwright (Chromium), Python 3, and a network connection for the fonts.

```bash
cd ankit-sir-2026
pip install -r requirements.txt
./build.sh
```

- `page.html`: every screen, its text and its timing
- `music.py`: the background music and sound effects, generated in code
- `render.mjs`: turns the page into video frames
- `img/`, `clips/`, `voice.wav`: photos, short clips and the speech line used in the reel

### Where the material came from

Photos, clips and speech are from Rojgar With Ankit's public YouTube and Facebook videos. Most photos in this first version are cropped video thumbnails, and some of those have retouched faces. The captions, the months and the figure of ₹21 lakh follow the titles and dates of those videos, so check them before posting.

Fonts are Khand, Kalam and Mukta (SIL Open Font License), downloaded by `prepare.sh`.

## ankit-sir-2026-story

A 1 minute 45 second emotional version that tells 2026 as one story, with sir's speech between the events. Speech has a light echo. Photos are frames from inside the videos, not the designed thumbnails, because thumbnail artwork alters faces.

- `output/ankit-sir-2026-story-no-music.mp4`: speech and transitions only, for adding a song inside Instagram
- `./build.sh`: builds that file again
- `./build.sh my-song.mp3 17.4`: also mixes in your own song from 17.4 seconds, lowered under every speech line
- `page.html`: scenes, story lines, captions and timing

The version with a commercial song is deliberately not stored here, because this repository is public.

## mp-shikshak-bharti

Edit of a 63 second classroom clip into a 53 second vertical reel (1080x1920, 30 fps) about MP teacher recruitment. All text is in Pacifico, half white and half orange, with the RWA logo in the upper right corner.

`./build.sh RAW_CLIP.mp4` builds `output/mp-shikshak-bharti-reel.mp4`. The raw clip and the finished reel are not stored here, because this repository is public.

- `timeline.py`: what is cut out, every caption word with its time, and the camera moves
- `page.html`: graphics, captions and logo
- `frames.py`: the real footage with the board, reframed to 9:16; the board's colour continues above it to make room for graphics
- `sound.py`: speech with the cuts applied, plus quiet sound effects made in code

Posts and dates follow the speaker's slide and the MPESB 2027 exam calendar, which is tentative.
