import json
import sys
import unicodedata
from dataclasses import asdict
from .checks import check_table
from .layout import layout
from .text import check_text, decode
from .series import check_series
from .model import Finding, quote
from .xlsx import InputError, read_file, read_xlsx

USAGE = 'usage: c30-release-check [--text RELEASE.txt] [--series PRIVSATIME.xlsx] [--json] RELEASE.xlsx\n'


def main(argv, stdout, stderr, reader=read_file):
    if argv == ['-h'] or argv == ['--help']:
        stdout.write(USAGE)
        return 0
    path = None
    json_output = False
    def error(message):
        stderr.write(USAGE + 'c30-release-check: error: ' + message + '\n')
        return 2
    options = {'--text': None, '--series': None}
    i = 0
    while i < len(argv):
        arg = argv[i]
        i += 1
        if arg in options:
            if options[arg] is not None:
                return error(arg + ' given twice')
            if i == len(argv) or argv[i].startswith('-'):
                return error(arg + ' needs a file name')
            value = argv[i]
            i += 1
            if not value or any(c.isspace() or unicodedata.category(c) in ('Cc', 'Cf', 'Zl', 'Zp') for c in value):
                return error('file names must not be empty or contain spaces or control characters: ' + quote(value))
            options[arg] = value
            continue
        if arg == '--json':
            if json_output:
                return error('--json given twice')
            json_output = True
        elif arg.startswith('-'):
            return error('unknown option ' + quote(arg))
        elif path is not None:
            return error('only one release workbook may be given')
        elif not arg or any(c.isspace() or unicodedata.category(c) in ('Cc', 'Cf', 'Zl', 'Zp') for c in arg):
            return error('file names must not be empty or contain spaces or control characters: ' + quote(arg))
        else:
            path = arg
    if path is None:
        return error('the release workbook is required')
    try:
        sheets = read_xlsx(reader(path))
    except InputError as exc:
        stderr.write('c30-release-check: error: %s: %s\n' % (path, exc))
        return 2
    except OSError as exc:
        stderr.write('c30-release-check: error: cannot read %s\n' % quote(exc.filename or 'file'))
        return 2
    findings = []
    tables = {}
    for name in ('Table1', 'Table2', 'Table3'):
        table, problem = layout(name, sheets)
        tables[name] = table
        if problem:
            findings.append(Finding(path, name, problem[0], 'layout', 'error', problem[1]))
        elif name != 'Table3':
            findings.extend(check_table(path, name, table))
    for option in ('--text', '--series'):
        extra_path = options[option]
        if extra_path is None:
            continue
        try:
            data = reader(extra_path)
            extra = decode(data) if option == '--text' else read_xlsx(data)
        except InputError as exc:
            stderr.write('c30-release-check: error: %s: %s\n' % (extra_path, exc))
            return 2
        except OSError:
            stderr.write('c30-release-check: error: cannot read %s\n' % quote(extra_path))
            return 2
        if option == '--text':
            if any(table is None for table in tables.values()):
                findings.append(Finding(extra_path, 'text', 0, 'skipped', 'info', 'text not checked: the release has a layout error'))
            else:
                findings.extend(check_text(extra_path, extra, tables))
        else:
            findings.extend(check_series(extra_path, extra, tables['Table1']))
    severity = {'error': 0, 'warning': 1, 'info': 2}
    table_order = {'Table1': 0, 'Table2': 0, 'Table3': 0, 'text': 1, 'series': 2}
    findings.sort(key=lambda f: (table_order[f.table], f.table, f.row, severity[f.severity], f.check, f.message))
    counts = {s: sum(f.severity == s for f in findings) for s in severity}
    if json_output:
        stdout.write(json.dumps({'errors': counts['error'], 'warnings': counts['warning'], 'info': counts['info'], 'findings': [asdict(f) for f in findings]}, sort_keys=True, ensure_ascii=True) + '\n')
    else:
        for f in findings:
            stdout.write('%s %s %s %s %s: %s\n' % (f.file, f.table, f.row or '-', f.check, f.severity, f.message))
        stdout.write('c30-release-check: %d errors, %d warnings, %d info\n' % (counts['error'], counts['warning'], counts['info']))
    return 1 if counts['error'] else 0


def main_cli() -> int:
    return main(sys.argv[1:], sys.stdout, sys.stderr)
