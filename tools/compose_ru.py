#!/usr/bin/env python3
"""LumenDesk: подготовка corpus/*.md для русских документов (include).

Читает inventory.csv и build/extraction/<id>.json, собирает Markdown с
frontmatter и маркерами происхождения <!-- origin: ... -->. Перевод не
выполняется: русский текст переносится дословно. Для EN/FR файлы готовятся
отдельно (перевод), сюда не входят.
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from registry_map import FILES

TITLES = {
    'doc-abuse-review': 'Разбор возможных злоупотреблений',
    'doc-api-responses': 'Ответы API и действия поддержки',
    'doc-audit': 'Проверка административных событий (аудит сентября)',
    'doc-card-export': 'Как договориться о большой выгрузке карточек',
    'doc-card-export-2025': 'Выгрузка карточек для административной проверки (2025)',
    'doc-data-requests': 'Обработка запросов о персональных данных',
    'doc-domain': 'Подтверждение корпоративного домена',
    'doc-guests': 'Когда клиенту нужен гость',
    'doc-incident-comm': 'Коммуникация при недоступности сервиса',
    'doc-key-rotation': 'Ротация сервисного ключа без потери контекста',
    'doc-limits': 'Размер одного вложения (лимиты файлов)',
    'doc-login-params': 'Параметры входа Enterprise (SAML)',
    'doc-migration': 'Перенос данных: рабочий лист приёмки',
    'doc-owner-transfer': 'Передача владения workspace',
    'doc-password-email': 'Как продолжить разговор о входе по паролю',
    'doc-priority': 'Разговор на передачи смены: почему это P1',
    'doc-quotas': 'Квоты тарифов для презентации',
    'doc-refunds': 'Согласование возвратов оплаты',
    'doc-search-notes': 'Почему знакомая карточка не находится',
    'doc-storage-check': 'Хранение: сверка сентября',
    'doc-tariffs-draft': 'Что доступно в тарифах (копия для продуктовой встречи)',
    'doc-team-flex': 'Team Flex: что вынести на квартальный обзор',
    'doc-trash': 'Корзина: разговор с клиентом и восстановление',
}


def frontmatter(row, title):
    return (
        '---\n'
        f'id: {row["id"]}\n'
        f'title: "{title}"\n'
        f'source_path: {row["path"]}\n'
        f'source_language: {row["language"]}\n'
        f'source_format: {row["format"]}\n'
        'translated: false\n'
        f'version: "{row["version"]}"\n'
        f'updated: "{row["updated"]}"\n'
        f'owner: "{row["owner"]}"\n'
        f'access: {row["access"]}\n'
        f'source_status: {row["source_status"]}\n'
        '---\n'
    )


def md_title(doc_id, elements):
    if doc_id in TITLES:
        return TITLES[doc_id]
    for e in elements:
        if e['text'].startswith('# '):
            return e['text'][2:].strip()
    return doc_id


def compose_textual(elements, fmt=None):
    """md/txt/pdf/docx: элементы переносятся дословно с маркерами происхождения.

    Для PDF одинокие строки из 1–3 цифр — это номера страниц (служебная разметка
    издателя), не деловой текст: в корпус они не переносятся.
    """
    parts = []
    for e in elements:
        text = e['text']
        if fmt == 'pdf':
            text = re.sub(r'(?m)^\s*\d{1,3}\s*$', ' ', text).strip()
            if not text:
                continue
        parts.append(f"<!-- origin: {e['locator']} -->\n{text}\n")
    return '\n'.join(parts)


def compose_table(elements, display_name, kind):
    """csv/xlsx: строки-элементы превращаются в секцию-таблицу со сгруппированными маркерами."""
    parts = []
    # xlsx: однострочные элементы (титулы листов) — вводный текст; csv: их не бывает
    titles = [e for e in elements if ' | ' not in e['text']]
    data = [e for e in elements if ' | ' in e['text']]

    def flush(rows_of_sheet):
        if not rows_of_sheet:
            return []
        text_bits = []
        groups = []
        for e in rows_of_sheet:
            m = re.search(r'строка (\d+)', e['locator'])
            num = int(m.group(1)) if m else None
            sheet_name = re.search(r'лист «([^»]+)»', e['locator'])
            sheet_name = sheet_name.group(1) if sheet_name else None
            if groups and num is not None and groups[-1]['sheet'] == sheet_name and num <= groups[-1]['end'] + 2:
                groups[-1]['end'] = num
                groups[-1]['items'].append(e)
            else:
                groups.append({'sheet': sheet_name, 'start': num, 'end': num, 'items': [e]})
        for g in groups:
            if kind == 'xlsx':
                base = f"лист «{g['sheet']}», " if g['sheet'] else ''
            else:
                base = ''
            if g['start'] is not None and g['end'] != g['start']:
                marker = f"{base}строки {g['start']}–{g['end']}"
            elif g['start'] is not None:
                marker = f"{base}строка {g['start']}"
            else:
                marker = g['items'][0]['locator']
            text_bits.append(f'<!-- origin: {marker} -->\n' + '\n'.join(f"- {e['text']}" for e in g['items']) + '\n')
        return text_bits

    for t in titles:
        parts.append(f"<!-- origin: {t['locator']} -->\n{t['text']}\n")

    if data:
        parts.append(f'## Таблица: {display_name}\n')
        parts.extend(flush(data))
    return '\n'.join(parts)


def main():
    (ROOT / 'corpus').mkdir(exist_ok=True)
    with open(ROOT / 'inventory.csv', encoding='utf-8-sig', newline='') as f:
        rows = {r['id']: r for r in csv.DictReader(f)}
    log = []
    for doc_id, row in rows.items():
        if row['status'] != 'include' or row['language'] != 'ru':
            continue
        data = json.loads((ROOT / 'build/extraction' / f'{doc_id}.json').read_text())
        elements = data['elements']
        title = md_title(doc_id, elements)
        if row['format'] in ('csv', 'xlsx'):
            stem = FILES[doc_id].rsplit('/', 1)[-1].rsplit('.', 1)[0]
            body = compose_table(elements, stem, row['format'])
        else:
            body = compose_textual(elements, row['format'])
        content = frontmatter(row, title) + '\n' + body
        out = ROOT / 'corpus' / f'{doc_id}.md'
        out.write_text(content, encoding='utf-8', newline='\n')
        log.append({'id': doc_id, 'elements': len(elements), 'chars': len(body), 'path': f'corpus/{doc_id}.md'})
        print(f"{doc_id:26s} {len(elements):3d} эл. -> corpus/{doc_id}.md")
    (ROOT / 'build/compose-log.json').write_text(
        json.dumps({'generated': len(log), 'files': log}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'\nитого: {len(log)} русских файлов подготовлено')


if __name__ == '__main__':
    main()
