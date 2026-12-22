"""Разбор подготовленного корпуса corpus/*.md: frontmatter, маркеры происхождения,
структурные фрагменты и сверка с inventory.csv."""
from dataclasses import dataclass, asdict
import csv
import io
import re
import yaml
from .config import ROOT, CORPUS, PROFILE, file_sha256, sha256_bytes, write_json

INVENTORY_FIELDS = ('id', 'path', 'corpus_path', 'language', 'format', 'owner', 'version',
                    'updated', 'permission', 'sensitivity', 'status', 'access',
                    'source_status', 'duplicate_of', 'reason')
FRONTMATTER_KEYS = ('id', 'title', 'source_path', 'source_language', 'source_format',
                    'translated', 'version', 'updated', 'owner', 'access', 'source_status')
ORIGIN_MARKER = re.compile(r'^<!--\s*origin:\s*(.+?)\s*-->\s*$')
HEADING = re.compile(r'^(#{1,6})\s+(.*)$')
ACCESS_VALUES = ('support', 'lead')
STATUS_VALUES = ('current', 'superseded', 'draft')
LANGUAGES = ('ru', 'en', 'fr')


@dataclass
class Unit:
    """Отмеченный маркером блок корпуса: заголовок раздела, локатор оригинала, текст."""
    section: str
    locator: str
    text: str
    line_start: int
    line_end: int


@dataclass
class CorpusDoc:
    metadata: dict
    corpus_path: str
    units: list
    corpus_sha256: str
    original_sha256: str


@dataclass
class Chunk:
    chunk_id: str
    text: str
    embedding_text: str
    metadata: dict


def read_inventory():
    raw = (ROOT / 'inventory.csv').read_text(encoding='utf-8-sig')
    reader = csv.DictReader(io.StringIO(raw))
    if tuple(reader.fieldnames or ()) != INVENTORY_FIELDS:
        raise ValueError('inventory.csv: unexpected columns')
    rows = list(reader)
    ids = [row['id'] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError('inventory.csv: duplicate IDs')
    for row in rows:
        if any(not isinstance(row.get(key), str) or not row[key].strip() for key in INVENTORY_FIELDS
               if key not in ('duplicate_of', 'corpus_path', 'reason')):
            raise ValueError('inventory.csv: empty required field in ' + str(row.get('id')))
    return rows


def load_corpus():
    """Читает все include-файлы корпуса и сверяет их с реестром."""
    rows = read_inventory()
    docs, excluded = [], []
    for row in rows:
        if row['status'] not in ('include', 'exclude'):
            raise ValueError('inventory.csv: status must be include/exclude')
        original = ROOT / row['path']
        if not original.is_file():
            raise ValueError('original missing: ' + row['path'])
        if row['status'] == 'exclude':
            excluded.append({'id': row['id'], 'duplicate_of': row['duplicate_of'],
                             'reason': row['reason']})
            continue
        if row['permission'] != 'allowed' or row['sensitivity'] != 'synthetic':
            raise ValueError('included document must be allowed and synthetic')
        if row['access'] not in ACCESS_VALUES or row['source_status'] not in STATUS_VALUES:
            raise ValueError('inventory access/source_status invalid: ' + row['id'])
        if row['language'] not in LANGUAGES:
            raise ValueError('inventory language invalid: ' + row['id'])
        corpus_file = CORPUS / f"{row['id']}.md"
        if row['corpus_path'] != corpus_file.relative_to(ROOT).as_posix():
            raise ValueError('corpus_path mismatch: ' + row['id'])
        docs.append(parse_corpus_file(corpus_file, row))
    if not docs:
        raise ValueError('no included documents')
    bodies = [sha256_bytes(('\n'.join(u.text for u in doc.units)).encode('utf-8')) for doc in docs]
    if len(bodies) != len(set(bodies)):
        raise ValueError('duplicate included corpus body')
    return docs, excluded


def parse_corpus_file(path, row):
    text = path.read_text(encoding='utf-8-sig').replace('\r\n', '\n').replace('\r', '\n')
    lines = text.split('\n')
    if not lines or lines[0].strip() != '---':
        raise ValueError('frontmatter required: ' + row['id'])
    closing = next((i for i in range(1, len(lines)) if lines[i].strip() == '---'), None)
    if closing is None:
        raise ValueError('unclosed frontmatter: ' + row['id'])
    meta = yaml.safe_load('\n'.join(lines[1:closing]))
    if not isinstance(meta, dict) or set(meta) != set(FRONTMATTER_KEYS):
        raise ValueError('frontmatter fields mismatch: ' + row['id'])
    for key in FRONTMATTER_KEYS:
        if key == 'translated':
            if not isinstance(meta[key], bool):
                raise ValueError('translated must be boolean: ' + row['id'])
            continue
        if not isinstance(meta[key], str) or not meta[key].strip():
            raise ValueError('frontmatter ' + key + ' missing: ' + row['id'])
    if meta['id'] != row['id'] or meta['source_path'] != row['path']:
        raise ValueError('frontmatter/inventory id or source_path mismatch: ' + row['id'])
    for key in ('access', 'source_status', 'owner', 'updated', 'version', 'language'):
        if key == 'language':
            if meta['source_language'] != row['language']:
                raise ValueError('frontmatter/inventory language mismatch: ' + row['id'])
            continue
        if meta[key] != row[key]:
            raise ValueError('frontmatter/inventory ' + key + ' mismatch: ' + row['id'])
    if meta['access'] not in ACCESS_VALUES or meta['source_status'] not in STATUS_VALUES:
        raise ValueError('frontmatter access/source_status invalid: ' + row['id'])
    if meta['source_language'] not in LANGUAGES:
        raise ValueError('frontmatter language invalid: ' + row['id'])
    if meta['source_language'] in ('en', 'fr') and not meta['translated']:
        raise ValueError('en/fr document must be translated: ' + row['id'])
    if not (ROOT / meta['source_path']).is_file():
        raise ValueError('original file missing: ' + meta['source_path'])

    units = parse_units(lines, closing + 1)
    if not units:
        raise ValueError('corpus body is empty: ' + row['id'])
    if any(not unit.locator.strip() for unit in units):
        raise ValueError('unit without origin marker: ' + row['id'])
    return CorpusDoc(meta, path.relative_to(ROOT).as_posix(), units,
                     file_sha256(path), file_sha256(ROOT / meta['source_path']))


def parse_units(lines, body_start):
    """Блоки корпуса: блок текста берёт ближайший предшествующий маркер origin.

    Новый маркер замещает предыдущий: маркер перед заголовком относится к заголовку
    и следующему за ним тексту. Абзацы без собственного маркера наследуют последний
    увиденный (переводчики отмечают секции, а не отдельные абзацы). Блок до первого
    маркера — ошибка.
    """
    units, section, locator = [], 'Введение', ''
    i, n = body_start, len(lines)
    while i < n:
        stripped = lines[i].strip()
        if not stripped:
            i += 1
            continue
        marker = ORIGIN_MARKER.match(stripped)
        if marker:
            locator = marker.group(1)
            i += 1
            continue
        heading = HEADING.match(stripped)
        if heading:
            section = heading.group(2).strip()
            i += 1
            continue
        start = i
        buf = []
        while (i < n and lines[i].strip()
               and not ORIGIN_MARKER.match(lines[i].strip())
               and not HEADING.match(lines[i].strip())):
            buf.append(lines[i])
            i += 1
        block = '\n'.join(buf).rstrip()
        if block:
            if not locator:
                raise ValueError('block before any origin marker: ' + block[:60])
            units.append(Unit(section, locator, block, start + 1, i))
    return units


def token_count(tokenizer, title, text):
    return len(tokenizer('passage: ' + title + '\n' + text, add_special_tokens=True,
                         truncation=False)['input_ids'])


def split_unit(tokenizer, title, source):
    """Делит длинный блок на части <= chunk_limit, сохраняя текст без потерь."""
    remaining = source
    while remaining:
        if token_count(tokenizer, title, remaining) <= PROFILE['chunk_limit']:
            yield remaining
            break
        boundaries = [match.end() for match in re.finditer(r'\S+\s*', remaining)]
        lo, hi, best = 0, len(boundaries) - 1, 0
        while lo <= hi:
            mid = (lo + hi) // 2
            end = boundaries[mid]
            if token_count(tokenizer, title, remaining[:end]) <= PROFILE['chunk_limit']:
                best = end
                lo = mid + 1
            else:
                hi = mid - 1
        if best == 0:
            lo, hi = 1, len(remaining)
            while lo <= hi:
                mid = (lo + hi) // 2
                if token_count(tokenizer, title, remaining[:mid]) <= PROFILE['chunk_limit']:
                    best = mid
                    lo = mid + 1
                else:
                    hi = mid - 1
        if best == 0:
            raise ValueError('title/prefix leaves no room for chunk text')
        yield remaining[:best]
        remaining = remaining[best:]


def table_rows(unit):
    """Строки табличного блока: таблицы-правила — построчно, журналы — целиком.

    Возвращает (rows, is_table). Значение остаётся связанным с показателем,
    тарифом и единицей: каждая строка-буллет становится самостоятельной единицей
    с тем же локатором. Операционные журналы — блоки, у которых большинство строк
    разделяет один и тот же признак первого столбца (например, «журнал теста») —
    остаются целыми: их построчные фрагменты не несут самостоятельного правила
    и вытесняют строки правил из выдачи.
    """
    lines = unit.text.split('\n')
    bullets = [line for line in lines if line.startswith('- ')]
    if len(lines) >= 2 and 2 <= len(bullets) <= 40 and len(bullets) >= int(len(lines) * 0.8):
        prefixes = [line.split('|')[0].strip() for line in bullets]
        uniform = max(prefixes.count(p) for p in set(prefixes)) >= int(len(prefixes) * 0.7)
        if not uniform:
            rest = [line for line in lines if not line.startswith('- ')]
            rows = [Unit(unit.section, unit.locator, line, unit.line_start, unit.line_end)
                    for line in bullets]
            if rest:
                rows.insert(0, Unit(unit.section, unit.locator, '\n'.join(rest),
                                    unit.line_start, unit.line_end))
            return rows, True
    return [unit], False


def create_chunks(tokenizer):
    docs, excluded = load_corpus()
    raw_chunks = []

    def emit(unit, meta, doc):
        section_line = '' if unit.section == 'Введение' else '## ' + unit.section + '\n'
        full = (section_line + unit.text).strip('\n')
        parts = list(split_unit(tokenizer, meta['title'], full))
        if ''.join(parts) != full:
            raise ValueError('chunker lost source text: ' + meta['id'])
        for part in parts:
            metadata = {
                'document_id': meta['id'], 'title': meta['title'],
                'section': unit.section, 'locator': unit.locator,
                'source_path': meta['source_path'], 'corpus_path': doc.corpus_path,
                'source_language': meta['source_language'],
                'source_format': meta['source_format'], 'translated': meta['translated'],
                'version': meta['version'], 'updated': meta['updated'], 'owner': meta['owner'],
                'line_start': unit.line_start, 'line_end': unit.line_end,
                'access': meta['access'], 'source_status': meta['source_status'],
                'document_sha256': doc.corpus_sha256,
                'original_sha256': doc.original_sha256,
                'chunk_sha256': sha256_bytes(part.encode('utf-8')),
                'token_count': token_count(tokenizer, meta['title'], part),
            }
            raw_chunks.append((meta['id'], part, meta['title'] + '\n' + part, metadata))

    for doc in docs:
        meta = doc.metadata
        for base_unit in doc.units:
            rows, is_table = table_rows(base_unit)
            # Двойная гранулярность: таблица индексируется и целиком (совокупные
            # вопросы о графике/наборе строк), и построчно (вопросы о конкретном
            # значении). Одна и та же строка в двух фрагментах не считается
            # независимым подтверждением: document_id общий.
            for unit in ([base_unit] if is_table else rows):
                emit(unit, meta, doc)
            for unit in (rows if is_table else []):
                emit(unit, meta, doc)
    chunks, counter = [], {}
    for doc_id, part, embedding_text, metadata in raw_chunks:
        counter[doc_id] = counter.get(doc_id, 0) + 1
        chunks.append(Chunk(f"{doc_id}::chunk-{counter[doc_id]:02d}", part,
                            embedding_text, metadata))
    return docs, chunks, excluded


def save_chunks(tokenizer):
    docs, chunks, excluded = create_chunks(tokenizer)
    write_json(ROOT / 'evidence/chunks.json', {
        'profile': PROFILE, 'document_count': len(docs), 'chunk_count': len(chunks),
        'excluded': excluded, 'chunks': [asdict(c) for c in chunks]})
    return docs, chunks, excluded
