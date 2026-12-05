import copy
import json
import unittest
from .fixtures import run, sheets, setc, sset, series_rows
from .test_release import BASELINE
from .textfix import TEXT
from c30_release_check.cli import USAGE


class TextSeriesTests(unittest.TestCase):
    def check_case(self, name, expected, kind, code):
        sh = sheets()
        text = TEXT
        rows = series_rows()
        series = {'Private SA': rows}
        args = ['--text', 'release.txt', 'release.xlsx'] if name in TEXT_NAMES else ['--series', 'series.xlsx', 'release.xlsx']
        if name == 'text_bom': text = b'\xef\xbb\xbf' + TEXT.encode()
        if name == 'moe_mismatch': text = text.replace('(±0.8 percent)', '(±0.9 percent)')
        changes = {'ytd_column': (7, 4, 0.7), 'year_column': (7, 6, 0.9), 'month_column': (23, 5, 2.4), 'se_not_number': (7, 5, 'NA')}
        if name in changes: setc(sh, 'Table3', *changes[name])
        replacements = {'star_missing': ('(±3.8 percent)* below', '(±3.8 percent) below'), 'star_extra': ('10.0 percent\n(±0.5 percent) above', '10.0 percent\n(±0.5 percent)* above'), 'star_tie': ('0.4 percent (±0.5 percent)*', '0.5 percent (±0.5 percent)*'), 'billion_off': ('$781.0 billion\nTotal', '$781.1 billion\nTotal'), 'billion_split': ('$200.0\nbillion.', '$200.1\nbillion.'), 'curly_quote': ('"2.3', '“2.3')}
        if name in replacements: text = text.replace(*replacements[name])
        inserts = {'unmapped_subject': 'Water construction was at a seasonally adjusted annual rate, 1.0 percent (±2.0 percent)* above the revised February estimate.', 'no_se_row': 'Educational construction was at a seasonally adjusted annual rate, 1.0 percent (±2.0 percent)* above the revised February estimate.'}
        if name in inserts: text = text.replace('EXPLANATORY NOTES', inserts[name] + '\nEXPLANATORY NOTES')
        if name == 'no_comparison': text = text.replace('Private Construction\n', 'The level is 10.0 percent (±0.8 percent) above the average.\nPrivate Construction\n', 1)
        if name == 'before_section': text = 'Spending was 1.0 percent (±0.8 percent) above the revised February estimate.\n' + text
        if name == 'notes_sentence': text += 'The total was 1.0 percent (±0.8 percent) above the revised February estimate.\n'
        if name == 'text_not_utf8': text = b'\xff\xfe abc'
        if name == 'text_nul': text = b'abc\x00'
        if name == 'text_too_big': text = b'a' * (4 * 1024 * 1024 + 1)
        if name == 'text_layout_skip': sh['T3'] = sh.pop('Table3')
        series_changes = {'series_mismatch': (6, 2, 500001), 'series_nonres_mismatch': (5, 5, 220001), 'series_sum': (10, 3, 299998), 'series_col_missing': (4, 5, 'Nonres'), 'series_col_twice': (4, 6, 'Nonresidential'), 'series_no_header': (4, 1, 'Month'), 'series_dup_month': (7, 1, 'Feb-31'), 'series_bad_date': (8, 1, '2030-12'), 'series_number': (9, 3, '(S)'), 'series_no_table1': (10, 3, 299998), 'json_all': (10, 3, 299998)}
        if name in series_changes: series = sset(rows, *series_changes[name])
        if name == 'series_sheet_missing': series = {'Private NSA': rows}
        if name == 'series_years': rows[17:17] = [['Jan-93', 1000, 600, 100, 300, 10], ['Jan-05', 1000, 600, 100, 300, 10], ['Dec-92', 1000, 600, 100, 300, 10]]
        if name == 'series_no_table1': sh['Table 1'] = sh.pop('Table1')
        if name == 'series_not_zip': series = b'hello'
        arg_cases = {'series_missing_file': ['--series', 'nope.xlsx', 'release.xlsx'], 'text_missing_value': ['release.xlsx', '--text'], 'text_value_is_option': ['--text', '--json', 'release.xlsx'], 'series_twice': ['--series', 'a.xlsx', '--series', 'b.xlsx', 'release.xlsx'], 'text_path_space': ['--text', 'my text.txt', 'release.xlsx'], 'text_twice': ['--text', 'a.txt', '--text', 'b.txt', 'release.xlsx'], 'series_missing_value': ['release.xlsx', '--series'], 'series_empty_path': ['--series', '', 'release.xlsx'], 'text_file_missing': ['--text', 'x.txt', 'release.xlsx']}
        if name in arg_cases: args = arg_cases[name]
        if name == 'json_all':
            args = ['--json', '--text', 'release.txt', '--series', 'series.xlsx', 'release.xlsx']
            text = text.replace('(±0.8 percent)', '(±0.9 percent)')
        result = run(args, release=sh, text=text, series=series)
        if kind == 'added':
            prefix = BASELINE.rsplit('c30-release-check:', 1)[0]
            if name == 'text_layout_skip':
                prefix = prefix + 'release.xlsx Table3 - layout error: sheet Table3 not found\n'
                expected = expected.split('\n', 1)[1]
            expected = prefix + expected
            self.assertEqual(result, (code, expected, ''))
        elif kind == 'stdout': self.assertEqual(result, (code, expected, ''))
        else: self.assertEqual(result, (code, '', expected))


TEXT_NAMES = {'text_layout_skip', 'star_tie', 'star_missing', 'curly_quote', 'text_too_big', 'text_bom', 'no_comparison', 'before_section', 'no_se_row', 'notes_sentence', 'unmapped_subject', 'star_extra', 'se_not_number', 'billion_off', 'text_file_missing', 'year_column', 'moe_mismatch', 'text_clean', 'month_column', 'text_not_utf8', 'ytd_column', 'text_nul', 'billion_split'}

def test_text_clean(self):
    self.check_case('text_clean', 'release.txt text 22 skipped info: "2.3 percent (\\u00b13.1 percent) above" is the quoted example in the notes\nc30-release-check: 0 errors, 0 warnings, 11 info\n', 'added', 0)
TextSeriesTests.test_text_clean = test_text_clean

def test_text_bom(self):
    self.check_case('text_bom', 'release.txt text 22 skipped info: "2.3 percent (\\u00b13.1 percent) above" is the quoted example in the notes\nc30-release-check: 0 errors, 0 warnings, 11 info\n', 'added', 0)
TextSeriesTests.test_text_bom = test_text_bom

def test_moe_mismatch(self):
    self.check_case('moe_mismatch', 'release.txt text 5 moe-mismatch error: "10.0 percent (\\u00b10.9 percent) above": margin should be 0.8 (1.645 x standard error 0.5, Table3 row 7)\nrelease.txt text 22 skipped info: "2.3 percent (\\u00b13.1 percent) above" is the quoted example in the notes\nc30-release-check: 1 errors, 0 warnings, 11 info\n', 'added', 1)
TextSeriesTests.test_moe_mismatch = test_moe_mismatch

def test_ytd_column(self):
    self.check_case('ytd_column', 'release.txt text 7 moe-mismatch error: "10.0 percent (\\u00b11.0 percent) above": margin should be 1.2 (1.645 x standard error 0.7, Table3 row 7)\nrelease.txt text 22 skipped info: "2.3 percent (\\u00b13.1 percent) above" is the quoted example in the notes\nc30-release-check: 1 errors, 0 warnings, 11 info\n', 'added', 1)
TextSeriesTests.test_ytd_column = test_ytd_column

def test_year_column(self):
    self.check_case('year_column', 'release.txt text 6 moe-mismatch error: "10.0 percent (\\u00b11.3 percent) above": margin should be 1.5 (1.645 x standard error 0.9, Table3 row 7)\nrelease.txt text 22 skipped info: "2.3 percent (\\u00b13.1 percent) above" is the quoted example in the notes\nc30-release-check: 1 errors, 0 warnings, 11 info\n', 'added', 1)
TextSeriesTests.test_year_column = test_year_column

def test_month_column(self):
    self.check_case('month_column', 'release.txt text 19 moe-mismatch error: "0.1 percent (\\u00b13.8 percent)* below": margin should be 3.9 (1.645 x standard error 2.4, Table3 row 23)\nrelease.txt text 22 skipped info: "2.3 percent (\\u00b13.1 percent) above" is the quoted example in the notes\nc30-release-check: 1 errors, 0 warnings, 11 info\n', 'added', 1)
TextSeriesTests.test_month_column = test_month_column

def test_star_missing(self):
    self.check_case('star_missing', 'release.txt text 19 star-rule error: "0.1 percent (\\u00b13.8 percent) below" needs an asterisk (change 0.1, margin 3.8)\nrelease.txt text 22 skipped info: "2.3 percent (\\u00b13.1 percent) above" is the quoted example in the notes\nc30-release-check: 1 errors, 0 warnings, 11 info\n', 'added', 1)
TextSeriesTests.test_star_missing = test_star_missing

def test_star_extra(self):
    self.check_case('star_extra', 'release.txt text 10 star-rule error: "10.0 percent (\\u00b10.5 percent)* above" must not have an asterisk (change 10.0, margin 0.5)\nrelease.txt text 22 skipped info: "2.3 percent (\\u00b13.1 percent) above" is the quoted example in the notes\nc30-release-check: 1 errors, 0 warnings, 11 info\n', 'added', 1)
TextSeriesTests.test_star_extra = test_star_extra

def test_star_tie(self):
    self.check_case('star_tie', 'release.txt text 14 star-tie info: "0.5 percent (\\u00b10.5 percent)* above": the change equals the margin; the asterisk is not tested\nrelease.txt text 22 skipped info: "2.3 percent (\\u00b13.1 percent) above" is the quoted example in the notes\nc30-release-check: 0 errors, 0 warnings, 12 info\n', 'added', 0)
TextSeriesTests.test_star_tie = test_star_tie

def test_billion_off(self):
    self.check_case('billion_off', 'release.txt text 2 billion-mismatch error: "$781.1 billion" matches no Table1 or Table2 value divided by 1,000\nrelease.txt text 22 skipped info: "2.3 percent (\\u00b13.1 percent) above" is the quoted example in the notes\nc30-release-check: 1 errors, 0 warnings, 11 info\n', 'added', 1)
TextSeriesTests.test_billion_off = test_billion_off

def test_billion_split(self):
    self.check_case('billion_split', 'release.txt text 14 billion-mismatch error: "$200.1 billion" matches no Table1 or Table2 value divided by 1,000\nrelease.txt text 22 skipped info: "2.3 percent (\\u00b13.1 percent) above" is the quoted example in the notes\nc30-release-check: 1 errors, 0 warnings, 11 info\n', 'added', 1)
TextSeriesTests.test_billion_split = test_billion_split

def test_unmapped_subject(self):
    self.check_case('unmapped_subject', 'release.txt text 21 unmapped info: "1.0 percent (\\u00b12.0 percent)* above": no known subject or comparison in this sentence\nrelease.txt text 23 skipped info: "2.3 percent (\\u00b13.1 percent) above" is the quoted example in the notes\nc30-release-check: 0 errors, 0 warnings, 12 info\n', 'added', 0)
    for separator, mapped in [('.', True), ('. The rate is ', False), ('! The rate is ', False), ('? The rate is ', False)]:
        text = 'Private Construction\nprivate construction' + separator + '1.0 percent (±0.5 percent) above the revised February estimate.'
        code, out, err = run(['--json', '--text', 'release.txt', 'release.xlsx'], release=sheets(), text=text)
        self.assertEqual(err, '')
        checks = [item['check'] for item in json.loads(out)['findings'] if item['table'] == 'text']
        self.assertEqual('unmapped' not in checks, mapped)
TextSeriesTests.test_unmapped_subject = test_unmapped_subject

def test_no_se_row(self):
    self.check_case('no_se_row', 'release.txt text 21 unmapped info: "1.0 percent (\\u00b12.0 percent)* above": Table3 has no standard error for this subject\nrelease.txt text 23 skipped info: "2.3 percent (\\u00b13.1 percent) above" is the quoted example in the notes\nc30-release-check: 0 errors, 0 warnings, 12 info\n', 'added', 0)
TextSeriesTests.test_no_se_row = test_no_se_row

def test_no_comparison(self):
    self.check_case('no_comparison', 'release.txt text 9 unmapped info: "10.0 percent (\\u00b10.8 percent) above": no known subject or comparison in this sentence\nrelease.txt text 23 skipped info: "2.3 percent (\\u00b13.1 percent) above" is the quoted example in the notes\nc30-release-check: 0 errors, 0 warnings, 12 info\n', 'added', 0)
TextSeriesTests.test_no_comparison = test_no_comparison

def test_before_section(self):
    self.check_case('before_section', 'release.txt text 1 unmapped info: "1.0 percent (\\u00b10.8 percent) above": no known subject or comparison in this sentence\nrelease.txt text 23 skipped info: "2.3 percent (\\u00b13.1 percent) above" is the quoted example in the notes\nc30-release-check: 0 errors, 0 warnings, 12 info\n', 'added', 0)
TextSeriesTests.test_before_section = test_before_section

def test_curly_quote(self):
    self.check_case('curly_quote', 'release.txt text 22 skipped info: "2.3 percent (\\u00b13.1 percent) above" is the quoted example in the notes\nc30-release-check: 0 errors, 0 warnings, 11 info\n', 'added', 0)
TextSeriesTests.test_curly_quote = test_curly_quote

def test_se_not_number(self):
    self.check_case('se_not_number', 'release.txt text 5 unmapped info: "10.0 percent (\\u00b10.8 percent) above": Table3 has no standard error for this subject\nrelease.txt text 22 skipped info: "2.3 percent (\\u00b13.1 percent) above" is the quoted example in the notes\nc30-release-check: 0 errors, 0 warnings, 12 info\n', 'added', 0)
TextSeriesTests.test_se_not_number = test_se_not_number

def test_text_not_utf8(self):
    self.check_case('text_not_utf8', 'c30-release-check: error: release.txt: text file is not UTF-8\n', 'stderr', 2)
TextSeriesTests.test_text_not_utf8 = test_text_not_utf8

def test_text_nul(self):
    self.check_case('text_nul', 'c30-release-check: error: release.txt: text file contains a NUL byte\n', 'stderr', 2)
TextSeriesTests.test_text_nul = test_text_nul

def test_text_too_big(self):
    self.check_case('text_too_big', 'c30-release-check: error: release.txt: text file is larger than 4 MiB\n', 'stderr', 2)
TextSeriesTests.test_text_too_big = test_text_too_big

def test_text_layout_skip(self):
    self.check_case('text_layout_skip', 'release.xlsx Table3 - layout error: sheet Table3 not found\nrelease.txt text - skipped info: text not checked: the release has a layout error\nc30-release-check: 1 errors, 0 warnings, 11 info\n', 'added', 1)
TextSeriesTests.test_text_layout_skip = test_text_layout_skip

def test_series_clean(self):
    self.check_case('series_clean', 'c30-release-check: 0 errors, 0 warnings, 10 info\n', 'added', 0)
TextSeriesTests.test_series_clean = test_series_clean

def test_series_mismatch(self):
    self.check_case('series_mismatch', 'series.xlsx series 6 series-mismatch error: Feb 2031 private total: Table1 500000, series 500001\nc30-release-check: 1 errors, 0 warnings, 10 info\n', 'added', 1)
TextSeriesTests.test_series_mismatch = test_series_mismatch

def test_series_nonres_mismatch(self):
    self.check_case('series_nonres_mismatch', 'series.xlsx series 5 series-mismatch error: Mar 2031 private nonresidential: Table1 220000, series 220001\nc30-release-check: 1 errors, 0 warnings, 10 info\n', 'added', 1)
TextSeriesTests.test_series_nonres_mismatch = test_series_nonres_mismatch

def test_series_sum(self):
    self.check_case('series_sum', 'series.xlsx series 10 series-sum warning: Oct 2030: total 500000, residential + nonresidential 499998 (gap 2)\nc30-release-check: 0 errors, 1 warnings, 10 info\n', 'added', 0)
TextSeriesTests.test_series_sum = test_series_sum

def test_series_sheet_missing(self):
    self.check_case('series_sheet_missing', 'series.xlsx series - layout error: sheet "Private SA" not found\nc30-release-check: 1 errors, 0 warnings, 10 info\n', 'added', 1)
TextSeriesTests.test_series_sheet_missing = test_series_sheet_missing

def test_series_col_missing(self):
    self.check_case('series_col_missing', 'series.xlsx series 4 layout error: missing the private total, residential or nonresidential column\nc30-release-check: 1 errors, 0 warnings, 10 info\n', 'added', 1)
TextSeriesTests.test_series_col_missing = test_series_col_missing

def test_series_col_twice(self):
    self.check_case('series_col_twice', 'series.xlsx series 4 layout error: column "Nonresidential" appears twice\nc30-release-check: 1 errors, 0 warnings, 10 info\n', 'added', 1)
TextSeriesTests.test_series_col_twice = test_series_col_twice

def test_series_no_header(self):
    self.check_case('series_no_header', 'series.xlsx series - layout error: no header row with "Date" in column A\nc30-release-check: 1 errors, 0 warnings, 10 info\n', 'added', 1)
TextSeriesTests.test_series_no_header = test_series_no_header

def test_series_dup_month(self):
    self.check_case('series_dup_month', 'series.xlsx series 7 layout error: Feb 2031 appears twice\nc30-release-check: 1 errors, 0 warnings, 10 info\n', 'added', 1)
TextSeriesTests.test_series_dup_month = test_series_dup_month

def test_series_bad_date(self):
    self.check_case('series_bad_date', 'series.xlsx series 8 layout error: row has numbers but column A is not a month such as "Oct-26"\nc30-release-check: 1 errors, 0 warnings, 10 info\n', 'added', 1)
TextSeriesTests.test_series_bad_date = test_series_bad_date

def test_series_number(self):
    self.check_case('series_number', 'series.xlsx series 9 number error: Nov 2030 residential is not a number\nc30-release-check: 1 errors, 0 warnings, 10 info\n', 'added', 1)
TextSeriesTests.test_series_number = test_series_number

def test_series_years(self):
    self.check_case('series_years', 'series.xlsx series 18 series-sum warning: Jan 1993: total 1000, residential + nonresidential 900 (gap 100)\nseries.xlsx series 19 series-sum warning: Jan 2005: total 1000, residential + nonresidential 900 (gap 100)\nseries.xlsx series 20 series-sum warning: Dec 2092: total 1000, residential + nonresidential 900 (gap 100)\nc30-release-check: 0 errors, 3 warnings, 10 info\n', 'added', 0)
TextSeriesTests.test_series_years = test_series_years

def test_series_no_table1(self):
    self.check_case('series_no_table1', 'release.xlsx Table1 - layout error: sheet Table1 not found\nrelease.xlsx Table2 14 skipped info: "New single family" is residential detail; the footnotes say residential includes parts not shown\nrelease.xlsx Table2 15 skipped info: private nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 17 skipped info: "Lodging" is shown only in the private block; its sum cannot be tested\nrelease.xlsx Table2 20 skipped info: public nonresidential against its listed categories: some categories are not shown separately\nrelease.xlsx Table2 22 skipped info: "Highway and street" is shown only in the public block; its sum cannot be tested\nseries.xlsx series - skipped info: Table1 comparison not run: the release has a Table1 layout error\nseries.xlsx series 10 series-sum warning: Oct 2030: total 500000, residential + nonresidential 499998 (gap 2)\nc30-release-check: 1 errors, 1 warnings, 6 info\n', 'stdout', 1)
TextSeriesTests.test_series_no_table1 = test_series_no_table1

def test_series_not_zip(self):
    self.check_case('series_not_zip', 'c30-release-check: error: series.xlsx: not an .xlsx file (not a zip archive)\n', 'stderr', 2)
TextSeriesTests.test_series_not_zip = test_series_not_zip

def test_series_missing_file(self):
    self.check_case('series_missing_file', 'c30-release-check: error: cannot read "nope.xlsx"\n', 'stderr', 2)
TextSeriesTests.test_series_missing_file = test_series_missing_file

def test_text_missing_value(self):
    self.check_case('text_missing_value', 'usage: c30-release-check [--text RELEASE.txt] [--series PRIVSATIME.xlsx] [--json] RELEASE.xlsx\nc30-release-check: error: --text needs a file name\n', 'stderr', 2)
TextSeriesTests.test_text_missing_value = test_text_missing_value

def test_text_value_is_option(self):
    self.check_case('text_value_is_option', 'usage: c30-release-check [--text RELEASE.txt] [--series PRIVSATIME.xlsx] [--json] RELEASE.xlsx\nc30-release-check: error: --text needs a file name\n', 'stderr', 2)
TextSeriesTests.test_text_value_is_option = test_text_value_is_option

def test_series_twice(self):
    self.check_case('series_twice', 'usage: c30-release-check [--text RELEASE.txt] [--series PRIVSATIME.xlsx] [--json] RELEASE.xlsx\nc30-release-check: error: --series given twice\n', 'stderr', 2)
TextSeriesTests.test_series_twice = test_series_twice

def test_text_path_space(self):
    self.check_case('text_path_space', 'usage: c30-release-check [--text RELEASE.txt] [--series PRIVSATIME.xlsx] [--json] RELEASE.xlsx\nc30-release-check: error: file names must not be empty or contain spaces or control characters: "my text.txt"\n', 'stderr', 2)
TextSeriesTests.test_text_path_space = test_text_path_space

def test_json_all(self):
    self.check_case('json_all', '{"errors": 1, "findings": [{"check": "skipped", "file": "release.xlsx", "message": "\\"New single family\\" is residential detail; the footnotes say residential includes parts not shown", "row": 14, "severity": "info", "table": "Table1"}, {"check": "skipped", "file": "release.xlsx", "message": "private nonresidential against its listed categories: some categories are not shown separately", "row": 15, "severity": "info", "table": "Table1"}, {"check": "skipped", "file": "release.xlsx", "message": "\\"Lodging\\" is shown only in the private block; its sum cannot be tested", "row": 17, "severity": "info", "table": "Table1"}, {"check": "skipped", "file": "release.xlsx", "message": "public nonresidential against its listed categories: some categories are not shown separately", "row": 20, "severity": "info", "table": "Table1"}, {"check": "skipped", "file": "release.xlsx", "message": "\\"Highway and street\\" is shown only in the public block; its sum cannot be tested", "row": 22, "severity": "info", "table": "Table1"}, {"check": "skipped", "file": "release.xlsx", "message": "\\"New single family\\" is residential detail; the footnotes say residential includes parts not shown", "row": 14, "severity": "info", "table": "Table2"}, {"check": "skipped", "file": "release.xlsx", "message": "private nonresidential against its listed categories: some categories are not shown separately", "row": 15, "severity": "info", "table": "Table2"}, {"check": "skipped", "file": "release.xlsx", "message": "\\"Lodging\\" is shown only in the private block; its sum cannot be tested", "row": 17, "severity": "info", "table": "Table2"}, {"check": "skipped", "file": "release.xlsx", "message": "public nonresidential against its listed categories: some categories are not shown separately", "row": 20, "severity": "info", "table": "Table2"}, {"check": "skipped", "file": "release.xlsx", "message": "\\"Highway and street\\" is shown only in the public block; its sum cannot be tested", "row": 22, "severity": "info", "table": "Table2"}, {"check": "moe-mismatch", "file": "release.txt", "message": "\\"10.0 percent (\\\\u00b10.9 percent) above\\": margin should be 0.8 (1.645 x standard error 0.5, Table3 row 7)", "row": 5, "severity": "error", "table": "text"}, {"check": "skipped", "file": "release.txt", "message": "\\"2.3 percent (\\\\u00b13.1 percent) above\\" is the quoted example in the notes", "row": 22, "severity": "info", "table": "text"}, {"check": "series-sum", "file": "series.xlsx", "message": "Oct 2030: total 500000, residential + nonresidential 499998 (gap 2)", "row": 10, "severity": "warning", "table": "series"}], "info": 11, "warnings": 1}\n', 'stdout', 1)
TextSeriesTests.test_json_all = test_json_all

def test_text_twice(self):
    self.check_case('text_twice', 'usage: c30-release-check [--text RELEASE.txt] [--series PRIVSATIME.xlsx] [--json] RELEASE.xlsx\nc30-release-check: error: --text given twice\n', 'stderr', 2)
TextSeriesTests.test_text_twice = test_text_twice

def test_series_missing_value(self):
    self.check_case('series_missing_value', 'usage: c30-release-check [--text RELEASE.txt] [--series PRIVSATIME.xlsx] [--json] RELEASE.xlsx\nc30-release-check: error: --series needs a file name\n', 'stderr', 2)
TextSeriesTests.test_series_missing_value = test_series_missing_value

def test_series_empty_path(self):
    self.check_case('series_empty_path', 'usage: c30-release-check [--text RELEASE.txt] [--series PRIVSATIME.xlsx] [--json] RELEASE.xlsx\nc30-release-check: error: file names must not be empty or contain spaces or control characters: ""\n', 'stderr', 2)
TextSeriesTests.test_series_empty_path = test_series_empty_path

def test_notes_sentence(self):
    self.check_case('notes_sentence', 'release.txt text 22 skipped info: "2.3 percent (\\u00b13.1 percent) above" is the quoted example in the notes\nrelease.txt text 23 unmapped info: "1.0 percent (\\u00b10.8 percent) above": no known subject or comparison in this sentence\nc30-release-check: 0 errors, 0 warnings, 12 info\n', 'added', 0)
TextSeriesTests.test_notes_sentence = test_notes_sentence

def test_text_file_missing(self):
    self.check_case('text_file_missing', 'c30-release-check: error: cannot read "x.txt"\n', 'stderr', 2)
TextSeriesTests.test_text_file_missing = test_text_file_missing

