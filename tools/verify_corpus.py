#!/usr/bin/env python3
"""LumenDesk: проверка подготовленного корпуса.

Для каждого include-документа из inventory.csv сверяет corpus/<id>.md:
  1) структура frontmatter (все поля, значения ключей реестра);
  2) наличие маркеров происхождения перед секциями; для PDF — номер страницы в маркере;
  3) числа: мультимножество числовых токенов оригинала и корпуса совпадают
     (frontmatter и маркеры origin из сравнения исключены).
Итог: build/verify-report.json и краткая сводка в stdout.
"""
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NUM = re.compile(r'\d+(?:[.,]\d+)?')


def corpus_text_without_markups(md_path):
    text = md_path.read_text(encoding='utf-8-sig')
    text = re.sub(r'^---\n.*?\n---\n', '', text, count=1, flags=re.S)
    text = re.sub(r'<!--\s*origin:[^>]*-->', ' ', text)
    return text


def check(doc_id, row, extraction):
    problems, warnings = [], []
    corpus_path = ROOT / 'corpus' / f'{doc_id}.md'
    if not corpus_path.is_file():
        return {'id': doc_id, 'ok': False, 'problems': ['corpus file missing'], 'warnings': []}
    raw = corpus_path.read_text(encoding='utf-8-sig')
    fm = re.match(r'^---\n(.*?)\n---\n', raw, flags=re.S)
    if not fm:
        problems.append('frontmatter missing')
        meta = {}
    else:
        meta = dict(re.findall(r'^(\w+):\s*(.+)$', fm.group(1), flags=re.M))
    required = {'id', 'title', 'source_path', 'source_language', 'source_format',
                'translated', 'version', 'updated', 'owner', 'access', 'source_status'}
    missing = required - set(meta)
    if missing:
        problems.append('frontmatter missing fields: ' + ', '.join(sorted(missing)))
    if meta.get('id') != doc_id:
        problems.append(f"frontmatter id={meta.get('id')!r} != {doc_id}")
    for key in ('access', 'source_status'):
        if meta.get(key) and row[key] and meta[key].strip() != row[key]:
            problems.append(f"frontmatter {key}={meta[key]!r} != inventory {row[key]!r}")
    if row['language'] in ('en', 'fr') and meta.get('translated') != 'true':
        problems.append('translated must be true for en/fr')
    if row['language'] == 'ru' and meta.get('translated') not in ('true', 'false'):
        problems.append('translated must be boolean')

    body = re.sub(r'^---\n.*?\n---\n', '', raw, count=1, flags=re.S)
    markers = re.findall(r'<!--\s*origin:\s*([^>]*)-->', raw)
    if not markers:
        problems.append('no origin markers')
    if row['format'] == 'pdf':
        no_page = [m for m in markers if 'стр.' not in m]
        if no_page:
            problems.append(f'pdf markers without page: {no_page[:3]}')

    src = '\n'.join(e['text'] for e in extraction['elements'])
    if row['format'] == 'pdf':
        # одинокие 1–3-значные строки в извлечении PDF — номера страниц (служебная разметка),
        # а не деловой текст; перевод их не содержит по правилам
        src = re.sub(r'(?m)^\s*\d{1,3}\s*$', ' ', src)
    src_nums = Counter(NUM.findall(src))
    body_clean = re.sub(r'<!--\s*origin:[^>]*-->', ' ', body)
    # заголовок секции таблицы берётся из имени файла, а не из текста источника
    body_clean = re.sub(r'(?m)^## Таблица:.*$', ' ', body_clean)
    corp_nums = Counter(NUM.findall(body_clean))
    if src_nums != corp_nums:
        only_src = sorted((src_nums - corp_nums).elements())
        only_corp = sorted((corp_nums - src_nums).elements())
        problems.append(f'numbers differ: only in source {only_src[:15]} / only in corpus {only_corp[:15]}')

    return {'id': doc_id, 'ok': not problems, 'problems': problems,
            'warnings': warnings, 'markers': len(markers),
            'elements': extraction['element_count'], 'source_chars': len(src)}


def main():
    with open(ROOT / 'inventory.csv', encoding='utf-8-sig', newline='') as f:
        rows = [r for r in csv.DictReader(f) if r['status'] == 'include']
    results, failures = [], 0
    for row in rows:
        doc_id = row['id']
        try:
            extraction = json.loads((ROOT / 'build/extraction' / f'{doc_id}.json').read_text())
        except FileNotFoundError:
            results.append({'id': doc_id, 'ok': False, 'problems': ['extraction missing'], 'warnings': []})
            failures += 1
            continue
        result = check(doc_id, row, extraction)
        results.append(result)
        status = 'OK  ' if result['ok'] else 'FAIL'
        if not result['ok']:
            failures += 1
        print(f"{status} {doc_id:26s} маркеров {result.get('markers', 0):3d}  эл. {result.get('elements', 0):3d}")
        for p in result['problems']:
            print(f"       ! {p}")
    report = {'checked': len(results), 'failures': failures, 'files': results}
    (ROOT / 'build/verify-report.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'\nитого: {len(results)} файлов, ошибок {failures}')


if __name__ == '__main__':
    main()
