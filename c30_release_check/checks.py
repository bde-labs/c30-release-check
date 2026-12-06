from fractions import Fraction
from .model import Finding, clean, fmt, number, quote
from .layout import NAMES


def check_table(file, name, table):
    cells, rows, blocks = table['cells'], table['rows'], table['blocks']
    findings = []
    values = {}
    def add(row, check, severity, message):
        findings.append(Finding(file, name, row, check, severity, message))
    def label(row):
        return clean(cells.get((row, 1), ''))
    def skipped(row, message):
        add(row, 'skipped', 'info', message)
    for row in rows:
        for col in range(2, table['last'] + 1):
            raw = cells.get((row, col), '')
            value = number(raw)
            values[row, col] = value
            if value is None:
                add(row, 'number', 'error', '%s column %d is not a number: %s' % (quote(label(row)), col, quote(raw)))
    sum_cols = range(2, 10) if name == 'Table2' else range(2, 8)
    def sums(left, parts, what):
        for col in sum_cols:
            nums = [values[left, col]] + [values[r, col] for r in parts]
            if any(n is None for n in nums):
                continue
            total = sum(nums[1:], Fraction())
            gap = nums[0] - total
            if abs(gap) > len(parts):
                month = clean(cells[table['header'], col], False).rstrip('pr')
                if name == 'Table2' and col in (8, 9):
                    month = 'YTD ' + month
                add(left, 'sums', 'error', '%s %s: %s is %s, the parts add to %s (gap %s, allowed %d)' % (what, month, quote(label(left)), fmt(nums[0]), fmt(total), fmt(gap), len(parts)))
    for block, blockname in zip(blocks, NAMES):
        sums(block['row'], [block['res'], block['nonres']], blockname + ' = residential + nonresidential')
    for key, blockname in [('row', 'total'), ('res', 'residential'), ('nonres', 'nonresidential')]:
        sums(blocks[0][key], [blocks[1][key], blocks[2][key]], blockname + ' = private + public')
    total, private, public = [b['categories'] for b in blocks]
    for category in sorted(private.keys() & public.keys()):
        if category in total:
            sums(total[category], [private[category], public[category]], 'category = private + public')
        else:
            skipped(private[category], '%s is in the private and public blocks but not the total block' % quote(category))
    for category in sorted(private.keys() ^ public.keys()):
        blockname, mapping = ('private', private) if category in private else ('public', public)
        skipped(mapping[category], '%s is shown only in the %s block; its sum cannot be tested' % (quote(category), blockname))
    for block in blocks:
        for category, row in block['detail'].items():
            skipped(row, '%s is residential detail; the footnotes say residential includes parts not shown' % quote(category))
    if total:
        sums(blocks[0]['nonres'], list(total.values()), 'nonresidential = listed categories')
    for block, blockname in zip(blocks[1:], NAMES[1:]):
        skipped(block['nonres'], blockname + ' nonresidential against its listed categories: some categories are not shown separately')
    comparisons = [(8, 2, 3, 'percent change from the prior month'), (9, 2, 7, 'percent change from a year earlier')] if name == 'Table1' else [(10, 8, 9, 'year-to-date percent change')]
    for row in rows:
        for pubcol, currcol, basecol, what in comparisons:
            published, current, base = (values[row, col] for col in (pubcol, currcol, basecol))
            if published is None or current is None or base is None:
                continue
            prefix = '%s %s: ' % (quote(label(row)), what)
            if base == 0:
                skipped(row, prefix + 'the base value is zero')
            else:
                recomputed = (current - base) * 100 / base
                if abs(published - recomputed) > Fraction(501, 10000):
                    add(row, 'percent', 'error', prefix + 'published %s, recomputed %s' % (fmt(published), fmt(recomputed)))
    return findings
