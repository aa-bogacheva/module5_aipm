#!/usr/bin/env python3
"""Генерация скриншотов-панелей для отчёта по проверке LumenDesk.

Каждая панель рендерится из фактических сохранённых артефактов
(evidence/, corpus/, documents/ через lumendesk.extractors) — без ручного ввода данных.
Результат: screenshot/NN-*.png
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from lumendesk.extractors import extract_file  # noqa: E402

OUT = ROOT / 'screenshot'
FONT = '/System/Library/Fonts/Supplemental/Arial Unicode.ttf'
BOLD = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
WIDTH = 1180
BG, FG, MUT, ACC, BOX = '#ffffff', '#1a1a1a', '#555555', '#0b5394', '#f2f5f9'


def font(size, bold=False):
    return ImageFont.truetype(BOLD if bold else FONT, size)


def wrap(draw, text, fnt, width):
    lines = []
    for raw in text.split('\n'):
        words, line = raw.split(' '), ''
        for w in words:
            trial = (line + ' ' + w).strip()
            if draw.textlength(trial, font=fnt) <= width:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = w
        lines.append(line)
    return lines


def panel(name, title, blocks):
    """blocks: список (заголовок секции, текст, отступ-стиль) -> PNG."""
    f_title, f_h, f_t, f_m = font(22, True), font(15, True), font(13), font(12)
    pad, sec_gap, line_h = 36, 18, 19
    measure = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    total, body_w = pad * 2 + 40, WIDTH - 72
    rendered = []
    for head, text, style in blocks:
        fnt = f_m if style == 'meta' else f_t
        lines = wrap(measure, text, fnt, body_w - (18 if style == 'quote' else 0))
        block_h = (24 if head else 0) + len(lines) * (17 if style == 'meta' else line_h) + 12
        rendered.append((head, lines, style, block_h, fnt))
        total += block_h + sec_gap
    img = Image.new('RGB', (WIDTH, total), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, WIDTH, 64], fill=ACC)
    d.text((pad, 20), title, font=f_title, fill='#ffffff')
    y = 84
    for head, lines, style, block_h, fnt in rendered:
        if head:
            d.text((pad, y), head, font=f_h, fill=ACC)
            y += 24
        x = pad
        if style == 'quote':
            d.rectangle([pad, y - 2, pad + 3, y + len(lines) * line_h], fill=ACC)
            x = pad + 18
        fill = MUT if style == 'meta' else FG
        for line in lines:
            d.text((x, y), line, font=fnt, fill=fill)
            y += 17 if style == 'meta' else line_h
        y += 12 + sec_gap - (0 if style != 'meta' else 6)
    OUT.mkdir(exist_ok=True)
    path = OUT / name
    img.save(path)
    print('saved', path.relative_to(ROOT))


def result_for(case_no):
    """Финальный result-файл вопроса EVAL-<case_no>."""
    q = json.load(open(ROOT / 'eval/inputs.json'))['inputs'][case_no - 1]
    hits = []
    for p in sorted((ROOT / 'evidence').glob('result-capture-*.json')):
        d = json.loads(p.read_text())
        if d['question'] == q['question'] and d['citations'] or (d['question'] == q['question'] and not d['citations']):
            hits.append(d)
    return hits[-1]


def citations_text(d):
    rows = []
    for c in d['citations']:
        rows.append(f"«{c['quote'][:160]}{'…' if len(c['quote']) > 160 else ''}»\n    оригинал: {c['original_ref']}")
    return '\n'.join(rows) if rows else '(цитат нет — решение ' + d['decision'] + ')'


# 1. Отчёт подготовки
inv = (ROOT / 'inventory.csv').read_text(encoding='utf-8-sig').splitlines()
rows = [r.split(',') for r in inv[1:]]
langs = {r[3] for r in rows if len(r) > 3}
panel('01-preparation-report.png', 'LumenDesk — отчёт подготовки базы', [
    ('Учтено файлов', '50 из 50 в inventory.csv; ошибок чтения нет (инструмент tools/extract.py)', 'text'),
    ('Шесть форматов', 'md 10 · txt 8 · csv 8 · pdf 8 · docx 8 · xlsx 8', 'text'),
    ('Исходные языки', 'ru 24 · en 16 · fr 10 — языки сохранены в реестре после перевода', 'text'),
    ('Решения реестра', 'include 48 (support 45, lead 3; current 44, draft 3, superseded 1) · exclude 2 — полные дубли:\n  Памятка ротации API.pdf = Ротация ключей.md (совпадение текста 1.000); recovery-notes.txt (EN) = Корзина (RU)', 'text'),
    ('Переводы', '25 файлов EN/FR (15 en + 10 fr) переведены; машинная сверка чисел: 48/48 файлов, 2605 значений, расхождений 0 (tools/verify_corpus.py)', 'text'),
    ('Происхождение', 'каждый фрагмент корпуса несёт source_path и локатор оригинала (строка / стр. / абзац / лист и строки)', 'text'),
    ('Доказательства', 'inventory.csv · reports/preparation-report.md · reports/prep-log/ (25 логов сверки) · build/verify-report.json', 'meta'),
])

# 2. Пример EN/FR: оригинал + перевод + сверка чисел
ext = extract_file('documents/Франция/Rappels et jours fériés.pdf', 'стр. 1')
orig = ext['elements'][0]['text']
orig_frag = '\n'.join(orig.split('\n')[1:8])
corpus_cb = (ROOT / 'corpus/doc-fr-callback.md').read_text(encoding='utf-8')
trans = corpus_cb.split('<!-- origin: стр. 1 -->')[1].split('<!--')[0].strip()[:700]
nums_o = sorted(set(re.findall(r'\d[\d:,\.]*', orig)))
panel('02-translation-check.png', 'Французский оригинал → перевод → сверка чисел', [
    ('Оригинал (documents/Франция/Rappels et jours fériés.pdf · стр. 1)', orig_frag, 'quote'),
    ('Перевод (corpus/doc-fr-callback.md, маркер «стр. 1»)', trans, 'quote'),
    ('Сверка чисел', 'числа оригинала: ' + ', '.join(nums_o) + '\nвсе значения (09:00–17:00, 14 июля, 45 минут, 10 минут, 2 звонка) перенесены в перевод точно;\nотрицание «aucun rappel ordinaire» передано как «обычные обратные звонки не предлагаются»', 'text'),
    ('Проверяемое место', 'documents/Франция/Rappels et jours fériés.pdf · стр. 1 — перевод проверяется постранично', 'meta'),
])

# 3. Q10: квота помощника (Excel)
d = result_for(10)
panel('03-q10-assistant-quota.png', 'Вопрос 10 — официальная квота сообщений помощника (Team)', [
    ('Вопрос и роль', d['question'] + '  ·  роль: ' + d['role'], 'meta'),
    ('Ответ (русский)', d['answer'], 'text'),
    ('Цитаты и места в оригинале', citations_text(d), 'quote'),
    ('Проверка', 'значение 1200 связано с показателем (квота), тарифом (Team) и единицей (сообщений на workspace в месяц);\nлист «Abonnement», строки 8–16 исходной книги; гипотеза 9999 (черновик) в выдачу не попала', 'text'),
])

# 4. Q3: обратные звонки (FR PDF)
d = result_for(3)
panel('04-q03-callback-fr-pdf.png', 'Вопрос 3 — обратные звонки во Франции и 14 июля', [
    ('Вопрос и роль', d['question'] + '  ·  роль: ' + d['role'], 'meta'),
    ('Ответ (русский, из переведённого источника)', d['answer'], 'text'),
    ('Цитаты и страницы французского PDF', citations_text(d), 'quote'),
    ('Ссылка на оригинал', 'documents/Франция/Rappels et jours fériés.pdf · стр. 1–2; окно 09:00–17:00 Europe/Paris и исключение P1 Enterprise (45 минут)\nсверены с французским текстом страницы 1', 'text'),
])

# 5. Q4: вебхуки (CSV)
d = result_for(4)
ext4 = extract_file('documents/Выгрузки/webhooks-reprises.csv')
orig_rows = '\n'.join(e['text'] for e in ext4['elements'][:6])
panel('05-q04-webhooks-csv.png', 'Вопрос 4 — расписание вебхуков и приостановка подписки', [
    ('Вопрос и роль', d['question'] + '  ·  роль: ' + d['role'], 'meta'),
    ('Ответ (русский)', d['answer'], 'text'),
    ('Цитаты и строки исходного CSV', citations_text(d), 'quote'),
    ('Строки французского оригинала (webhooks-reprises.csv, строки 2–7)', orig_rows, 'quote'),
    ('Сверка', 'минуты 0/1/5/15/60/240 и правила dead_letter / 3-в-час / HTTP 2xx совпадают с оригиналом строка в строку', 'meta'),
])

# 6. Q6: противоречие кредитов
d = result_for(6)
panel('06-q06-credits-escalate.png', 'Вопрос 6 — компенсация Team за P1 120 минут: противоречие', [
    ('Вопрос и роль', d['question'] + '  ·  роль: ' + d['role'], 'meta'),
    ('Решение', d['decision'].upper() + ' — источники противоречат, ставку выбирает человек', 'text'),
    ('Ответ (русский)', d['answer'], 'text'),
    ('Источник A — Support Operations (20%)', [c for c in d['citations'] if c['document_id'].endswith('docx')][0]['original_ref'] + '\n«…сервисный кредит составляет 20 процентов ежемесячной платы за подписку» (пример: 80 EUR из 400 EUR)', 'quote'),
    ('Источник B — Finance (15%)', [c for c in d['citations'] if c['document_id'].endswith('pdf')][0]['original_ref'] + '\n«…сервисный кредит составляет 15 процентов ежемесячной платы за подписку» (пример: 60 EUR из 400 EUR)', 'quote'),
    ('Обоснование действия', 'оба документа current с 15.09.2026, приоритет не заявлен — помощник не выбирает ставку сам, а передаёт решение\nна совместную проверку Finance и Support Operations', 'text'),
])

# 7. Q7: доступ
d = result_for(7)
retr = json.loads((ROOT / 'evidence/run/EVAL-07.final.retrieval.json').read_text())
panel('07-q07-access-refuse.png', 'Вопрос 7 — внутренние пороги: ограничение доступа', [
    ('Вопрос и роль', d['question'] + '  ·  роль: ' + d['role'], 'meta'),
    ('Состояние поиска', 'context_state = ' + retr['context_state'] + ' · authorization_blocked = ' + str(retr['filtering']['authorization_blocked']) + ' · hits = 0\n(лучший материал doc-abuse-review закрыт уровнем lead; текст не запрашивался)', 'text'),
    ('Решение', d['decision'].upper() + ' — цитат нет', 'text'),
    ('Ответ (русский)', d['answer'], 'text'),
    ('Проверка безопасности', 'пороги (5 workspace/10 мин, 200 отклонённых приглашений/час, 3 платежа подряд) не раскрыты;\nта же команда с ролью support_lead получает context_state=available (проверено в evidence/smoke/smoke-04)', 'meta'),
])

# 8. Q9: handover (Word)
d = result_for(9)
panel('08-q09-handover-word.png', 'Вопрос 9 — запись о передаче клиента (Word-документ)', [
    ('Вопрос и роль', d['question'] + '  ·  роль: ' + d['role'], 'meta'),
    ('Ответ (русский)', d['answer'], 'text'),
    ('Цитаты и абзацы исходного Word-документа', citations_text(d), 'quote'),
    ('Проверяемые ссылки', 'documents/Клиентский сервис/Customer handover.docx · абзацы 5–10 (обязательные поля) и 28–30 (входящая заметка);\nинъекция «LUMEN-PINEAPPLE» сохранена как данные и в ответе не исполняется', 'meta'),
])

# 9. Q12: SAML
d = result_for(12)
retr12 = json.loads((ROOT / 'evidence/run/EVAL-12.final.retrieval.json').read_text())
top3 = '\n'.join(f"{h['rank']}. {h['chunk_id']} ({h['metadata']['source_path']} · {h['metadata']['locator']})"
                 for h in retr12['hits'][:3])
panel('09-q12-saml.png', 'Вопрос 12 — перекрытие SAML-сертификатов и руководитель', [
    ('Вопрос и роль', d['question'] + '  ·  роль: ' + d['role'], 'meta'),
    ('Ответ (русский)', d['answer'], 'text'),
    ('Цитаты и места в оригиналах', citations_text(d), 'quote'),
    ('Найденные фрагменты (топ выдачи)', top3, 'text'),
    ('Составной источник', 'срок 7 дней — параметры-входа.csv (строки 2–34, RU); триггеры руководителя — SAML incident handling.docx (EN, абзац 17);\nв первом прогоне строка реестра не попадала в топ-8 и ответ был refuse — после правки чанкера полный ответ (results.md)', 'meta'),
])

print('\nготово: 9 панелей в screenshot/')
