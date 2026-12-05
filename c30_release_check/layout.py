import re
from .model import clean, quote

MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
BLOCKS = ['Total Construction', 'Total Private Construction', 'Total Public Construction']
NAMES = ['total', 'private', 'public']


def layout(name, sheets):
    if name not in sheets:
        return None, (0, 'sheet ' + name + ' not found')
    cells = sheets[name]
    get = lambda r, c: cells.get((r, c), '')
    headers = sorted(r for (r, c), v in cells.items() if c == 1 and clean(v) == 'Type of Construction')
    if not headers:
        return None, (0, 'no header row whose column A is exactly "Type of Construction"')
    h = headers[0]
    if name == 'Table3':
        wants = ['Monthly estimate', 'Year-to-date estimate', 'Year-to-date change', 'Month-to-month change', 'Month-to-month change from prev. year']
        for col, want in enumerate(wants, 2):
            if clean(get(h, col), False) != want:
                return None, (h, 'column %d header is not %s' % (col, quote(want)))
        last = 6
    else:
        months = []
        for col in range(2, 8):
            m = re.fullmatch(r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) ([0-9]{4})([pr]?)', clean(get(h, col), False))
            if not m:
                return None, (h, 'column %d header is not a month such as "Oct 2026p"' % col)
            months.append(int(m.group(2)) * 12 + MONTHS.index(m.group(1)))
        if any(months[i] != months[0] - i for i in range(1, 5)):
            return None, (h, 'monthly columns are not consecutive months')
        if months[5] != months[0] - 12:
            return None, (h, 'column 7 is not the same month a year earlier')
        for col in (8, 9):
            m = re.fullmatch(r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) ([0-9]{4})([pr]?)', clean(get(h, col), False))
            if not m:
                return None, (h, 'column %d header is not a month such as "Oct 2026p"' % col)
            months.append(int(m.group(2)) * 12 + MONTHS.index(m.group(1)))
        if months[6:] != ([months[1], months[5]] if name == 'Table1' else [months[0], months[5]]):
            return None, (h, ('percent change' if name == 'Table1' else 'year-to-date') + ' headers do not name the ' + ('prior month and the year-earlier month' if name == 'Table1' else 'latest month and the year-earlier month'))
        last = 9 if name == 'Table1' else 10
        if name == 'Table2' and clean(get(h, 10)) != 'Percent change':
            return None, (h, 'column 10 header is not "Percent change"')
    extra = sorted(c for (r, c), v in cells.items() if r == h and c > last and clean(v, False))
    if extra:
        return None, (h, 'unexpected header in column %d' % extra[0])
    if name == 'Table3' and (clean(get(h-1, 2)) != 'Coefficient of variation' or clean(get(h-1, 4)) != 'Standard error'):
        return None, (h-1, 'missing "Coefficient of variation" and "Standard error" headings')
    rows = sorted({r for r, c in cells if r > h and c >= 2})
    for r in rows:
        label = clean(get(r, 1))
        if not label:
            return None, (r, 'numbers in a row without a label in column A')
        extra = [c for rr, c in cells if rr == r and c > last]
        if extra:
            return None, (r, 'unexpected value in column %d' % max(extra))
    blocks = []
    state = ''
    for r in rows:
        raw = get(r, 1)
        label = clean(raw)
        indent = raw.startswith(' ')
        if not indent and label in BLOCKS:
            if BLOCKS.index(label) != len(blocks):
                return None, (r, 'block row %s is out of order' % quote(label))
            if blocks and state != 'categories':
                return None, (r, 'unexpected row ' + quote(label))
            blocks.append({'row': r, 'res': 0, 'nonres': 0, 'detail': {}, 'categories': {}})
            state = 'block'
        elif not blocks:
            return None, (r, 'data row before the "Total Construction" row')
        elif not indent and label == 'Residential' and state == 'block':
            blocks[-1]['res'] = r
            state = 'detail'
        elif not indent and label == 'Nonresidential' and state == 'detail':
            blocks[-1]['nonres'] = r
            state = 'categories'
        elif indent and state in ('detail', 'categories'):
            block = blocks[-1]
            if label in block['detail'] or label in block['categories']:
                return None, (r, 'row %s appears twice in the %s block' % (quote(label), NAMES[len(blocks)-1]))
            block[state][label] = r
        else:
            return None, (r, 'unexpected row ' + quote(label))
    if len(blocks) != 3 or state != 'categories':
        return None, (0, 'the total, private and public blocks are not all complete')
    return {'cells': cells, 'rows': rows, 'blocks': blocks, 'header': h, 'last': last}, None
