# Design rules for this repository

This repository makes vertical video reels from HTML. It is **not** a web app: there is no React, Tailwind, npm project, bundler or Storybook. Each reel is one `page.html`, drawn on a fixed 1080x1920 canvas, photographed frame by frame by Playwright and encoded by ffmpeg.

When you bring in a Figma design, turn it into plain HTML, CSS and JavaScript that fits the page it goes into. Do not add a framework, a CSS library or a build tool.

## The three rules that break a render

1. **Everything on screen is a function of time.** `render.mjs` calls `window.seek(t)` and takes a screenshot. CSS transitions, `@keyframes`, `setTimeout`, `requestAnimationFrame`, `Date` and `Math.random` are not in step with the video. Compute each style from `t`.
2. **Everything is in px at 1080x1920.** There are no breakpoints, `rem`, `vw` or media queries.
3. **`window.ready`, `window.seek` and `window.EV` must exist.** `render.mjs` waits for `ready`, calls `seek`, and saves `EV` to `events.json`, which `music.py` reads to place sounds.

## Project structure

```
ankit-sir-2026/         45.6 s review reel, styled as an exam answer sheet
ankit-sir-2026-story/   104.75 s emotional story reel, full-screen footage
  page.html             all design, text and timing
  render.mjs            page to frames (the same file in both folders)
  music.py              music, sound effects and speech mix
  prepare.sh            makes fonts, grain.png and fr/ (none are in git)
  build.sh              full build, writes to output/
  img/  clips/          source photos (.jpg) and clips (.mp4)
  voice.wav or voice/   speech
  output/               finished files (in git)
```

Each reel folder stands alone. Nothing is shared between them, so a change to a helper or a token in one does not reach the other. The two reels look different on purpose: do not mix their tokens.

## 1. Tokens

Tokens are CSS custom properties in `:root` at the top of each `page.html`. There is no token file and no transformation step (no Style Dictionary, no JSON).

**`ankit-sir-2026/page.html`** (paper, ink and OMR sheet)

| Token | Value | Use |
|---|---|---|
| `--paper` | `#f6eee1` | Background |
| `--omr` | `#d23b62` | Printed form lines, bubbles, labels, stamp |
| `--omrl` | `#eeb9c3` | Light rule (only in `.rule`, which nothing uses now) |
| `--ink` | `#1c3a9e` | Handwriting and filled bubbles |
| `--blk` | `#1b1a1f` | Printed text and timing marks |

**`ankit-sir-2026-story/page.html`** (dark, warm, footage first)

| Token | Value | Use |
|---|---|---|
| `--g` | `#140c0a` | Background |
| `--cream` | `#f8ecdf` | Text |
| `--acc` | `#ff8d52` | Month and speaker tags, progress path, subtitle |

Some values are typed in directly and must be changed together with their token: `#1c3a9e` in `scrib()` (same as `--ink`), and `#140c0a` in `seek` (same as `--g`). `#1a0d08` is the text colour on `--acc` tags, and `#fffdf8` is the photo border.

Spacing has no token scale. Positions are explicit px values. Use the nearby numbers listed under Layout.

### Typography

Each `@font-face` is a single weight with a short name. **Choose weight with `font-family`, never `font-weight`**, or the browser fakes a bold.

| Name | Font | Reel | Use |
|---|---|---|---|
| `Kh` | Khand Bold | both | Headings, numbers, month tags |
| `KhS` | Khand SemiBold | both | Labels, options, speaker tags |
| `Ka` | Kalam Bold | review | Handwriting |
| `Mu` | Mukta Bold | review | Speech captions |
| `Ti` | Tiro Devanagari Hindi | story | Story lines and speech |

Sizes in use:

- Review: question 112, heading 84 to 196, name 80, option 76, caption 70, handwriting 62 to 104, label 44 to 58.
- Story: title 430, end year 300, speech 108, subtitle 84 to 96, story line 80, tags 46 to 50.

Text is Hindi. Any new font must cover Devanagari. Keep `line-height` at 1.2 or more for running text so the matras are not cut. Lines are broken by hand with `\n` and `white-space: pre`, so check the width after every text change.

To add a font, change three places: the download list in `prepare.sh`, `@font-face` in `page.html`, and the `document.fonts.load('40px Name','अ')` list in `window.ready`. Use fonts with an open licence from Google Fonts.

## 2. Components

Components are small JavaScript functions inside `page.html` that add an element and register how it moves. There is no component documentation. Reuse these before writing a new one.

**Review reel.** `s` is the screen number.

| Function | Makes |
|---|---|
| `ph(s,{img,x,y,w,h,r,t,fx,fy})` | Photo print with a white border that drops in. `seg:[{fr,n,t}]` plays clips instead |
| `hw(s,{x,y,f,s,t,r,c,d})` | Handwritten line, revealed from left to right |
| `pr(s,{x,y,f,s,t,css})` | Printed text. Leave out `t` to show it from the start |
| `mon(i,t)` | Fills month bubble `i` in the header |
| `question(s,t0,ans)` | The question with options A to D |

```js
ph(1,{img:'rpf',x:72,y:372,w:930,h:420,r:-1.6,t:3.75,fx:.6});
hw(1,{x:110,y:820,f:70,s:'10 दोस्त, एक साथ RPF में',t:4.0,r:-1.6});
```

`r` is rotation in degrees, `f` is font size, and `fx`/`fy` (0 to 1) choose which part of the photo survives the crop.

**Story reel.** Scenes are data, not function calls:

- `L`: shots in order. `d` is seconds on screen, `k` names the shot, `img` or `fr`+`n` is the source, and `h`/`y` are picture height and top. A shot with `h` below 1900 fades into a blurred copy of itself.
- `T`: story lines, usually through `st(key, seconds, tag, text)`.
- `V`: speech lines with captions timed in clip time.

```js
{k:'lib',img:'library',d:2.2,h:1330,fx:.62}
st('lib',2.2,'अप्रैल','गाँव की बेटियों को मिली\nअपनी लाइब्रेरी')
```

### Adding something that moves

In the review reel, push a function of `t` to `anim`. In the story reel, set the styles inside `window.seek`. Use the easing helpers in the same file:

```js
anim.push(t=>{const u=eo((t-o.t)/.35);e.style.opacity=u;e.style.transform=`translateY(${(1-u)*24}px)`})
```

- Review: `cl` clamp, `eo` ease out, `eio` ease in and out, `back` overshoot.
- Story: `cl` clamp, `eo` ease out (softer than the review one), `sm` smooth step.

## 3. Frameworks and build

| Part | What is used |
|---|---|
| UI | Plain HTML, CSS and JavaScript, plus Canvas 2D for photos and footage |
| Render | Node with Playwright Chromium (`render.mjs`) |
| Encode | ffmpeg, H.264, 30 fps |
| Audio | Python with numpy, scipy and soundfile |

Run these inside a reel folder:

```bash
pip install -r requirements.txt
./prepare.sh                       # first time, and after changing clips/ or fonts
node render.mjs ev                 # writes events.json
node render.mjs still 2,16.5,39    # writes st_2.png and so on: use this to check a design
./build.sh                         # full build, replaces the files in output/
```

Check stills before a full build. `build.sh` overwrites finished videos that are in git, so run it only when a new video is wanted.

## 4. Assets

- **Photos:** `img/<name>.jpg`, used by name without the extension. The code adds `.jpg`, so a PNG or WebP will not load.
- **Clips:** `clips/<name>.mp4`, H.264 at **30 fps** (playback counts 30 frames a second). `prepare.sh` splits them into `fr/<name>/001.jpg` onward. `n` in the code is the number of frames to play and must not be higher than the number of files.
- **Names:** short, lowercase, no spaces: `rpf1`, `library`, `kabaddi`.
- **Size:** most photos are 720 to 1080 px wide. Supply at least the size at which the picture is drawn. There is no automatic image optimisation.
- **CDN:** none. Fonts are downloaded once by `prepare.sh`; the page loads only local files.
- **Missing files:** the review reel loads all pictures at the start, so it fails at once. The story reel loads each one when it is needed, so take a still of every new shot.

This repository is public:

- Do not commit commercial songs or videos that contain them.
- Use real, unedited photos of people. Do not use designed thumbnails for faces, and do not retouch or generate faces.
- The children being spoken to are blurred in `ask`, `ttl`, `path` and `promise`. Keep those blurs. Other children in `promise` and `broll` are not blurred, so ask the user before adding footage where a child can be recognised.

## 5. Icons

There is no icon library, icon folder or naming convention. The few marks are CSS shapes (`.tm` timing marks, `.bub` bubbles, the `#path` dot) or inline SVG. The only SVG is the pen scribble:

```js
const scrib=(r)=>`<svg viewBox="0 0 100 100"><path class="sc" pathLength="1" d="…" stroke="#1c3a9e" …/></svg>`;
```

Put a Figma icon inline as SVG in the same way, and take its colour from a token. Set `pathLength="1"` if the line should draw itself through `strokeDashoffset`. Do not install an icon package.

## 6. Styling and layout

Styling is one `<style>` block per page with short class names, plus inline `style` for position. Elements are `position:absolute`. Later elements sit on top; there is no `z-index`, and `#grain` (paper or film texture) stays last.

| Layout | Review | Story |
|---|---|---|
| Left edge | 72 to 96 | 104 |
| Right edge | about 1016 | 984 (text box is 880 wide) |
| Top | header fills 0 to 322, content from about 356 | footage fills the screen, path starts at 250 |
| Text position | under its photo | 392 from the bottom, over the dark `#shade` |
| Photos | tilted 0.8 to 2 degrees, 14 px border | full width, no border |

### Timing traps

- **Review reel, two clocks.** `t` passed to `ph`, `hw`, `pr` and `mon` is converted by `WT()`, which adds reading time. `seg[].t`, `V`, `E` and the times in `question()` are final video time.
- **Review reel, sounds are listed by hand.** A new photo, handwritten line or stamp is silent until its time is added to `window.EV`. In the story reel they follow from `L` and `V`.
- **Length is repeated in the build.** After changing a reel's length, update `N=1368` in the review `build.sh` and `45.6` in its `music.py`, or `786` and `3142` in the story `build.sh` (frames = seconds x 30).

## 7. Figma workflow

1. Get a link with a `node-id`. Ask for one if it is missing.
2. Call `create_session` with the file key and reuse its `sessionId`.
3. Load the `figma-design-to-code` skill, then call `get_design_context` with `clientFrameworks: "unknown"` and `clientLanguages: "html,css,javascript"`.
4. Call `get_variable_defs` and match each variable to the tables above.
5. Use the returned code as a reference only. Rewrite it with the components and tokens of the target reel.
6. Save pictures straight away, because the links expire. Convert them to JPG in `img/`.
7. Render a still at the right second and compare it with the Figma screenshot.

| Figma | Here |
|---|---|
| Frame, 1080x1920 | One screen (review) or one shot (story). Figma px = CSS px |
| Frame of another size | Scale all values by 1080 / frame width, and check that the height fits |
| Auto layout | Explicit `left`, `top`, `width`, or flex for one simple row |
| Colour variable | The matching `:root` token. Add a token only for a colour that is really new |
| Text style | `font-family` from the table, plus size and line height |
| Photo with border | `ph()` |
| Full-screen photo | An entry in `L` |
| Vector or icon | Inline SVG |
| Prototype or motion | A function of `t` with the easing helpers |
| Tailwind classes, React components | Rewrite as plain CSS and DOM. Never paste them in |

If a colour or font in Figma is close to a token but not equal, use the token and mention the difference.

## Starting a new reel

Copy the folder whose style is closer, then change `page.html`. Add the new folder's generated files to `.gitignore` too, because those entries are written per folder (`fr/`, `*.ttf`, `grain.png`, `events.json`, `part*.mp4` and the rest). Describe the reel in `README.md`.

## Before you finish

- [ ] Stills taken at every changed moment, including halfway through a movement
- [ ] No `ERR` line printed by `render.mjs`
- [ ] Hindi text is complete: no cut matras, no line running off the edge
- [ ] Text is readable over the photo behind it
- [ ] `git status` shows no generated files and no songs
