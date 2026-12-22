"""Извлечение текста оригиналов documents/ с локаторами (для сверки перевода с оригиналом).

Форматы локаторов совпадают с маркерами происхождения в corpus/:
  md/txt — строка N / строки N–M;  csv — строка N;
  pdf — стр. N[, абзац M];  docx — абзац N / таблица T, строка R;
  xlsx — лист «Имя», строка N.
"""
import csv
import io
import re
from pathlib import Path

from .config import ROOT

DOCUMENTS = ROOT / 'documents'


def extract_md_txt(path):
    text = path.read_text(encoding='utf-8-sig').replace('\r\n', '\n').replace('\r', '\n')
    lines = text.split('\n')
    elements, i, n = [], 0, len(lines)
    while i < n:
        if not lines[i].strip():
            i += 1
            continue
        if lines[i].startswith('#'):
            elements.append({'locator': f'строка {i + 1}', 'text': lines[i].rstrip()})
            i += 1
            continue
        start = i
        buf = []
        while i < n and lines[i].strip() and not lines[i].startswith('#'):
            buf.append(lines[i])
            i += 1
        block = '\n'.join(buf).rstrip()
        locator = f'строки {start + 1}–{i}' if i > start + 1 else f'строка {start + 1}'
        elements.append({'locator': locator, 'text': block})
    return elements, []


def extract_csv(path):
    raw = path.read_text(encoding='utf-8-sig')
    first = raw.splitlines()[0] if raw.splitlines() else ''
    delimiter = ';' if first.count(';') >= first.count(',') else ','
    rows = list(csv.reader(io.StringIO(raw), delimiter=delimiter))
    elements, header = [], None
    for idx, row in enumerate(rows, start=1):
        cells = [c.strip() for c in row]
        if not any(cells):
            continue
        if header is None:
            header = cells
            continue
        pairs = [f'{h}: {v}' for h, v in zip(header, cells) if h and v]
        extra = [v for v, h in zip(cells, header) if v and not h]
        text = ' | '.join(pairs + extra)
        if text:
            elements.append({'locator': f'строка {idx}', 'text': text})
    return elements, []


def extract_pdf(path):
    from pypdf import PdfReader
    reader = PdfReader(str(path))
    elements, notes = [], []
    for pno, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or '').replace('\r\n', '\n')
        paras = [p.strip() for p in re.split(r'\n\s*\n', text) if p.strip()]
        if not paras:
            notes.append(f'стр. {pno}: текст не извлечён')
            continue
        if len(paras) == 1:
            elements.append({'locator': f'стр. {pno}', 'text': paras[0]})
        else:
            for pidx, para in enumerate(paras, start=1):
                elements.append({'locator': f'стр. {pno}, абзац {pidx}', 'text': para})
    return elements, notes


def extract_docx(path):
    import docx as docxlib
    document = docxlib.Document(str(path))
    elements, notes = [], []
    pidx = 0
    for para in document.paragraphs:
        if para.text.strip():
            pidx += 1
            elements.append({'locator': f'абзац {pidx}', 'text': para.text.strip()})
    for tno, table in enumerate(document.tables, start=1):
        rows = [[cell.text.strip() for cell in row.cells] for row in table.rows]
        if not rows:
            continue
        notes.append(f'таблица {tno}: {len(rows) - 1} строк данных')
        header = rows[0]
        for ridx, row in enumerate(rows[1:], start=1):
            pairs = [f'{h}: {v}' for h, v in zip(header, row) if v]
            if pairs:
                elements.append({'locator': f'таблица {tno}, строка {ridx}', 'text': ' | '.join(pairs)})
    return elements, notes


def extract_xlsx(path):
    import openpyxl
    values_wb = openpyxl.load_workbook(str(path), data_only=True)
    formulas_wb = openpyxl.load_workbook(str(path), data_only=False)
    elements, notes = [], []
    for ws in values_wb.worksheets:
        fws = formulas_wb[ws.title]
        grid = [(rownum, row) for rownum, row in enumerate(ws.iter_rows(values_only=True), start=1)
                if any(c is not None and str(c).strip() for c in row)]
        if not grid:
            continue
        header = None
        for rownum, row in grid:
            cells = []
            for col, value in enumerate(row, start=1):
                if value is None:
                    fcell = fws.cell(row=rownum, column=col).value
                    if isinstance(fcell, str) and fcell.startswith('='):
                        cells.append(f'{fcell} (формула)')
                        notes.append(f'лист «{ws.title}», строка {rownum}: формула без кеша значения')
                    else:
                        cells.append('')
                else:
                    cells.append(str(value).strip())
            filled = [c for c in cells if c]
            if header is None and len(filled) >= 2:
                header = cells
                continue
            if header is None or len(filled) == 1:
                elements.append({'locator': f'лист «{ws.title}», строка {rownum}',
                                 'text': filled[0] if filled else ''})
                continue
            pairs, extra = [], []
            for h, v in zip(header, cells):
                if v and h:
                    pairs.append(f'{h}: {v}')
                elif v:
                    extra.append(v)
            text = ' | '.join(pairs + extra)
            if text:
                elements.append({'locator': f'лист «{ws.title}», строка {rownum}', 'text': text})
    return elements, notes


EXTRACTORS = {
    'md': extract_md_txt, 'txt': extract_md_txt, 'csv': extract_csv,
    'pdf': extract_pdf, 'docx': extract_docx, 'xlsx': extract_xlsx,
}


def extract_file(source_path, locator=None):
    """Извлекает оригинал; при заданном локаторе оставляет элементы, чей локатор содержит его."""
    path = (ROOT / source_path).resolve()
    if not path.is_relative_to(DOCUMENTS.resolve()):
        raise ValueError('extract works only with files inside documents/')
    if not path.is_file():
        raise ValueError('file not found: ' + source_path)
    ext = path.suffix.lstrip('.').lower()
    extractor = EXTRACTORS.get(ext)
    if extractor is None:
        raise ValueError('unsupported format: ' + ext)
    elements, notes = extractor(path)
    if locator:
        elements = [e for e in elements if locator in e['locator']]
    return {'path': path.relative_to(ROOT).as_posix(), 'format': ext,
            'locator_filter': locator, 'element_count': len(elements),
            'notes': notes, 'elements': elements}
