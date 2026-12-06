# c30-release-check

Verify U.S. Census C30 construction spending release workbooks, optional release text, and historical time-series workbooks offline for layout and arithmetic consistency.

[![Checks](https://github.com/bde-labs/c30-release-check/actions/workflows/checks.yml/badge.svg)](https://github.com/bde-labs/c30-release-check/actions/workflows/checks.yml) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![Zero Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen) ![MIT License](https://img.shields.io/badge/license-MIT-green)

## Quickstart

Run directly with `uvx` or install with `pipx` (Python 3.9+, zero dependencies):

```sh
# Run without installing on a downloaded C30 release workbook
uvx --from git+https://github.com/bde-labs/c30-release-check c30-release-check path/to/release.xlsx

# Or install as a CLI command
pipx install git+https://github.com/bde-labs/c30-release-check
c30-release-check --text release.txt --series privsatime.xlsx --json release.xlsx

# Or clone the repository and run the module / offline test suite
git clone https://github.com/bde-labs/c30-release-check.git && cd c30-release-check
python3 -B -m c30_release_check [--text release.txt] [--series privsatime.xlsx] [--json] release.xlsx
bash check
```

Example output on a clean synthetic release workbook:

```text
release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown
release.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately
release.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested
release.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately
release.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested
c30-release-check: 0 errors, 0 warnings, 10 info
```

## Scope and non-goals

This engineering demo checks arithmetic and the Census's own stated rules, not the economy. The Census release wins. Download the U.S. Government work from the Census construction spending page. No Census file is included.

## CLI, output, and limits

Run `python3 -B -m c30_release_check [--text release.txt] [--series privsatime.xlsx] [--json] release.xlsx` (or `c30-release-check` when installed) with Python 3.9 or later. It works offline and uses only the standard library.

The tool checks the layout, numbers, sums and percent changes in Tables 1 and 2. It reports skipped checks where the release does not show all parts or a base is zero. It validates the layout of Table 3 and uses its standard errors for the optional text check.

Text output gives one line per finding with the file, table, row, check, severity and message, followed by counts. JSON output gives the findings and counts in one line. Exit 0 means no errors, 1 means findings include errors, and 2 means an argument or input error. Files and individual workbook parts are limited to 64 MiB. XML DTDs are forbidden.

## Optional checks

For `--text`, make a UTF-8 text file with your own PDF-to-text tool, for example `pdftotext release.pdf release.txt`. This tool never runs a PDF converter. It checks recognized margins against 1.645 times the Table 3 standard error, checks asterisks when the change is above or below the margin, and checks billion figures against Tables 1 and 2. Unrecognized sentences and quoted examples are reported as information. `star-tie` is informational because the release does not state the rule when the change equals the margin. Text is limited to 4 MiB and cannot contain NUL bytes. The text check is skipped if a release table has a layout error.

For `--series`, the tool reads the Private SA sheet, checks dates and numbers, warns when private total differs from residential plus nonresidential by more than one, and compares matching months with the private rows in Table 1. It skips the Table 1 comparison if that table has a layout error. On the December 1, 2026 release, the series showed 85 months from 1998 to 2005 whose total is not residential plus nonresidential; the tool reports such differences as warnings only.

## Contributing

Bug reports and synthetic fixtures are welcome. Open an [issue](https://github.com/bde-labs/c30-release-check/issues) or start a [discussion](https://github.com/bde-labs/c30-release-check/discussions). Run `bash check` from the repository root to verify all tests offline.
