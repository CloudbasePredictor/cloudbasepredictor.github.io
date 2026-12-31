# cloudbasepredictor.github.io

The root site of https://cloudbasepredictor.github.io/: the landing page of [Cloudbase Predictor](https://github.com/CloudbasePredictor/CloudbasePredictor) and the Android App Links file. The web app itself is served from the main repository at https://cloudbasepredictor.github.io/CloudbasePredictor/.

## Layout

| Path | Served at | What |
|---|---|---|
| `site/index.html` | `/` | Forwards to the web app |
| `site/.well-known/assetlinks.json` | `/.well-known/assetlinks.json` | Android App Links |
| `site/launch-sites/`, `site/404.html` | `/launch-sites/` and everything below | Forwards to the same page of https://openlaunches.org/, where the launch sites are now |
| `site/landing/` | `/landing/` | Landing page: English at `/landing/`, Russian at `/landing/ru/`, German at `/landing/de/` |
| `tools/landing/` | not served | Template and texts the landing pages are built from |

`.github/workflows/pages.yml` publishes `site/` to GitHub Pages on every push to `master`.
`.github/workflows/check.yml` runs on every pull request: the generated pages must be up to date
(`build.py --check`), the HTML must pass `html-validate` (`tools/landing/.htmlvalidate.json`), and the
App Links file must name the app.

## Landing page

The pages are plain static files with no build step on the server. Edit
`tools/landing/template.html` (markup) or `tools/landing/<lang>.json` (texts; every language has
the same keys), then regenerate and commit the output:

```bash
python3 tools/landing/build.py          # writes site/landing/index.html, ru/ and de/
python3 tools/landing/build.py --check  # fails if a committed page is out of date
```

Styles are in `site/landing/landing.css`, pictures in `site/landing/img/`. Every screenshot exists
as `<name>-light.webp` and `<name>-dark.webp`; replacing a file with the same size keeps the page
unchanged. Screenshots stay English in every language.

Theme: the page follows the system. The button in the bar (`theme.js`) switches to the other theme and
remembers it; a second click follows the system again.

Language: one link, https://cloudbasepredictor.github.io/landing/, opens in the visitor's language.
Without a remembered choice the English page goes to `ru/` or `de/` when that is the first of the
browser languages with a page (English, or none of the three, stays here), keeping the `#hash`. The switcher in the bar
(EN, DE, RU) links to `?lang=<code>`, which is remembered in localStorage and wins from then on.
`ru/` and `de/` never redirect, so direct links work. Every page keeps its `canonical` and `hreflang`
links, and the pages work without JavaScript.
