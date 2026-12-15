# Marketing Strategy · Circular Markstrat revision

Revision material for the Marketing Strategy course (IESEG, S7).

- `knowledge/`: all the knowledge extracted from the slides, the handbook and our reports, in Markdown (start with `00_INDEX.md`).
- `site/`: static revision website (sessions 1 to 4, Markstrat rules, summary sheets, revision sheet, MCQ with 113 questions).

## Opening the site

Open `site/index.html` in a browser, or run:

```bash
python3 -m http.server 8765 --directory site
```

then go to http://localhost:8765.

## Online version

Live site: https://dibrou818.github.io/markstrat-revision/

GitHub Pages serves the `gh-pages` branch, which contains only the `site/` folder. After changing the site, commit on `main`, then republish with:

```bash
git subtree split --prefix site -b gh-pages && git push -f origin gh-pages && git branch -D gh-pages
```
