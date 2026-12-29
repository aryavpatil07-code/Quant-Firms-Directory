#!/usr/bin/env python3
"""Check every link in data/firms.csv and look for missing careers pages.

    python scripts/check_links.py               check everything
    python scripts/check_links.py --limit 20    check the first 20 firms
    python scripts/check_links.py --write       also save new check dates to the CSV

Writes data/link_report.csv. It never adds or removes a link by itself: a person
reviews the report first. Python standard library only.
"""
import argparse
import csv
import re
import ssl
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from html import unescape
from pathlib import Path
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data" / "firms.csv"
REPORT = ROOT / "data" / "link_report.csv"
AGENT = "Mozilla/5.0 (compatible; quant-firms-directory link checker)"
BLOCKED = {401, 403, 405, 406, 429, 455, 503, 999}
PATH = re.compile(r"/(careers?|jobs?|join[-_]?(us|our[-_]team)?|work[-_](with|for|at)[-_]\w+|vacanc\w+|"
                  r"open[-_]?(roles|positions)|opportunities|karriere|vacatures|recruit\w*)(\.html?)?/?$", re.I)
ATS = re.compile(r"greenhouse\.io|lever\.co|ashbyhq\.com|workable\.com|myworkdayjobs|pinpointhq|personio|"
                 r"recruitee|teamtailor|bamboohr|smartrecruiters|icims|eightfold", re.I)
SKIP = re.compile(r"news|blog|press|insight|article|podcast|\.pdf|privacy|/20\d\d/", re.I)
TEXT = re.compile(r"^\W*(careers?|jobs?|join( us| our team)?|work (with|for) us|vacancies|"
                  r"open (positions|roles)|we.re hiring|karriere|招聘|加入我们)\W*$", re.I)


def fetch(url, timeout=20):
    """Return (status, final_url, html). Status 0 means no answer."""
    req = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "text/html,*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.url, r.read(2_000_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, url, ""
    except (urllib.error.URLError, ssl.SSLError, OSError, ValueError):
        return 0, url, ""
    except Exception:  # malformed responses from http.client
        return 0, url, ""


def find_careers(html, base):
    """Best careers link in a page, or ''."""
    best, best_score = "", 0
    for href, inner in re.findall(r"<a\b[^>]*?href=[\"']([^\"']+)[\"'][^>]*>(.{0,300}?)</a>", html, re.I | re.S):
        url = urljoin(base, unescape(href.strip()))
        if urlsplit(url).scheme not in ("http", "https") or SKIP.search(url):
            continue
        text = unescape(re.sub(r"<[^>]+>", " ", inner)).strip()
        score = 8 * bool(PATH.search(urlsplit(url).path)) + 7 * bool(ATS.search(url)) + 4 * bool(TEXT.match(text))
        if score > best_score:
            best, best_score = url, score
    return best


def verdict(status):
    if status in BLOCKED:
        return "blocked"
    return "ok" if 200 <= status < 400 else "broken"


def check(row):
    status, final, html = fetch(row["website"])
    out = dict(name=row["name"], website=row["website"], website_result=verdict(status), website_code=status,
               careers=row["careers"], careers_result="", careers_code="", suggested_careers="")
    if row["careers"]:
        code, _, _ = fetch(row["careers"])
        out.update(careers_result=verdict(code), careers_code=code)
    if out["careers_result"] in ("", "broken") and html:
        found = find_careers(html, final)
        if found != row["careers"]:
            out["suggested_careers"] = found
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--limit", type=int)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--write", action="store_true", help="save check dates and status to data/firms.csv")
    args = ap.parse_args()

    with open(CSV, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    todo = rows[: args.limit] if args.limit else rows
    with ThreadPoolExecutor(args.workers) as pool:
        results = list(pool.map(check, todo))

    problems = [r for r in results if "broken" in (r["website_result"], r["careers_result"]) or r["suggested_careers"]]
    with open(REPORT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(results[0]))
        w.writeheader()
        w.writerows(problems)

    if args.write:
        today = date.today().isoformat()
        for row, r in zip(todo, results):
            if r["website_result"] != "broken":
                row["site_status"], row["last_checked"] = r["website_result"], today
            if r["careers_result"] == "ok":
                row["careers_status"] = "verified"
        with open(CSV, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

    count = lambda field, value: sum(r[field] == value for r in results)
    print(f"Checked {len(results)} firms")
    print(f"  websites: {count('website_result', 'ok')} ok, {count('website_result', 'blocked')} blocked, "
          f"{count('website_result', 'broken')} broken")
    print(f"  careers:  {count('careers_result', 'ok')} ok, {count('careers_result', 'blocked')} blocked, "
          f"{count('careers_result', 'broken')} broken")
    print(f"  new careers links suggested: {sum(bool(r['suggested_careers']) for r in results)}")
    print(f"Report: {REPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
