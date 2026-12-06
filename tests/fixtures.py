"""Tiny made-up workbooks built in memory. Every number is invented."""
import io
import zipfile
from typing import Dict, List, Optional, Sequence, Union
from xml.sax.saxutils import escape

Cell = Union[None, str, int, float]
MONTHS = ["Mar\n2031p", "Feb\n2031r", "Jan\n2031r", "Dec\n2030", "Nov\n2030", "Mar\n2030"]
# (label as written in column A, base value in millions); indented rows start with spaces.
ROWS = [
    ("Total Construction", 710000), ("Residential", 310000), ("Nonresidential", 400000),
    ("    Office", 120000), ("    Lodging", 70000), ("    Highway and street ", 210000),
    ("Total Private Construction1", 500000), ("Residential2", 300000), ("    New single family", 120000),
    ("Nonresidential", 200000), ("    Office", 100000), ("    Lodging", 40000),
    ("Total Public Construction3", 210000), ("Residential", 10000), ("Nonresidential", 200000),
    ("    Office", 20000), ("    Highway and street", 150000),
]
# Standard errors (year-to-date change, month-to-month change, change from a year earlier).
SE = {0: (0.6, 0.5, 0.8), 6: (0.5, 0.3, 0.6), 7: (1.3, 0.8, 1.4), 9: (0.5, 0.3, 0.6),
      12: (1.0, 0.9, 1.4), 16: (2.6, 2.3, 3.0)}


def col_letter(n: int) -> str:
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def table1_rows() -> List[List[Cell]]:
    rows: List[List[Cell]] = [["Table 1. Value of Construction Put in Place, made-up test data by Type of Construction"],
                              [], [None] * 7 + ["Percent change\nMar 2031 from -"],
                              ["            Type of Construction\n"] + MONTHS + ["Feb\n2031", "Mar\n2030"], []]
    for label, base in ROWS:
        rows.append([label, base * 11 // 10] + [base] * 5 + [10, 10])
    rows += [[], ["p Preliminary r Revised"], ["1Includes categories not shown separately."]]
    return rows


def table2_rows() -> List[List[Cell]]:
    rows: List[List[Cell]] = [["Table 2. Value of Construction Put in Place, made-up test data"], [], [],
                              ["           Type of Construction\n"] + MONTHS + ["Mar\n2031", "Mar\n2030", "Percent change"], []]
    for label, base in ROWS:
        rows.append([label, base * 11 // 10] + [base] * 5 + [base * 22 // 10, base * 2, 10])
    return rows


def table3_rows() -> List[List[Cell]]:
    rows: List[List[Cell]] = [["Table 3. Coefficients of Variation and Standard Errors by Type of Construction"], [], [],
                              [None, "Coefficient of variation", None, "Standard error"],
                              ["             Type of Construction\n", "Monthly\nestimate", "Year-to-date\nestimate",
                               "Year-to-date\nchange", "Month-to-month\nchange", "Month-to-month\nchange from prev. year"], []]
    for i, (label, _) in enumerate(ROWS):
        ytd, mom, yoy = SE.get(i, (2.0, 1.5, 2.5))
        rows.append([label.rstrip("0123456789"), 1.2, 0.9, ytd, mom, yoy])
    rows += [[], ["NA Not applicable"]]
    return rows


def series_rows() -> List[List[Cell]]:
    rows: List[List[Cell]] = [["Value of Private Construction Put in Place - made-up test data"], [], [],
                              ["Date", "Total\n_x000D_Private Construction1", "Residential (inc. Improvements)2",
                               "New single family", "Nonresidential", "Office"]]
    labels = ["Mar-31p", "Feb-31r", "Jan-31r", "Dec-30", "Nov-30", "Oct-30", "Sep-30", "Aug-30",
              "Jul-30", "Jun-30", "May-30", "Apr-30", "Mar-30"]
    for i, lab in enumerate(labels):
        k = 11 if i == 0 else 10
        rows.append([lab] + [v * k // 10 for v in (500000, 300000, 120000, 200000, 100000)])
    rows += [[], ["Source: made-up test data."]]
    return rows


def release_sheets() -> Dict[str, List[List[Cell]]]:
    return {"Table1": table1_rows(), "Table2": table2_rows(), "Table3": table3_rows()}


def build_xlsx(sheets: Dict[str, Sequence[Sequence[Cell]]], inline: bool = False) -> bytes:
    shared: List[str] = []
    index: Dict[str, int] = {}
    parts: Dict[str, str] = {}
    for n, (name, rows) in enumerate(sheets.items(), start=1):
        xml_rows = []
        for r, row in enumerate(rows, start=1):
            cells = []
            for c, value in enumerate(row, start=1):
                ref = "%s%d" % (col_letter(c), r)
                if value is None:
                    continue
                if isinstance(value, str):
                    if inline:
                        cells.append('<c r="%s" t="inlineStr"><is><t xml:space="preserve">%s</t></is></c>' % (ref, escape(value)))
                    else:
                        if value not in index:
                            index[value] = len(shared)
                            shared.append(value)
                        cells.append('<c r="%s" t="s"><v>%d</v></c>' % (ref, index[value]))
                else:
                    cells.append('<c r="%s"><v>%s</v></c>' % (ref, repr(value)))
            xml_rows.append('<row r="%d">%s</row>' % (r, "".join(cells)))
        parts["xl/worksheets/sheet%d.xml" % n] = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>%s</sheetData></worksheet>'
            % "".join(xml_rows))
    sheet_list = "".join('<sheet name="%s" sheetId="%d" r:id="rId%d"/>' % (escape(name, {'"': "&quot;"}), n, n)
                         for n, name in enumerate(sheets, start=1))
    parts["xl/workbook.xml"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>%s</sheets></workbook>' % sheet_list)
    parts["xl/_rels/workbook.xml.rels"] = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">%s</Relationships>'
        % "".join('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
                  'Target="worksheets/sheet%d.xml"/>' % (n, n) for n in range(1, len(sheets) + 1)))
    if shared:
        parts["xl/sharedStrings.xml"] = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">%s</sst>'
            % "".join('<si><t xml:space="preserve">%s</t></si>' % escape(s) for s in shared))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in sorted(parts):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            zf.writestr(info, parts[name].encode("utf-8"))
    return buf.getvalue()


# ---- test helpers ---------------------------------------------------------
import copy  # noqa: E402
from typing import Callable, Tuple  # noqa: E402

from c30_release_check.cli import main  # noqa: E402


def sheets() -> Dict[str, List[List[Cell]]]:
    """A fresh, editable copy of the release fixture."""
    return copy.deepcopy(release_sheets())


def setc(sh: Dict[str, List[List[Cell]]], name: str, row: int, col: int, value: Cell) -> Dict[str, List[List[Cell]]]:
    """Set the 1-based cell (row, col) of sheet `name`, padding the row with None."""
    r = sh[name][row - 1]
    while len(r) < col:
        r.append(None)
    r[col - 1] = value
    return sh


def sset(rows: List[List[Cell]], row: int, col: int, value: Cell) -> Dict[str, List[List[Cell]]]:
    """Set a 1-based cell of a series row list and wrap it as the series workbook."""
    rows[row - 1][col - 1] = value
    return {"Private SA": rows}


def patch(member: str, fn: Callable[[bytes], Optional[bytes]], stored: bool = False) -> bytes:
    """Rebuild the fixture zip with fn applied to one member (None drops it)."""
    src = zipfile.ZipFile(io.BytesIO(build_xlsx(sheets())))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED if stored else zipfile.ZIP_DEFLATED) as zf:
        for name in src.namelist():
            data: Optional[bytes] = src.read(name)
            if name == member:
                data = fn(data)
            if data is not None:
                zf.writestr(zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0)), data)
    return buf.getvalue()


def run(argv: List[str], release: Optional[Dict[str, List[List[Cell]]]] = None, raw: Optional[bytes] = None,
        inline: bool = False, text: Union[None, str, bytes] = None,
        series: Union[None, bytes, Dict[str, List[List[Cell]]]] = None) -> Tuple[int, str, str]:
    """Run the command line on in-memory files; returns (exit code, stdout, stderr)."""
    files: Dict[str, bytes] = {}
    files["release.xlsx"] = raw if raw is not None else build_xlsx(release if release is not None else sheets(), inline=inline)
    if text is not None:
        files["release.txt"] = text if isinstance(text, bytes) else text.encode("utf-8")
    if series is not None:
        files["series.xlsx"] = series if isinstance(series, bytes) else build_xlsx(series)

    def reader(path: str) -> bytes:
        if path not in files:
            raise FileNotFoundError(2, "No such file", path)
        return files[path]

    out, err = io.StringIO(), io.StringIO()
    code = main(argv, out, err, reader)
    return code, out.getvalue(), err.getvalue()
