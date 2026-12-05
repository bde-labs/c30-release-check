import re
from .layout import MONTHS
from .model import Finding, clean, fmt, number, quote


def check_series(file, sheets, table):
    findings = []
    def add(row, check, severity, message):
        findings.append(Finding(file, 'series', row, check, severity, message))
    if 'Private SA' not in sheets:
        add(0, 'layout', 'error', 'sheet "Private SA" not found')
        return findings
    cells = sheets['Private SA']
    headers = sorted(r for (r, c), v in cells.items() if c == 1 and clean(v) == 'Date')
    if not headers:
        add(0, 'layout', 'error', 'no header row with "Date" in column A')
        return findings
    h = headers[0]
    labels = ['Total Private Construction', 'Residential (inc. Improvements)', 'Nonresidential']
    cols = {}
    for (r, c), value in sorted(cells.items()):
        label = clean(value)
        if r == h and label in labels:
            if label in cols:
                add(h, 'layout', 'error', 'column %s appears twice' % quote(label))
                return findings
            cols[label] = c
    if len(cols) != 3:
        add(h, 'layout', 'error', 'missing the private total, residential or nonresidential column')
        return findings
    if table is None:
        add(0, 'skipped', 'info', 'Table1 comparison not run: the release has a Table1 layout error')
    seen = {}
    for row in sorted({r for r, c in cells if r > h}):
        m = re.fullmatch(r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)-([0-9]{2})([pr]?)', cells.get((row, 1), '').strip())
        if not m:
            if any(r == row and c >= 2 for r, c in cells):
                add(row, 'layout', 'error', 'row has numbers but column A is not a month such as "Oct-26"')
                return findings
            continue
        year = int(m.group(2)) + (1900 if int(m.group(2)) >= 93 else 2000)
        month = '%s %d' % (m.group(1), year)
        if month in seen:
            add(row, 'layout', 'error', month + ' appears twice')
            return findings
        values = [number(cells.get((row, cols[label]), '')) for label in labels]
        seen[month] = (row, values)
        for name, value in zip(('block-total', 'residential', 'nonresidential'), values):
            if value is None:
                add(row, 'number', 'error', '%s %s is not a number' % (month, name))
        if all(v is not None for v in values):
            t, res, nonres = values
            gap = t - res - nonres
            if abs(gap) > 1:
                add(row, 'series-sum', 'warning', '%s: total %s, residential + nonresidential %s (gap %s)' % (month, fmt(t), fmt(res + nonres), fmt(gap)))
    if table is not None:
        block = table['blocks'][1]
        for col in range(2, 8):
            month = clean(table['cells'].get((table['header'], col), ''), False).rstrip('pr')
            if month not in seen:
                continue
            row, values = seen[month]
            for key, name, value in zip(('row', 'res', 'nonres'), ('private total', 'private residential', 'private nonresidential'), values):
                a = number(table['cells'].get((block[key], col), ''))
                if a is not None and value is not None and a != value:
                    add(row, 'series-mismatch', 'error', '%s %s: Table1 %s, series %s' % (month, name, fmt(a), fmt(value)))
    return findings
