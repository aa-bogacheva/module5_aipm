# Prep-log: doc-marketplace-caps

Источник: build/extraction/doc-marketplace-caps.json (42 элемента) → corpus/doc-marketplace-caps.md (39 буллетов: 9 возможностей, 30 проверок вендоров; 3 абзаца заголовков/примечаний).

## Сверка чисел

| Число | Контекст (локатор) | Как перенесено |
| --- | --- | --- |
| 15 | очистка исходящей очереди при выводе из эксплуатации, минут (Capabilities, стр. 16; Vendor checks, стр. 26–30) | «до 15 минут» ×6 |

Автосверка: 6 числовых токенов в источнике, 6 в корпусе, потерь нет. Имена Slack, Microsoft Teams, GitHub, Google Drive, Jira Cloud, OAuth оставлены без перевода.

## Отрицания и условия

- «Customer-hosted middleware remains the customer responsibility» → «Промежуточное ПО, размещённое у клиента, остаётся ответственностью клиента» (Capabilities, стр. 3).
- «A link never grants access to a private resource» → «Ссылка никогда не даёт доступа к закрытому ресурсу» (Capabilities, стр. 3); в правилах: «A link never grants access» → «ссылка никогда не даёт доступа» (стр. 14), в проверках: «No access granted by the posted link» → «опубликованная ссылка не даёт доступа».
- «No bidirectional field sync» → «двусторонней синхронизации полей нет» (Capabilities, стр. 12).
- «LumenDesk does not copy Drive permissions» → «LumenDesk не копирует права доступа Drive» (Capabilities, стр. 11).
- «New write scopes require fresh consent» → «новые scopes на запись требуют нового согласия» (Capabilities, стр. 15).

## Неоднозначности и решения

- «Availability: supported/rule/order» — значения колонки переведены «поддерживается / правило / порядок» (последнее — про порядок действий при выводе из эксплуатации).
- «Disable then revoke» → «сначала отключить, затем отозвать»; «drain outbound queue for up to 15 minutes» → «очистить исходящую очередь до 15 минут» (смысл: выждать очистку очереди до 15 минут).
- «Open with the recipient's own permissions» → «открывать с собственными правами получателя».

## Замечания по извлечению

Нет: 42/42 элемента использованы, notes пуст. Повторяющаяся структура 5 коннекторов × 6 проверок сохранена полностью.
