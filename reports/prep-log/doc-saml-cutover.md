# doc-saml-cutover — подготовка перевода

## Сверка чисел

| Число | Контекст и локатор в оригинале | Как перенесено в перевод |
|---|---|---|
| September 1, 2026 | строка 3, дата сверки | «1 сентября 2026 года» (строка 3) |
| two non-privileged pilot accounts | строка 17, «Test with two non-privileged pilot accounts» | «с двумя непривилегированными пилотными учётными записями» (строка 17) |
| one registered emergency administrator | строка 19, «Keep one registered emergency administrator» | «одного зарегистрированного аварийного администратора» (строка 19) |
| 120 | строка 27, «differ by at most 120 seconds» — допуск расхождения часов | «не более чем на 120 секунд» (строка 27) |
| one word | строка 9, «differ by only one word» — про названия workspace | «отличаются на одно слово» (строка 9) |

Все числа файла перенесены. Число дней окна приёмки сертификатов в источнике намеренно отсутствует («deliberately does not supply a number») — в переводе это сохранено, число не подставлено.

## Отрицания и условия

1. «SAML is available on Enterprise workspaces only» → «SAML доступен только на workspace уровня Enterprise».
2. «An ACS URL from another workspace is invalid, even if…» → «ACS URL другого workspace недействителен, даже если…» — условие с «даже если» сохранено.
3. «Do not reconstruct these values from an old email» → «Не восстанавливайте эти значения из старого письма».
4. «Upload the pending certificate before revoking the old certificate» → «Загрузите ожидающий сертификат до отзыва старого сертификата» — порядок действий сохранен точно.
5. «If a privileged account is locked out, route the case to the support lead immediately» → «Если привилегированная учётная запись заблокирована, немедленно передайте обращение руководителю поддержки».
6. «not an invitation to ignore a persistent difference» → «не приглашение игнорировать устойчивое расхождение».

## Неоднозначности и решения

- «cutover call» → «звонок о переключении» (в заголовке — «Перед звонком о переключении SAML»).
- «email claim» → «email claim (утверждение об адресе электронной почты)» — термин SAML оставлен с пояснением при первом упоминании.
- «acceptance window» → «окно приёмки» (период одновременного приёма старого и ожидающего сертификатов).
- «operating parameters register» → «реестр операционных параметров» — отсылка к отдельному источнику параметров входа; связь сохранена.
- «recovery arrangement» → «резервное соглашение».

## Замечания по извлечению

Нет: 16 элементов соответствуют структуре исходного md (заголовок + 3 раздела H2), потерь текста не замечено.
