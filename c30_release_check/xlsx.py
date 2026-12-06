import io
import re
import zipfile
import xml.etree.ElementTree as ET
import xml.parsers.expat as expat
from .model import quote

_DECOMPRESS_ERRORS = ()
try:
    import zlib
    _DECOMPRESS_ERRORS += (zlib.error,)
except ImportError:
    pass
try:
    import lzma
    _DECOMPRESS_ERRORS += (lzma.LZMAError,)
except ImportError:
    pass

LIMIT = 64 * 1024 * 1024
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
RID = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'


class InputError(Exception):
    pass


class _DtdError(Exception):
    pass


def _parse_xml(raw, name):
    parser = expat.ParserCreate(namespace_separator=' ')

    def forbid(*_args):
        raise _DtdError()

    parser.StartDoctypeDeclHandler = forbid
    parser.EntityDeclHandler = forbid
    parser.UnparsedEntityDeclHandler = forbid
    parser.NotationDeclHandler = forbid
    try:
        parser.Parse(raw, True)
    except _DtdError:
        raise InputError('workbook part has a DTD: ' + name)
    except expat.ExpatError:
        raise InputError('workbook part is not valid XML: ' + name)
    try:
        return ET.fromstring(raw)
    except ET.ParseError:
        raise InputError('workbook part is not valid XML: ' + name)


def read_file(path):
    with open(path, 'rb') as f:
        data = f.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise InputError('file is larger than 64 MiB')
    return data


def read_xlsx(data):
    try:
        if not zipfile.is_zipfile(io.BytesIO(data)):
            raise InputError('not an .xlsx file (not a zip archive)')
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            def part(name):
                try:
                    info = archive.getinfo(name)
                except KeyError:
                    raise InputError('missing workbook part ' + name)
                if info.file_size > LIMIT:
                    raise InputError('workbook part too large: ' + name)
                with archive.open(info) as f:
                    raw = f.read(LIMIT + 1)
                if len(raw) > LIMIT:
                    raise InputError('workbook part too large: ' + name)
                return _parse_xml(raw, name)

            workbook = part('xl/workbook.xml')
            rels = part('xl/_rels/workbook.xml.rels')
            relationships = {r.get('Id'): r.get('Target') for r in rels}
            strings = []
            if 'xl/sharedStrings.xml' in archive.namelist():
                strings = [string_text(si) for si in part('xl/sharedStrings.xml').findall(NS + 'si')]
            sheets = workbook.find(NS + 'sheets')
            if sheets is None:
                raise InputError('workbook lists no sheets')
            result = {}
            for sheet in sheets.findall(NS + 'sheet'):
                name = sheet.get('name', '')
                target = relationships.get(sheet.get(RID))
                if not target:
                    raise InputError('sheet has no part: ' + quote(name))
                target = target.lstrip('/')
                if not target.startswith('xl/'):
                    target = 'xl/' + target
                root = part(target)
                cells = {}
                for cell in root.iter(NS + 'c'):
                    ref = cell.get('r', '')
                    if not re.fullmatch(r'[A-Z]{1,3}[1-9][0-9]{0,6}', ref):
                        raise InputError('cell without a valid reference in ' + target)
                    letters = re.match(r'[A-Z]+', ref).group()
                    col = 0
                    for ch in letters:
                        col = col * 26 + ord(ch) - 64
                    row = int(ref[len(letters):])
                    typ = cell.get('t')
                    v = cell.find(NS + 'v')
                    value = v.text if v is not None and v.text is not None else ''
                    if typ == 's':
                        if not re.fullmatch(r'[0-9]{1,9}', value) or int(value) >= len(strings):
                            raise InputError('bad shared string index in ' + target)
                        value = strings[int(value)]
                    elif typ == 'inlineStr':
                        value = string_text(cell)
                    if value:
                        cells[(row, col)] = value
                result[name] = cells
            return result
    except (zipfile.BadZipFile, EOFError, OSError, NotImplementedError, RuntimeError) + _DECOMPRESS_ERRORS as exc:
        raise InputError('damaged .xlsx file: ' + type(exc).__name__)


def string_text(element):
    text = ''.join(t.text or '' for t in element.iter(NS + 't'))
    return re.sub(r'_x([0-9a-fA-F]{4})_', lambda m: chr(int(m.group(1), 16)), text)
