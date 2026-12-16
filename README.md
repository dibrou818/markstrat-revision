# Marketing Strategy · Circular Markstrat revision

Revision material for the Marketing Strategy course (IESEG, S7).

- `knowledge/`: all the knowledge extracted from the slides, the handbook and our reports, in Markdown (start with `00_INDEX.md`).
- `site/`: static revision website (sessions 1 to 4, Markstrat rules, summary sheets, revision sheet, MCQ with 113 questions).

## Opening the site

Open `site/index.html` in a browser, or run:

```bash
python3 serve.py   # static server with Range support, so videos can be seeked
```

then go to http://localhost:8765.

## Online version

Live site: https://dibrou818.github.io/markstrat-revision/

GitHub Pages serves the `gh-pages` branch, which contains only the `site/` folder. After changing the site, commit on `main`, then republish with:

```bash
git subtree split --prefix site -b gh-pages && git push -f origin gh-pages && git branch -D gh-pages
```

## Session videos

`video/` builds one narrated explainer per session (English, about 5 min each) into `site/videos/`:

- `video/scripts.py`: the scripts (narration, on-screen text and chart data) → writes `video/spec.json`.
- `video/make_video.py`: the renderer (edge-tts voice + Pillow + ffmpeg), with animated chart scenes (bars, line, BCG bubbles, perceptual map, waterfall, segmented bar).

```bash
PY=$(bash ~/.claude/skills/explainer-video/scripts/setup.sh)
cd video && python3 scripts.py && $PY make_video.py spec.json out   # add --only session-2 to re-render one video
cp out/session-*.mp4 ../site/videos/
```

Voice tracks are cached in `video/_tts_cache/`, so re-renders work offline.
