import bisect
import re
from fractions import Fraction
from .model import Finding, number, quote, round_half_up, fmt
from .xlsx import InputError

MARGIN = re.compile(r'([0-9]+(?:\.[0-9]+)?) percent \(±([0-9]+(?:\.[0-9]+)?) percent\)(\*?) (above|below)')
BILLION = re.compile(r'\$([0-9]{1,3}(?:,[0-9]{3})*(?:\.[0-9])?) billion')
MONTHS = 'January|February|March|April|May|June|July|August|September|October|November|December'
BOUNDARY = re.compile(r'[.!?](?= [A-Z]|$)')


def decimal_key(text):
    """Order nonnegative decimal strings exactly without converting to integers."""
    whole, _, fraction = text.partition('.')
    whole = whole.lstrip('0') or '0'
    return len(whole), whole, fraction.rstrip('0')


def tenths_text(value):
    return '%s%d.%d' % ('-' if value < 0 else '', abs(value) // 10, abs(value) % 10)


def decode(data):
    if len(data) > 4 * 1024 * 1024:
        raise InputError('text file is larger than 4 MiB')
    if b'\x00' in data:
        raise InputError('text file contains a NUL byte')
    try:
        return data.decode('utf-8-sig')
    except UnicodeDecodeError:
        raise InputError('text file is not UTF-8')


def check_text(file, text, tables):
    lines, starts, sections = [], [], []
    section = None
    length = 0
    for row, line in enumerate(text.splitlines(), 1):
        line = ' '.join(line.split())
        if not line:
            continue
        section = {'Total Construction': 'total', 'Private Construction': 'private',
                   'Public Construction': 'public', 'EXPLANATORY NOTES': None}.get(line, section)
        if lines:
            length += 1
        starts.append(length)
        sections.append((row, section))
        lines.append(line)
        length += len(line)
    flat = ' '.join(lines)
    findings = []
    boundaries = [m.start() for m in BOUNDARY.finditer(flat)]
    def add(pos, check, severity, message):
        row = sections[bisect.bisect_right(starts, pos) - 1][0]
        findings.append(Finding(file, 'text', row, check, severity, message))
    for m in MARGIN.finditer(flat):
        q = quote(m.group())
        if m.start() and flat[m.start()-1] in '"“':
            add(m.start(), 'skipped', 'info', q + ' is the quoted example in the notes')
            continue
        preceding = bisect.bisect_left(boundaries, m.start())
        before = flat[boundaries[preceding - 1] + 1:m.start()] if preceding else flat[:m.start()]
        following = bisect.bisect_left(boundaries, m.end())
        end = boundaries[following] if following < len(boundaries) else len(flat)
        after = flat[m.end():end]
        section = sections[bisect.bisect_right(starts, m.start()) - 1][1]
        blocks = tables['Table3']['blocks']
        row = None
        if section == 'total':
            row = blocks[0]['row']
        elif section == 'private':
            for phrase, key in [('Nonresidential construction', 'nonres'), ('Residential construction', 'res'), ('private construction', 'row')]:
                if phrase in before:
                    row = blocks[1][key]
                    break
        elif section == 'public':
            for phrase, key in [('Educational construction', 'Educational'), ('Highway construction', 'Highway and street'), ('public construction', None)]:
                if phrase in before:
                    row = blocks[2]['categories'].get(key) if key else blocks[2]['row']
                    if row is None:
                        row = 0
                    break
        col = None
        if re.search(r'\bfirst ([0-9]+|[a-z]+) months\b', before + ' ' + after):
            col = 4
        elif re.search(r'\brevised (' + MONTHS + r')\b', after):
            col = 5
        elif re.search(r'\b(' + MONTHS + r') [0-9]{4}\b', after):
            col = 6
        if row is None or col is None:
            add(m.start(), 'unmapped', 'info', q + ': no known subject or comparison in this sentence')
            continue
        se = number(tables['Table3']['cells'].get((row, col), ''))
        if se is None:
            add(m.start(), 'unmapped', 'info', q + ': Table3 has no standard error for this subject')
            continue
        want = round_half_up(Fraction(329, 200) * se, 1)
        x, y = decimal_key(m.group(1)), decimal_key(m.group(2))
        if want < 0 or y != decimal_key(tenths_text(want)):
            add(m.start(), 'moe-mismatch', 'error', q + ': margin should be %s (1.645 x standard error %s, Table3 row %d)' % (tenths_text(want), fmt(se), row))
        if x == y:
            add(m.start(), 'star-tie', 'info', q + ': the change equals the margin; the asterisk is not tested')
        elif bool(m.group(3)) != (x < y):
            add(m.start(), 'star-rule', 'error', q + (' needs an asterisk' if x < y else ' must not have an asterisk') + ' (change %s, margin %s)' % (m.group(1), m.group(2)))
    allowed = set()
    for name, last in [('Table1', 7), ('Table2', 9)]:
        table = tables[name]
        for row in table['rows']:
            for col in range(2, last + 1):
                value = number(table['cells'].get((row, col), ''))
                if value is not None:
                    rounded = round_half_up(value / 1000, 1)
                    if rounded >= 0:
                        allowed.add(decimal_key(tenths_text(rounded)))
    for m in BILLION.finditer(flat):
        if decimal_key(m.group(1).replace(',', '')) not in allowed:
            add(m.start(), 'billion-mismatch', 'error', quote(m.group()) + ' matches no Table1 or Table2 value divided by 1,000')
    return findings
