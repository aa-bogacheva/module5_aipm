# prep-log: doc-fr-callback

## Сверка чисел

| Число | Контекст и локатор | Как перенесено |
| --- | --- | --- |
| 1 сентября 2026 | «le 1er septembre 2026», стр. 1 | «1 сентября 2026 года» |
| пн–пт 09:00–17:00 | «du lundi au vendredi de 09:00 à 17:00 Europe/Paris», стр. 1, Доступность | «с понедельника по пятницу с 09:00 до 17:00 Europe/Paris» |
| 14 июля (дата закрытия) | «Le 14 juillet, aucun rappel ordinaire n'est proposé», стр. 1, Доступность | «14 июля обычные обратные звонки не предлагаются» |
| 14 июля (право P1) | «reste éligible au rappel le 14 juillet», стр. 1, Доступность | «сохраняет право на обратный звонок 14 июля» |
| 45 минут | «au plus tard 45 minutes après confirmation du numéro», стр. 1, Доступность | «максимум через 45 минут после подтверждения номера контакта» |
| 45 минут (повтор, стр. 2) | «intervient au plus tard 45 minutes après la confirmation», стр. 2, Случай 14 июля | «максимум через 45 минут после подтверждения номера контакта» |
| 10 минут (интервал) | «espacés de 10 minutes», стр. 1, Подготовка | «с интервалом 10 минут» |
| dix минут (повтор, словами) | «espacés de dix minutes», стр. 2, Во время и после звонка | «с интервалом десять минут» (словесная форма сохранена) |
| 2 (звонка без ответа) | «Après deux appels sans réponse», стр. 1 и стр. 2 | «После двух звонков без ответа» |
| 2 (страница PDF) | locator стр. 2 | маркер «стр. 2» |

## Отрицания и условия

1. «cela ne change pas automatiquement le calendrier contractuel» (стр. 1) → «это автоматически не меняет договорный календарь» (отрицание автоматизма).
2. «sans demander de mot de passe ni de code MFA» (стр. 1) → «не запрашивайте ни пароль, ни код MFA».
3. «Le 14 juillet, aucun rappel ordinaire n'est proposé» (стр. 1) → «14 июля обычные обратные звонки не предлагаются» (полное отрицание, aucun).
4. «Ne pas étendre cette exception à une simple question de configuration ou à un autre tarif» (стр. 2) → «Не распространяйте это исключение на простой вопрос конфигурации или другой тариф».
5. «sauf accord explicite pour l'anglais» (стр. 1, Подготовка) → «кроме случая явного согласия на английский» (условие-исключение).
6. «L'heure de cette confirmation doit être conservée, car elle déclenche le délai exceptionnel» (стр. 2) → «Время этого подтверждения нужно сохранить, потому что именно оно запускает исключительный срок» (условие).
7. «Ne jamais demander de mot de passe ni de code MFA pendant l'appel» (стр. 1, Подготовка) → «Никогда не запрашивать пароль и код MFA во время звонка».
8. «une organisation belge peut aussi écrire en français» (стр. 1) → «бельгийская организация тоже может писать по-французски» (ловушка вывода страны из языка).

## Неоднозначности и решения

- «rappel» — «обратный звонок» (глоссарий); «permanences» — «дежурства».
- «éligible» — «сохраняет право» (естественнее, чем «элегибилен»).
- «national holiday» — «fête nationale» → «Национальный праздник» (14 июля).
- «Le début du délai n'est ni… ni…» — развёрнуто в два отрицания: «не время первого сообщения без номера и не время, выбранное позже агентом».
- Заголовок документа «Rappels téléphoniques en France» → «Обратные звонки во Франции»; title frontmatter (из реестра) шире — «Обратные звонки во Франции и праздничные дни».

## Замечания по извлечению

Извлечение вернуло по одному элементу на страницу; подзаголовки (Disponibilité, Préparation, Préparer un rendez-vous ordinaire; Le cas du 14 juillet, Pendant et après l'appel) восстановлены как ##. Все времена, даты и оба исключения P1 Enterprise перенесены. Маркеры — постраничные (стр. 1 / стр. 2).
