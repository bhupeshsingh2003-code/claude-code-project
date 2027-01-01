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

Photos, clips and speech are from Rojgar With Ankit's public YouTube videos. Most photos are cropped video thumbnails. The captions, the months and the figure of ₹21 lakh follow the titles and dates of those videos, so check them before posting.

Fonts are Khand, Kalam and Mukta (SIL Open Font License), downloaded by `prepare.sh`.

### Not done yet

An emotional version: sir's speech to the children in Assam, the year's moments with month and place, the Home Guard ceremony hug, then 2027. It needs the original speech videos, because YouTube asked for a login when they were downloaded.
