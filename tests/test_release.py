import io
import os
import struct
import subprocess
import sys
import unittest
import zipfile
from unittest.mock import patch as mock_patch
from .fixtures import sheets, setc, patch, run, build_xlsx
from c30_release_check.cli import main

BASELINE = 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 0 errors, 0 warnings, 10 info\n'

class ReleaseTests(unittest.TestCase):
    def test_clean(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (0, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 0 errors, 0 warnings, 10 info\n', ''))

    def test_clean_inline(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        result = run(args, release=sh, raw=raw, inline=True)
        self.assertEqual(result, (0, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 0 errors, 0 warnings, 10 info\n', ''))

    def test_json(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        args = ['--json', 'release.xlsx']
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (0, '{"errors": 0, "findings": [{"check": "skipped", "file": "release.xlsx", "message": "\\"New single family\\" is residential detail; the footnotes say residential includes parts not shown", "row": 14, "severity": "info", "table": "Table1"}, {"check": "skipped", "file": "release.xlsx", "message": "private nonresidential against its listed categories: some categories are not shown separately", "row": 15, "severity": "info", "table": "Table1"}, {"check": "skipped", "file": "release.xlsx", "message": "\\"Lodging\\" is shown only in the private block; its sum cannot be tested", "row": 17, "severity": "info", "table": "Table1"}, {"check": "skipped", "file": "release.xlsx", "message": "public nonresidential against its listed categories: some categories are not shown separately", "row": 20, "severity": "info", "table": "Table1"}, {"check": "skipped", "file": "release.xlsx", "message": "\\"Highway and street\\" is shown only in the public block; its sum cannot be tested", "row": 22, "severity": "info", "table": "Table1"}, {"check": "skipped", "file": "release.xlsx", "message": "\\"New single family\\" is residential detail; the footnotes say residential includes parts not shown", "row": 14, "severity": "info", "table": "Table2"}, {"check": "skipped", "file": "release.xlsx", "message": "private nonresidential against its listed categories: some categories are not shown separately", "row": 15, "severity": "info", "table": "Table2"}, {"check": "skipped", "file": "release.xlsx", "message": "\\"Lodging\\" is shown only in the private block; its sum cannot be tested", "row": 17, "severity": "info", "table": "Table2"}, {"check": "skipped", "file": "release.xlsx", "message": "public nonresidential against its listed categories: some categories are not shown separately", "row": 20, "severity": "info", "table": "Table2"}, {"check": "skipped", "file": "release.xlsx", "message": "\\"Highway and street\\" is shown only in the public block; its sum cannot be tested", "row": 22, "severity": "info", "table": "Table2"}], "info": 10, "warnings": 0}\n', ''))

    def test_category_raised_5(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 16, 2, 110005)
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 9 sums error: category = private + public Mar 2031: "Office" is 132000, the parts add to 132005 (gap -5, allowed 2)\nrelease.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 10 info\n', ''))

    def test_total_gap_2(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 6, 2, 781002)
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (0, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 0 errors, 0 warnings, 10 info\n', ''))

    def test_total_gap_3(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 6, 2, 781003)
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 6 sums error: total = private + public Mar 2031: "Total Construction" is 781003, the parts add to 781000 (gap 3, allowed 2)\nrelease.xlsx Table1 6 sums error: total = residential + nonresidential Mar 2031: "Total Construction" is 781003, the parts add to 781000 (gap 3, allowed 2)\nrelease.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 2 errors, 0 warnings, 10 info\n', ''))

    def test_nonres_listed(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table2', 11, 3, 210010)
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 8 sums error: nonresidential = listed categories Feb 2031: "Nonresidential" is 400000, the parts add to 400010 (gap -10, allowed 3)\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 10 info\n', ''))

    def test_percent_wrong(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 8, 8, 10.1)
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 8 percent error: "Nonresidential" percent change from the prior month: published 10.1, recomputed 10\nrelease.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 10 info\n', ''))

    def test_percent_at_tol(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 8, 8, 10.05)
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (0, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 0 errors, 0 warnings, 10 info\n', ''))

    def test_percent_year(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 6, 9, 9.9)
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 6 percent error: "Total Construction" percent change from a year earlier: published 9.9, recomputed 10\nrelease.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 10 info\n', ''))

    def test_percent_ytd(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table2', 12, 10, 11)
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 12 percent error: "Total Private Construction" year-to-date percent change: published 11, recomputed 10\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 10 info\n', ''))

    def test_percent_base_zero(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 19, 3, 0)
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 7 sums error: residential = private + public Feb 2031: "Residential" is 310000, the parts add to 300000 (gap 10000, allowed 2)\nrelease.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 18 sums error: public = residential + nonresidential Feb 2031: "Total Public Construction" is 210000, the parts add to 200000 (gap 10000, allowed 2)\nrelease.xlsx Table1 19 skipped info: "Residential" percent change from the prior month: the base value is zero\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 2 errors, 0 warnings, 11 info\n', ''))

    def test_not_number(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 16, 4, '(S)')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 16 number error: "Office" column 4 is not a number: "(S)"\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 10 info\n', ''))

    def test_blank_cell(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table2', 7, 5, None)
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 7 number error: "Residential" column 5 is not a number: ""\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 10 info\n', ''))

    def test_sheet_renamed(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        sh['Table 1'] = sh.pop('Table1')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 - layout error: sheet Table1 not found\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_months_not_consecutive(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 4, 4, 'Dec\n2030')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 4 layout error: monthly columns are not consecutive months\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_year_earlier_col(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 4, 7, 'Apr\n2030')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 4 layout error: column 7 is not the same month a year earlier\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_pct_headers(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 4, 8, 'Jan\n2031')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 4 layout error: percent change headers do not name the prior month and the year-earlier month\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_t2_pct_header(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table2', 4, 10, 'Pct change')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 4 layout error: column 10 header is not "Percent change"\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_t2_ytd_header(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table2', 4, 8, 'Feb\n2031')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 4 layout error: year-to-date headers do not name the latest month and the year-earlier month\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_t3_header(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table3', 5, 5, 'Month to month change')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table3 5 layout error: column 5 header is not "Month-to-month change"\nc30-release-check: 1 errors, 0 warnings, 10 info\n', ''))

    def test_t3_heading_above(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table3', 4, 4, 'Std error')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table3 4 layout error: missing "Coefficient of variation" and "Standard error" headings\nc30-release-check: 1 errors, 0 warnings, 10 info\n', ''))

    def test_header_not_exact(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table3', 5, 1, 'Type of construction')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table3 - layout error: no header row whose column A is exactly "Type of Construction"\nc30-release-check: 1 errors, 0 warnings, 10 info\n', ''))

    def test_unexpected_row(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        del sh['Table1'][12]
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 13 layout error: unexpected row "New single family"\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_block_order(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table2', 18, 1, 'Total Private Construction')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 18 layout error: block row "Total Private Construction" is out of order\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_dup_category(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 22, 1, '    Office')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 22 layout error: row "Office" appears twice in the public block\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_no_label(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 23, 2, 5)
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 23 layout error: numbers in a row without a label in column A\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_inf_number(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 16, 4, '9e999')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 16 number error: "Office" column 4 is not a number: "9e999"\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 10 info\n', ''))

    def test_beyond_col(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 6, 10, 1)
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 6 layout error: unexpected value in column 10\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_incomplete(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        del sh['Table3'][18:]
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table3 - layout error: the total, private and public blocks are not all complete\nc30-release-check: 1 errors, 0 warnings, 10 info\n', ''))

    def test_label_ctrl(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 17, 1, '    Lodg\x85ing ')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (0, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodg ing" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 0 errors, 0 warnings, 10 info\n', ''))

    def test_not_zip(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        raw = b'hello'
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'c30-release-check: error: release.xlsx: not an .xlsx file (not a zip archive)\n'))

    def test_doctype(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        raw = patch('xl/workbook.xml', lambda d: d.replace(b'<workbook', b'<!DOCTYPE x><workbook', 1))
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'c30-release-check: error: release.xlsx: workbook part has a DTD: xl/workbook.xml\n'))

    def test_missing_workbook(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        raw = patch('xl/workbook.xml', lambda d: None)
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'c30-release-check: error: release.xlsx: missing workbook part xl/workbook.xml\n'))

    def test_bad_sst(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        raw = patch('xl/worksheets/sheet1.xml', lambda d: d.replace(b'<c r="A1" t="s"><v>0</v>', b'<c r="A1" t="s"><v>-1</v>', 1))
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'c30-release-check: error: release.xlsx: bad shared string index in xl/worksheets/sheet1.xml\n'))

    def test_no_ref(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        raw = patch('xl/worksheets/sheet1.xml', lambda d: d.replace(b'<c r="A1" ', b'<c ', 1))
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'c30-release-check: error: release.xlsx: cell without a valid reference in xl/worksheets/sheet1.xml\n'))

    def test_bad_xml(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        raw = patch('xl/worksheets/sheet2.xml', lambda d: d[:-5])
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'c30-release-check: error: release.xlsx: workbook part is not valid XML: xl/worksheets/sheet2.xml\n'))

    def test_unreadable(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        args = ['missing.xlsx']
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'c30-release-check: error: cannot read "missing.xlsx"\n'))

    def test_no_args(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        args = []
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'usage: c30-release-check [--text RELEASE.txt] [--series PRIVSATIME.xlsx] [--json] RELEASE.xlsx\nc30-release-check: error: the release workbook is required\n'))

    def test_unknown_opt(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        args = ['--verbose', 'release.xlsx']
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'usage: c30-release-check [--text RELEASE.txt] [--series PRIVSATIME.xlsx] [--json] RELEASE.xlsx\nc30-release-check: error: unknown option "--verbose"\n'))

    def test_json_twice(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        args = ['--json', '--json', 'release.xlsx']
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'usage: c30-release-check [--text RELEASE.txt] [--series PRIVSATIME.xlsx] [--json] RELEASE.xlsx\nc30-release-check: error: --json given twice\n'))

    def test_two_books(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        args = ['release.xlsx', 'other.xlsx']
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'usage: c30-release-check [--text RELEASE.txt] [--series PRIVSATIME.xlsx] [--json] RELEASE.xlsx\nc30-release-check: error: only one release workbook may be given\n'))

    def test_space_path(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        args = ['my release.xlsx']
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'usage: c30-release-check [--text RELEASE.txt] [--series PRIVSATIME.xlsx] [--json] RELEASE.xlsx\nc30-release-check: error: file names must not be empty or contain spaces or control characters: "my release.xlsx"\n'))

    def test_help(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        args = ['--help']
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (0, 'usage: c30-release-check [--text RELEASE.txt] [--series PRIVSATIME.xlsx] [--json] RELEASE.xlsx\n', ''))
        self.assertEqual(run(['-h']), result)

    def test_block_no_nonres(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        del sh['Table1'][7]
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 11 layout error: unexpected row "Total Private Construction"\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_residential_twice(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 14, 1, 'Residential')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 14 layout error: unexpected row "Residential"\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_block_row_twice(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 18, 1, 'Total Private Construction')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 18 layout error: block row "Total Private Construction" is out of order\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_month_header_not_month(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 4, 2, 'March 2031')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 4 layout error: column 2 header is not a month such as "Oct 2026p"\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_pct_header_not_month(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 4, 9, 'Year ago')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 4 layout error: column 9 header is not a month such as "Oct 2026p"\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_t1_extra_header(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 4, 10, 'Note')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 4 layout error: unexpected header in column 10\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_t2_extra_header(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table2', 4, 11, 'Note')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 4 layout error: unexpected header in column 11\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_t3_extra_header(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table3', 5, 7, 'Note')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table3 5 layout error: unexpected header in column 7\nc30-release-check: 1 errors, 0 warnings, 10 info\n', ''))

    def test_row_before_total(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 6, 1, 'Something')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 6 layout error: data row before the "Total Construction" row\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_both_not_total(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 17, 1, '    Parking'); setc(sh, 'Table1', 22, 1, '    Parking')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (0, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Parking" is in the private and public blocks but not the total block\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 0 errors, 0 warnings, 9 info\n', ''))

    def test_label_footnote_space(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 16, 1, '    Office 2 ')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (0, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 0 errors, 0 warnings, 10 info\n', ''))

    def test_damaged_zip(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        raw = patch('xl/workbook.xml', lambda d: d, stored=True).replace(b'<sheetData>', b'<sheetDatb>', 1)
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'c30-release-check: error: release.xlsx: damaged .xlsx file: BadZipFile\n'))

    def test_no_sheets(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        raw = patch('xl/workbook.xml', lambda d: d.replace(b'<sheets>', b'<x>').replace(b'</sheets>', b'</x>'))
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'c30-release-check: error: release.xlsx: workbook lists no sheets\n'))

    def test_sheet_no_part(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        raw = patch('xl/_rels/workbook.xml.rels', lambda d: d.replace(b'Id="rId1"', b'Id="rId9"'))
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'c30-release-check: error: release.xlsx: sheet has no part: "Table1"\n'))

    def test_part_too_large(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        raw = patch('xl/worksheets/sheet3.xml', lambda d: d + b' ' * (64 * 1024 * 1024))
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'c30-release-check: error: release.xlsx: workbook part too large: xl/worksheets/sheet3.xml\n'))

    def test_empty_path(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        args = ['']
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'usage: c30-release-check [--text RELEASE.txt] [--series PRIVSATIME.xlsx] [--json] RELEASE.xlsx\nc30-release-check: error: file names must not be empty or contain spaces or control characters: ""\n'))

    def test_tab_path(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        args = ['a\tb.xlsx']
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'usage: c30-release-check [--text RELEASE.txt] [--series PRIVSATIME.xlsx] [--json] RELEASE.xlsx\nc30-release-check: error: file names must not be empty or contain spaces or control characters: "a\\tb.xlsx"\n'))

    def test_first_error_wins(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        args = ['release.xlsx', 'b c.xlsx']
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (2, '', 'usage: c30-release-check [--text RELEASE.txt] [--series PRIVSATIME.xlsx] [--json] RELEASE.xlsx\nc30-release-check: error: only one release workbook may be given\n'))

    def test_unreadable_no_name(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        def reader(path):
            raise OSError("disk error")
        stdout, stderr = io.StringIO(), io.StringIO()
        code = main(args, stdout, stderr, reader)
        result = (code, stdout.getvalue(), stderr.getvalue())
        self.assertEqual(result, (2, '', 'c30-release-check: error: cannot read "file"\n'))

    def test_huge_number(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table1', 16, 2, '1e30')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 9 sums error: category = private + public Mar 2031: "Office" is 132000, the parts add to 1000000000000000000000000022000 (gap -999999999999999999999999890000, allowed 2)\nrelease.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 16 percent error: "Office" percent change from a year earlier: published 10, recomputed 999999999999999999999999900\nrelease.xlsx Table1 16 percent error: "Office" percent change from the prior month: published 10, recomputed 999999999999999999999999900\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 3 errors, 0 warnings, 10 info\n', ''))

    def test_t2_ytd_header_not_month(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        setc(sh, 'Table2', 4, 9, 'Year ago')
        result = run(args, release=sh, raw=raw, inline=False)
        self.assertEqual(result, (1, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 4 layout error: column 9 header is not a month such as "Oct 2026p"\nc30-release-check: 1 errors, 0 warnings, 5 info\n', ''))

    def test_read_file_too_big(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        stdout, stderr = io.StringIO(), io.StringIO()
        with mock_patch("builtins.open", return_value=io.BytesIO(b'x' * (64 * 1024 * 1024 + 1))):
            code = main(args, stdout, stderr)
        result = (code, stdout.getvalue(), stderr.getvalue())
        self.assertEqual(result, (2, '', 'c30-release-check: error: release.xlsx: file is larger than 64 MiB\n'))

    def test_read_file_ok(self):
        sh = sheets()
        args = ['release.xlsx']
        raw = None
        stdout, stderr = io.StringIO(), io.StringIO()
        with mock_patch("builtins.open", return_value=io.BytesIO(build_xlsx(sh))):
            code = main(args, stdout, stderr)
        result = (code, stdout.getvalue(), stderr.getvalue())
        self.assertEqual(result, (0, 'release.xlsx Table1 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table1 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table1 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table1 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nc30-release-check: 0 errors, 0 warnings, 10 info\n', ''))

    def test_table2_ytd_sums(self):
        sh = sheets()
        setc(sh, 'Table2', 6, 8, 2200)
        setc(sh, 'Table2', 6, 9, 2000)
        code, out, err = run(['release.xlsx'], release=sh)
        self.assertEqual((code, err), (1, ''))
        self.assertIn('release.xlsx Table2 6 sums error: total = residential + nonresidential YTD Mar 2031: "Total Construction" is 2200, the parts add to 1562000 (gap -1559800, allowed 2)\n', out)
        self.assertIn('release.xlsx Table2 6 sums error: total = residential + nonresidential YTD Mar 2030: "Total Construction" is 2000, the parts add to 1420000 (gap -1418000, allowed 2)\n', out)
        self.assertIn('release.xlsx Table2 6 sums error: total = private + public YTD Mar 2031: "Total Construction" is 2200, the parts add to 1562000 (gap -1559800, allowed 2)\n', out)
        self.assertIn('release.xlsx Table2 6 sums error: total = private + public YTD Mar 2030: "Total Construction" is 2000, the parts add to 1420000 (gap -1418000, allowed 2)\n', out)
        self.assertNotIn('percent error', out)

    def test_doctype_utf16(self):
        def add_utf16_dtd(data):
            text = data.decode('utf-8').replace('encoding="UTF-8"', 'encoding="UTF-16"', 1)
            text = text.replace('<workbook', '<!DOCTYPE workbook [<!ENTITY x "y">]><workbook', 1)
            return text.encode('utf-16')

        raw = patch('xl/workbook.xml', add_utf16_dtd)
        result = run(['release.xlsx'], raw=raw)
        self.assertEqual(result, (2, '', 'c30-release-check: error: release.xlsx: workbook part has a DTD: xl/workbook.xml\n'))

    def test_doctype_utf16be_no_bom(self):
        def add_utf16be_dtd(data):
            text = data.decode('utf-8').replace('encoding="UTF-8"', 'encoding="UTF-16BE"', 1)
            text = text.replace('<workbook', '<!DOCTYPE workbook><workbook', 1)
            return text.encode('utf-16-be')

        raw = patch('xl/workbook.xml', add_utf16be_dtd)
        result = run(['release.xlsx'], raw=raw)
        self.assertEqual(result, (2, '', 'c30-release-check: error: release.xlsx: workbook part has a DTD: xl/workbook.xml\n'))

    def test_clean_utf16_workbook(self):
        def to_utf16(data):
            return data.decode('utf-8').replace('encoding="UTF-8"', 'encoding="UTF-16"', 1).encode('utf-16')

        raw = patch('xl/workbook.xml', to_utf16)
        code, out, err = run(['release.xlsx'], raw=raw)
        self.assertEqual((code, out, err), (0, BASELINE, ''))

    def test_corrupt_deflate_member(self):
        src = build_xlsx(sheets())
        buf = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(src), 'r') as zin, zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                zout.writestr(item.filename, zin.read(item.filename))
        raw = bytearray(buf.getvalue())
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            info = archive.getinfo('xl/workbook.xml')
            self.assertEqual(info.compress_type, zipfile.ZIP_DEFLATED)
            offset = info.header_offset
            name_len, extra_len = struct.unpack_from('<HH', raw, offset + 26)
            data_start = offset + 30 + name_len + extra_len
            data_end = data_start + info.compress_size
        raw[data_start:data_end] = b'\xff' * (data_end - data_start)
        result = run(['release.xlsx'], raw=bytes(raw))
        self.assertEqual(result, (2, '', 'c30-release-check: error: release.xlsx: damaged .xlsx file: error\n'))

    def test_cli_loads_without_zlib(self):
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        script = (
            "import sys\n"
            "sys.modules['zlib'] = None\n"
            "from c30_release_check.cli import main\n"
            "raise SystemExit(main(['--help'], sys.stdout, sys.stderr))\n"
        )
        proc = subprocess.run(
            [sys.executable, '-B', '-c', script],
            cwd=project_root,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn('usage:', proc.stdout.lower())

