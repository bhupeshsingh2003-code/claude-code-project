# Rules for this repository

This repo makes vertical video reels from HTML. It is not a web app. Each reel is one folder with a hand-written `page.html`; Playwright screenshots that page once per frame and ffmpeg joins the frames into an MP4.

A Figma design for this repo is therefore a **1080 x 1920 video frame**, not a responsive screen. There is no React, Tailwind, component package, Storybook, bundler or `package.json`. Do not add any of them to implement a design.

## Project structure

| Path | What it is |
|---|---|
| `ankit-sir-2026/` | "Review" reel, 45.6 s, styled as a paper exam answer sheet |
| `ankit-sir-2026-story/` | "Story" reel, 104.75 s, full-screen photos and clips with captions |

The two folders are independent, and each has its own look. Never mix their tokens, fonts or helpers. Both use the same layout:

| File | Role |
|---|---|
| `page.html` | All CSS, text, positions and timing, in one file |
| `render.mjs` | Page to frames (identical in both folders; keep them in sync) |
| `music.py` | Music, effects and speech, mixed in code |
| `prepare.sh` | Creates fonts, `grain.png` and clip frames in `fr/` (all git-ignored) |
| `build.sh` | Full build into `output/` |
| `img/`, `clips/`, `voice/` or `voice.wav` | Source media, committed |

`.gitignore` lists generated files per folder. A new reel folder needs its own lines there, or its fonts and frames will be committed.

## How a frame is drawn

`page.html` exposes three globals that `render.mjs` depends on. Keep all three:

```js
window.ready = Promise.all([...])   // images and fonts are loaded
window.seek  = t => { ... }         // draw the exact state at t seconds
window.EV    = { ... }              // event times, read by music.py
```

Every visual must be a pure function of `t`. Do not use CSS `transition`, `animation` or `@keyframes`, nor `requestAnimationFrame`, `setTimeout`, `Date.now()` or `Math.random()`. They follow the real clock, so they come out wrong in the rendered frames. Compute opacity and transforms from `t` with the existing helpers:

```js
// review reel: each element pushes a function of t
anim.push(t => { const u = eo((t - o.t) / .35); e.style.opacity = u; e.style.transform = `translateY(${(1-u)*24}px)` })
```

Helpers: `cl` clamps, `eo` eases out, `eio` (review) and `sm` (story) ease in and out, `back` (review) overshoots.

## 1. Design tokens

Tokens are CSS custom properties in the `:root` rule at the top of each `page.html`. There is no token file and no transformation step.

**Review reel**

| Token | Value | Use |
|---|---|---|
| `--paper` | `#f6eee1` | Background |
| `--omr` | `#d23b62` | Form lines, labels, emphasis, stamp |
| `--omrl` | `#eeb9c3` | Light rules |
| `--ink` | `#1c3a9e` | Handwriting and filled bubbles |
| `--blk` | `#1b1a1f` | Printed text, timing marks |

**Story reel**

| Token | Value | Use |
|---|---|---|
| `--g` | `#140c0a` | Background |
| `--cream` | `#f8ecdf` | All text on photos |
| `--acc` | `#ff8d52` | Chips, progress line, subtitle |

Some values are repeated as literals because canvas code cannot read `var()`. When a token changes, change these too:

- Review: `#1c3a9e` in the `scrib()` SVG stroke.
- Story: `#140c0a` in `window.seek`, `rgba(20,12,10,.26)` in `draw()`, `rgba(12,8,7,…)` in `#shade`, `rgba(248,236,223,.22)` in `#path`.
- Story: `#1a0d08`, the text colour on accent chips, has no token.

**Typography.** Fonts are SIL Open Font License, from Google Fonts:

| CSS name | Font | Reel | Use |
|---|---|---|---|
| `Kh` | Khand Bold | both | Headings, numbers, story month chip |
| `KhS` | Khand SemiBold | both | Labels, options, story speaker chip |
| `Ka` | Kalam Bold | review | Handwritten lines |
| `Mu` | Mukta Bold | review | Speech captions |
| `Ti` | Tiro Devanagari Hindi | story | Story lines and speech |

Main sizes: review uses 64-72px for handwriting, 70px for captions and 80-132px for headings. Story uses 80px for story lines, 108px for speech and 46-50px for chips. Text below 44px is hard to read on a phone; the only smaller text is the 31px month letters.

To add a font, change three places: the download list in `prepare.sh`, an `@font-face` rule, and the `document.fonts.load()` list in `window.ready`. It must contain Devanagari glyphs.

**Spacing.** There is no spacing scale. Everything is absolutely positioned in px on the 1080 x 1920 canvas:

| | Review | Story |
|---|---|---|
| Left text edge | 92-120px | 104px |
| Right limit | 1028px | 984px (text box is 880px wide) |
| Content area, top to bottom | 356-1750px (the header covers 0-322px) | text sits above 1528px (`bottom:392px`) |

## 2. Components

There is no component library. Reuse these instead of writing new markup.

**Review reel** (`ankit-sir-2026/page.html`). The first argument is the screen number, 0-9:

| Helper | Makes |
|---|---|
| `ph(s,{img,x,y,w,h,r,t,fx,fy})` | White-bordered tilted photo; use `seg:[{fr,n,t}]` for a clip |
| `hw(s,{x,y,f,s,t,r,d})` | Handwritten line that writes itself in |
| `pr(s,{x,y,f,s,t,css})` | Printed text |
| `question(s,t0,ans)` | The question with its A-D options |
| `mon(i,t)` | Fills month bubble `i` (0 = January) in the header |

```js
ph(7,{img:'upp',x:72,y:372,w:900,h:600,r:1.2,t:23.55,fy:.9});
hw(7,{x:110,y:990,f:72,s:'UP Police के Rank-1',t:23.8,r:-1});
```

**Story reel** (`ankit-sir-2026-story/page.html`). Content is data in three arrays:

```js
// L: shots in order. Start times add up from the durations.
{k:'maa',img:'maa',d:2.7,fx:.6}          // photo
{k:'hug',fr:'hug',n:192,d:6.2,fx:.5}     // clip, n = frames to use
// T: story lines. st(shot key, seconds, chip, text)
st('maa',2.7,'नवंबर','एक माँ अपने आँसू\nरोक न सकी')
// V: speech. f = [voice file, file start, from, to], o = reel time minus clip time, by = speaker chip, c = captions
```

Optional shot fields: `from` start inside the clip (s), `h` / `y` picture height and top, `fx` / `fy` crop focus 0-1, `b` brightness, `z` zoom speed, `pan` px per second, `dim` darkening, `f` edge fade height. If `h` is below 1900, a blurred copy of the picture fills the rest of the screen.

Line breaks are typed by hand as `\n`, because text uses `white-space:pre` and never wraps. Keep story lines to two lines.

## 3. Frameworks and build

Plain HTML, CSS and JavaScript, with canvas for pictures. Node with Playwright (Chromium), ffmpeg, and Python 3 with the packages in `requirements.txt`.

```bash
cd ankit-sir-2026-story
pip install -r requirements.txt
./prepare.sh                        # needed once, and again after changing clips/
node render.mjs still 13,24.5,62    # writes st_13.png ... for a quick check
./build.sh                          # full video
```

`prepare.sh` downloads fonts from GitHub. If it fails with error 429, wait and run it again; finished fonts are skipped.

## 4. Assets

- Photos: JPG in `img/`, used by name without the extension (`img:'hero'`).
- Clips: H.264 MP4 in `clips/`, 30 fps, no audio track. `prepare.sh` splits them into `fr/<name>/001.jpg` and so on. `n` must not exceed the number of frames.
- Speech is a separate WAV, never the audio of a clip.
- There is no CDN and no optimisation step. Everything loads from local files, so download Figma assets into `img/`; never leave a remote URL in `page.html`.
- Crop a photo close to the size it is shown at. Full-screen pictures should be at least 1080px wide.

Content rules:

- This repository is **public**. Do not commit commercial songs, videos containing them, or secrets.
- Use unedited photos or frames from inside videos. Designed thumbnails alter faces.
- Blur children's faces in new footage, as the Assam clips already do.
- Dates, names and amounts such as ₹21 लाख are factual claims. Do not change them to match placeholder text in a design.

## 5. Icons

There is no icon set, icon font or naming convention. The only vector is the pen scribble from `scrib()`, an inline SVG. Bubbles, stamp, progress line and timing marks are plain CSS. If a design has an icon, add it as inline SVG inside `page.html` and colour it with a token. Do not install an icon package.

## 6. Styling

- One `<style>` block per page with short class names. No CSS Modules, Tailwind or preprocessor.
- The shared rule is `*{box-sizing:border-box;margin:0}`, with `html,body` fixed at 1080 x 1920.
- No media queries and no relative units. Fixed px is correct here.
- Per-element position goes through the helper arguments or the data arrays, not new classes.
- Story captions must stay over the dark `#shade` gradient, which starts at 1040px.
- `#grain` must stay the top layer. Insert new layers before it.

## 7. Figma workflow

1. Get the file key and node ID from the link. Use a node that is a 1080 x 1920 frame; for any other size, ask whether to scale or re-lay it out.
2. Load the `figma-design-to-code` skill, call `create_session`, then `get_design_context` and `get_screenshot` for that node. Use `get_variable_defs` for colours and type, and `get_motion_context` if it is animated.
3. Decide which reel the design belongs to, or whether it is a new reel in a new folder.
4. Treat any React or Tailwind code that comes back as a description of the layout only. Translate it:

| In Figma | In this repo |
|---|---|
| Colour variable or fill | The matching `:root` token; add a token only if none fits |
| Text layer | `hw` / `pr` (review), or a `T` / `V` row (story) |
| Image layer | File in `img/`, then `ph` (review) or an `L` row (story) |
| Auto layout | Final x / y / w / h in px, relative to the frame |
| Component variants | Helper arguments |
| Prototype or motion timing | A function of `t` inside `seek`; never a CSS animation |

5. Render a still at a time when the element is fully visible, and compare it with the Figma screenshot. Khand sits low in its line box, which is why chips have uneven padding (`11px 18px 3px`). Match the picture, not Figma's padding numbers.

## Timing traps

- **Review reel:** times passed to `ph`, `hw`, `pr` and `mon` go through `WT()`, which shifts them by up to 6 s. Times inside `seg`, `question`, the stamp, `V` and `E` are final times and are not shifted.
- **Review length** is fixed in `N=1368` in `build.sh` and `T` in `music.py`. `music.py` also has section times written into it (`talk`, `intro`, `ans`, `end`).
- **Story length** is the sum of `d` in `L`, and `music.py` follows it. `build.sh` does not: update `786` (frames per part) and `3142` (total frames, seconds x 30).
- `build.sh` runs four renders in parallel, and its `wait` ignores a failed one. Check the frame count after a build (now 1368 for review, 3142 for story):

```bash
ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 output/<file>.mp4
```

## Before finishing a change

1. Render stills at the start, middle and end of every scene you changed, and look at them.
2. Check that Hindi text is spelled correctly, is not cut off and does not cover a face.
3. Run `./build.sh` if timing, speech or media changed, and check the frame count.
