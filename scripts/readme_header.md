# Quant Firms Directory

An A–Z list of quant, HFT, trading and hedge fund firms around the world. Each firm links to its website, with its careers page underneath.

**{{total}} firms in two lists:**

- **Main list, below: {{quant}} firms.** Trading firms, quant and multi-strategy hedge funds, asset managers, pension and sovereign funds, energy traders and banks. {{quant_careers}} have a careers link.
- **[HEDGE_FUNDS.md](HEDGE_FUNDS.md): {{funds}} firms *not confirmed as quant*.** Hedge funds and trading advisers from SEC filings whose websites did not clearly say they invest systematically. {{funds_careers}} have a careers link.

Every website answered when it was last checked, on {{checked}}.

## Career tracks

| Track | Primary focus | Core skills | Firms |
|---|---|---|---:|
{{table}}

## Use it

- **Browse:** scroll down, or jump to a letter below.
- **Search and filter:** open [`docs/index.html`](docs/index.html) in a browser. It filters by career track, type and country, and keeps a shortlist.
- **Use the data:** [`data/firms.csv`](data/firms.csv) has every firm in one table.

| Type | Career track | Firms |
|---|---|---:|
{{types}}

## What the labels mean

- **Careers page**: the link opened during the last check.
- **Careers page *(not auto-confirmed)***: the site blocks automated visits or did not answer, so open it to be sure.
- **No careers page found**: the firm's home page showed none, or blocked the check. Some firms hire by email or through LinkedIn.
- **Country** is the firm's main base, filled in by hand or taken from its SEC filing. Corrections are welcome.
- **Type** was set from the firm's own website where it says so, and by hand otherwise.
- **Career track** describes the usual work at that type of firm. A single role may ask for different skills.

This list is not complete. No public register of quant firms exists, and many small firms have no website. [`data/unverified.csv`](data/unverified.csv) names firms still missing a working link.

## Add or fix a firm

Edit `data/firms.csv`, run `python scripts/build.py`, and open a pull request. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Copyright (c) 2026 aryavpatil07-code. All rights reserved.

You are welcome to use the directory, link to it, fork it on GitHub and send pull requests. Please do not republish it, host a copy, or present it as your own project. The full terms are in [LICENSE](LICENSE).

## Credits

Sources and their licenses are in [NOTICE.md](NOTICE.md). Firm names are trademarks of their owners, and this project is not affiliated with any of them. A listing is not an endorsement or investment advice.

---

{{nav}}
