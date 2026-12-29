#!/usr/bin/env python3
"""Rebuild README.md, HEDGE_FUNDS.md and docs/firms.js from data/firms.csv.

    python scripts/build.py          write the files
    python scripts/build.py --check  fail if the data is invalid or the files are stale
"""
import csv
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from urllib.parse import quote_plus, urlsplit

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data" / "firms.csv"
UNCONFIRMED = "Hedge fund or trading adviser (quant not confirmed)"
TRACKS = json.loads((ROOT / "data" / "tracks.json").read_text(encoding="utf-8"))
TRACK_OF = {t: track["name"] for track in TRACKS for t in track["types"]}
TYPES = [*TRACK_OF, "Energy & commodities trading", UNCONFIRMED]
CAREERS_STATUS = {"verified", "listed", "none"}


def sort_key(name):
    text = unicodedata.normalize("NFKD", name).lower().removeprefix("the ")
    return re.sub(r"[^0-9a-z ]", "", text)


def letter(name):
    first = sort_key(name).strip()[:1].upper()
    return first if first.isalpha() else "0-9"


def load(path=CSV):
    with open(path, newline="", encoding="utf-8") as f:
        return sorted(csv.DictReader(f), key=lambda r: (sort_key(r["name"]), r["website"]))


def validate(rows):
    errors, names, sites = [], Counter(), Counter()
    for r in rows:
        who = r["name"] or "(no name)"
        names[r["name"].lower()] += 1
        sites[r["website"]] += 1
        for field in ("website", "careers"):
            url = r[field]
            if field == "careers" and not url:
                continue
            parts = urlsplit(url)
            if parts.scheme not in ("http", "https") or not parts.netloc or re.search(r"\s", url):
                errors.append(f"{who}: {field} is not a valid link: {url!r}")
        if r["type"] not in TYPES:
            errors.append(f"{who}: unknown type {r['type']!r}")
        if r["careers_status"] not in CAREERS_STATUS:
            errors.append(f"{who}: unknown careers_status {r['careers_status']!r}")
        if bool(r["careers"]) == (r["careers_status"] == "none"):
            errors.append(f"{who}: careers and careers_status disagree")
    errors += [f"duplicate name: {n}" for n, c in names.items() if c > 1]
    errors += [f"duplicate website: {s}" for s, c in sites.items() if c > 1]
    return errors


def jobs_search(name):
    plain = re.sub(r"\s*\(.*?\)", "", name)
    return "https://www.linkedin.com/jobs/search/?keywords=" + quote_plus(f'"{plain}"')


def md(url):
    return url.replace("(", "%28").replace(")", "%29")


def entry(r):
    kind = "" if r["type"] == UNCONFIRMED else r["type"]
    tail = " · ".join(x for x in (TRACK_OF.get(r["type"], ""), kind, r["country"]) if x)
    line = f"- **[{r['name']}]({md(r['website'])})**" + (f" · {tail}" if tail else "")
    if r["careers"]:
        note = " *(not auto-confirmed)*" if r["careers_status"] == "listed" else ""
        return f"{line}<br>↳ [Careers page]({md(r['careers'])}){note}"
    return f"{line}<br>↳ No careers page found · [search LinkedIn jobs]({jobs_search(r['name'])})"


def listing(rows):
    groups = {}
    for r in rows:
        groups.setdefault(letter(r["name"]), []).append(r)
    order = sorted(groups, key=lambda g: (g != "0-9", g))
    nav = " · ".join(f"[{g}](#{g.lower()})" for g in order)
    body = "\n\n".join(f"## {g}\n\n" + "\n".join(entry(r) for r in groups[g]) for g in order)
    return nav, body


def render(rows):
    quant = [r for r in rows if r["type"] != UNCONFIRMED]
    funds = [r for r in rows if r["type"] == UNCONFIRMED]
    checked = max(r["last_checked"] for r in rows)
    counts = Counter(r["type"] for r in quant)
    table = "\n".join(
        f"| **{t['name']}** | {t['focus']} | {', '.join(t['skills'])} | {sum(counts[x] for x in t['types'])} |"
        for t in TRACKS)
    types = "\n".join(f"| {t} | {TRACK_OF.get(t, 'None')} | {counts[t]} |" for t in TYPES if counts[t])
    has = lambda rs: sum(bool(r["careers"]) for r in rs)

    nav, body = listing(quant)
    head = (ROOT / "scripts" / "readme_header.md").read_text(encoding="utf-8")
    values = dict(quant=len(quant), quant_careers=has(quant), funds=len(funds),
                  funds_careers=has(funds), total=len(rows), checked=checked, table=table, types=types, nav=nav)
    for k, v in values.items():
        head = head.replace("{{" + k + "}}", f"{v:,}" if isinstance(v, int) else v)
    readme = head.rstrip() + "\n\n" + body + "\n"

    nav, body = listing(funds)
    hedge = (
        "# Hedge funds and trading advisers not confirmed as quant\n\n"
        f"{len(funds):,} firms from SEC Form ADV filings whose websites answered on {checked}, {has(funds)} with a careers link. "
        "Their filings or websites point to hedge fund or futures trading work, but the site did not clearly say the firm "
        "invests systematically. **Many are fundamental, credit or activist funds, though some hire quants.** "
        "The main list is in the [README](README.md).\n\n"
        "Is one of these a quant shop? Change its `type` in `data/firms.csv` and open a pull request.\n\n"
        f"{nav}\n\n{body}\n"
    )
    data = [[r["name"], r["website"], r["careers"], TYPES.index(r["type"]), r["country"], r["careers_status"]] for r in rows]
    lines = ",\n".join(json.dumps(x, ensure_ascii=False, separators=(",", ":")) for x in data)
    js = (
        "// Generated by scripts/build.py from data/firms.csv. Do not edit.\n"
        f"window.CHECKED={json.dumps(checked)};\nwindow.TYPES={json.dumps(TYPES)};\n"
        f"window.TRACKS={json.dumps(TRACKS)};\n"
        f"window.FIRMS=[\n{lines}\n];\n"
    )
    return {"README.md": readme, "HEDGE_FUNDS.md": hedge, "docs/firms.js": js}


def main():
    rows = load()
    errors = validate(rows)
    if errors:
        sys.exit("Invalid data:\n  " + "\n  ".join(errors))
    files = render(rows)
    if "--check" in sys.argv:
        stale = [n for n, t in files.items()
                 if not (ROOT / n).exists() or (ROOT / n).read_text(encoding="utf-8") != t]
        if stale:
            sys.exit(f"Out of date: {', '.join(stale)}. Run: python scripts/build.py")
        print(f"OK: {len(rows)} firms, files up to date")
        return
    for name, text in files.items():
        (ROOT / name).write_text(text, encoding="utf-8", newline="\n")
    print(f"Built {', '.join(files)} from {len(rows)} firms")


if __name__ == "__main__":
    main()
