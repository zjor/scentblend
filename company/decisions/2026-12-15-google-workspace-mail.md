# Корпоративная почта в Google Workspace

- **Статус:** accepted (2026-12-21)
- **Дата:** 2026-12-15
- **Кто утвердил:** Анна (цены согласованы)
- **YouTrack:** [TM-31](https://scentblend.youtrack.cloud/issue/TM-31), spike [TM-32](https://scentblend.youtrack.cloud/issue/TM-32), миграция [TM-33](https://scentblend.youtrack.cloud/issue/TM-33)

## Контекст

Почта работает на Active24, домены `scent-blend.com` и `scentblend.cz` ([systems/mail/README.md](../../systems/mail/README.md)). Команда хочет работать в Gmail и сохранить адреса в бизнес-домене. Старую почту нужно сохранить.

Пользователи: anna, darya, arina, sergey. Общие ящики: `cooperation@scent-blend.com`, `production@scent-blend.com`, `cooperation@scentblend.cz`.

### Текущие расходы на Active24

Счета Active24 с мая 2022 по ноябрь 2026 (15 счетов, по скриншоту личного кабинета). Курс для всех лет — ЧНБ на 4.12.2026: 24,40 Kč/EUR. Включён ли НДС, не проверено.

| Год | Счетов | За год | В месяц (год / 12) |
| --- | --- | --- | --- |
| 2022 | 2 | 915,97 Kč (€37,54) | 76,33 Kč (€3,13) |
| 2023 | 2 | 1 654,07 Kč (€67,79) | 137,84 Kč (€5,65) |
| 2024 | 2 | 1 654,07 Kč (€67,79) | 137,84 Kč (€5,65) |
| 2025 | 3 | 1 870,66 Kč (€76,67) | 155,89 Kč (€6,39) |
| 2026 | 6 | 4 728,80 Kč (€193,80) | 394,07 Kč (€16,15) |
| **Итого** | 15 | **10 823,57 Kč (€443,59)** | **193,28 Kč (€7,92)** в среднем за 56 месяцев |

Рост в 2026 году: дополнительное хранилище (счёт от 26.07.2026, 2 599,08 Kč) и новые домены `scent-blend.com`, `scentblend-factory.com`, `scentblend.eu`.

Счета включают домены и хостинг `scentblend_1`, а не только почту. Домены остаются у Active24 и после переезда. Хостинг остаётся, если на нём работает сайт. Убирается только почта и, возможно, дополнительное хранилище.

## Варианты

### Тариф

Цены Google в EUR за пользователя в месяц, без НДС 21%. Цену в CZK проверяем в spike TM-32.

| Тариф | Годовой контракт | Помесячно (flexible) | Что входит |
| --- | --- | --- | --- |
| Business Starter | €6.80 | €8.10 | 30 GB на пользователя |
| Business Standard | €13.60 | €16.20 | 2 TB, запись встреч |

Второй домен `scentblend.cz` добавляется бесплатно.

### Общие ящики

1. **Google Group (Collaborative Inbox).** Бесплатно. Нет своего ящика с IMAP, в группу нельзя перенести старую почту. MCP-серверы `mail-cooperation` и `mail-production` работают через IMAP и с группой работать не будут.
2. **Отдельный платный пользователь.** Полноценный ящик, доступ людям через delegation в Gmail. IMAP и перенос почты работают. +1 лицензия на ящик.

### Перенос почты

Google Data Migration Service (new) переносит почту с IMAP-сервера. Ограничения:

- миграцию запускает super admin;
- нужен CSV: IMAP-адрес, пароль, адрес в Workspace;
- письма больше 25 MB пропускаются (обходной путь — в разделе «Последствия»);
- общие (shared) IMAP-папки не переносятся;
- после переключения MX запускаем delta migration.

Не проверено: пускает ли Active24 подключения с IP-адресов Google. Это проверяет spike TM-32.

## Решение

Предлагается:

- тариф Business Starter;
- общие ящики `cooperation@` и `production@` — отдельные платные пользователи (вариант 2), потому что он сохраняет историю и работу агентов;
- `cooperation@scentblend.cz` — алиас к `cooperation@scent-blend.com`, старая почта переносится в этот ящик.

Итого 6 лицензий: ~€40.80 в месяц, ~€490 в год без НДС на годовом контракте. Для сравнения: Active24 в 2026 году — €16,15 в месяц (домены, хостинг и почта вместе).

Решение принимаем после spike TM-32.

Итог (2026-12-21): spike TM-32 прошёл, миграция TM-33 сделана. Служба миграции Google не работает с Active24 (Active24 блокирует вход с IP-адресов Google), поэтому почту перенесли через imapsync: [systems/mail/migration.md](../../systems/mail/migration.md). Ящик `anna@` не нужен. `cooperation@scentblend.cz` пока остаётся на Active24.

## Последствия

- Все работают в Gmail. Почта и Google Drive в одном аккаунте.
- MCP-серверы `mail-*` нужно переподключить, `systems/mail/README.md` — обновить.
- Active24 какое-то время работает только для чтения, потом его отключаем.
- Письма больше 25 MB служба миграции пропускает. Их переносим скриптом: оригинал и вложения — в общий диск Google Drive, в Gmail — копия без вложений со ссылкой на Drive (TM-33).

## Источники

- [Google Workspace pricing](https://workspace.google.com/intl/en_ie/pricing.html?region=IE)
- [Flexible vs annual plans](https://knowledge.workspace.google.com/admin/billing/compare-flexible-and-annual-fixed-term-payment-plans)
- [Migrate from IMAP servers](https://support.google.com/a/answer/9213021)
- [New data migration service](https://support.google.com/a/answer/9476255)
