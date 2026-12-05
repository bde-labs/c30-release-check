import json
import math
import re
import unicodedata
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction


@dataclass(frozen=True)
class Finding:
    file: str
    table: str
    row: int
    check: str
    severity: str
    message: str


def quote(text):
    return json.dumps(text, ensure_ascii=True)


def clean(text, footnotes=True):
    text = ''.join(' ' if c.isspace() or unicodedata.category(c) == 'Cc' else c for c in text)
    text = ' '.join(text.split())
    return re.sub(r'[0-9]+$', '', text).strip() if footnotes else text


def number(text):
    text = text.strip()
    if not re.fullmatch(r'-?[0-9]+(\.[0-9]+)?([eE][-+]?[0-9]{1,3})?', text):
        return None
    value = float(text)
    return Fraction(Decimal(repr(value))) if math.isfinite(value) else None


def round_half_up(value, places):
    scaled = abs(value) * 10 ** places
    result = (2 * scaled.numerator + scaled.denominator) // (2 * scaled.denominator)
    return -result if value < 0 else result


def fmt(value):
    n = round_half_up(value, 4)
    sign = '-' if n < 0 else ''
    n = abs(n)
    return (sign + str(n // 10000) + '.' + ('%04d' % (n % 10000))).rstrip('0').rstrip('.')
