import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import build  # noqa: E402
import check_links  # noqa: E402


class Data(unittest.TestCase):
    def test_csv_is_valid(self):
        self.assertEqual(build.validate(build.load()), [])

    def test_every_firm_is_published_once(self):
        rows = build.load()
        files = build.render(rows)
        text = files["README.md"] + files["HEDGE_FUNDS.md"]
        for r in rows:
            self.assertEqual(text.count(f"- **[{r['name']}]("), 1, r["name"])

    def test_bad_rows_are_caught(self):
        row = dict(build.load()[0], website="ftp://x", type="Nope")
        self.assertEqual(len(build.validate([row])), 2)

    def test_sorting_ignores_the(self):
        self.assertEqual(build.letter("The Voleon Group"), "V")
        self.assertEqual(build.letter("3Red Partners"), "0-9")


class Tracks(unittest.TestCase):
    def test_each_type_has_one_track(self):
        types = [t for track in build.TRACKS for t in track["types"]]
        self.assertEqual(len(types), len(set(types)))
        self.assertTrue(set(types) <= {r["type"] for r in build.load()})


class FindCareers(unittest.TestCase):
    def find(self, html):
        return check_links.find_careers(html, "https://x.com/")

    def test_picks_careers_over_news(self):
        self.assertEqual(self.find('<a href="/news/careers">Careers</a><a href="/careers/">Careers</a>'),
                         "https://x.com/careers/")

    def test_finds_job_board(self):
        self.assertEqual(self.find('<a href="https://jobs.lever.co/x">Roles</a>'), "https://jobs.lever.co/x")

    def test_nothing_found(self):
        self.assertEqual(self.find('<a href="/about">About</a><a href="mailto:jobs@x.com">Jobs</a>'), "")


if __name__ == "__main__":
    unittest.main()
