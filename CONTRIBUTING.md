# Contributing

Everything is generated from `data/firms.csv`. Do not edit `README.md`, `HEDGE_FUNDS.md` or `docs/firms.js` by hand.

1. Add or change a row in `data/firms.csv`.
2. Run `python scripts/build.py` (Python 3.9 or newer, nothing to install).
3. Open a pull request.

## Columns

| Column | What to put |
|---|---|
| `name` | The name the firm uses for itself |
| `website` | Home page, starting with `https://` |
| `careers` | Careers page or official job board, or empty |
| `type` | One of the types in `data/tracks.json`, `Energy & commodities trading`, or `Hedge fund or trading adviser (quant not confirmed)` |
| `country` | Main base, or empty if unsure |
| `site_status` | `ok`, or `blocked` if the site refuses automated visits |
| `careers_status` | `verified` if you opened it, `listed` if you could not, `none` if there is no page |
| `last_checked` | Date as YYYY-MM-DD |
| `source` | Where you found the firm |

## Career tracks

`data/tracks.json` holds the four career tracks, with their focus, skills and the firm types in each. Edit it to change a track everywhere.

## What belongs here

- Firms that trade or invest with systematic, quantitative or high-frequency methods, or that hire quants to do so.
- Not "funded trader" challenge sites, trading courses, signal sellers or recruiters.
- Link to the firm's own pages. Do not paste text from other sites or lists.

## Check the links

```
python scripts/check_links.py
```

This writes `data/link_report.csv` with broken links and suggested careers pages. Open a suggestion yourself before adding it.

## Publish the search page

In the GitHub repo, open Settings, then Pages. Choose "Deploy from a branch", the `main` branch and the `/docs` folder.

## Your contribution

By sending a pull request you confirm that you may share the content, and you agree to the contribution terms in [LICENSE](LICENSE): you keep your copyright, and the project owner may use, change, publish and relicense your contribution as part of this project.
