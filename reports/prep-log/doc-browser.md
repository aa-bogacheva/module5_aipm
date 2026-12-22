# doc-browser — подготовка перевода

## Сверка чисел

| Число | Контекст и локатор в оригинале | Как перенесено в перевод |
|---|---|---|
| September 1, 2026 | строка 3, дата обсуждения с поддержкой | «1 сентября 2026 года» (строка 3) |
| two (stable Chrome releases) | строка 7, «The latest two stable Chrome releases» | «два последних стабильных релиза Chrome» (строка 7) |
| two (stable Edge releases) | строка 7 | «два последних стабильных релиза Edge» (строка 7) |
| two (major macOS releases для Safari) | строка 11, «Safari is supported on the latest two major macOS releases» | «двух последних мажорных релизах macOS» (строка 11) |
| 443 | строка 19, «secure WebSocket connections on port 443» | «WebSocket-соединения на порту 443» (строка 19) |

Все числа файла перенесены без искажений.

## Отрицания и условия

1. «A product name by itself is not enough to establish whether the customer is using a supported release» → «Само название продукта не устанавливает, использует ли клиент поддерживаемый релиз».
2. «do not flatten them into a single rule about two versions of every browser» → «не сводите их к одному правилу "две версии любого браузера"».
3. «For a stale asset, a hard refresh is sufficient; do not erase local drafts first» → «достаточно жёсткого обновления страницы; не стирайте сначала локальные черновики».
4. «Private browsing may prevent persistent sessions when third-party storage is blocked» → «Приватный режим может мешать сохранению сессий, когда стороннее хранилище заблокировано» — условие сохранено.
5. «Do not ask the customer to dump an entire browsing session into a message» → «Не просите клиента вываливать всю сессию браузера в сообщение».
6. «unless the customer can connect those moments» → «если клиент не может связать эти моменты» — условие сохранено.

## Неоднозначности и решения

- «first-party cookies» → «cookie первого лица (first-party cookies)» — при первом упоминании с оригиналом в скобках, далее «cookie первого лица».
- «hard refresh» → «жёсткое обновление страницы».
- «stale asset» → «устаревший ресурс».
- «ESR» (Extended Support Release, Firefox) — оставлено без перевода как точное обозначение канала релизов.
- Вопросы-подзаголовки источника превращены в `##` заголовки, текст вопроса и ответа объединены в одну секцию с диапазонным маркером (например «строки 5–7»).

## Замечания по извлечению

Нет: 18 элементов полностью покрывают источник (9 пар «вопрос–ответ» + заголовок + введение), потерь не замечено. Исходный txt не имеет разметки заголовков — уровни `##` присвоены вопросам-строкам, это разметка перевода, а не изменение текста.
