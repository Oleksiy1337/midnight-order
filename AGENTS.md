# Midnight Order — правила и документация

## Правила репозитория
- **Все коммиты пишутся только на русском языке.**
- **Документация (`README.md`, `docs/*.md`) ведётся на русском языке.**
- **Стартовая дата кампании:** `1 января 2027 года` (`2027.1.1.12`).
- **Каноничный курс США:** война за Ормузский пролив — основной сюжет, не альтернативная ветка.
- **Файлы локализации (`.yml`)** обязательно сохранять в кодировке **UTF-8 with BOM**.
- **Актуальная версия HOI4:** `1.20.*` (`descriptor.mod`).

## Правила оптимизации (без лагов как в MD)
- **Никаких тяжёлых `on_daily` циклов по `every_country` / `every_state`.** Глобальные тики (`doomsday_clock`, `us_influence`, `precedent_of_force`) обновлять только через `on_monthly` (максимум `on_weekly` в фазе `23:59`) или событийно.
- **Никаких `every_country` / `any_owned_state` внутри `visible` / `available` у решений и ивентов** — проверять только дешёвые флаги и прямые переменные.
- **Глобальные счётчики вместо дублирования на 200+ стран.** Всё мировое хранится в `global.*`.
- **Минимум микрогосударств и спама дивизий:** не плодить лишние мелкие теги с активным ИИ, держать в фокусе ключевых игроков.
- **Скрипты только по делу:** никакой тяжелой экономики, ВВП, долга, инфляции и микроменеджмента ракет на каждый тик — только механики, работающие на сюжет **Midnight Order**.
- **Динамические модификаторы** включать только через `has_global_flag` / `has_variable`, без постоянных пересчётов.

- **Не сравнивать проект с другими современными модами** — описывать Midnight Order самостоятельно.

## Правила проверки (не только синтаксис)
- **Контракты движка при `replace_path`:** недостаточно, чтобы папка (`common/scripted_triggers`, `common/scripted_effects`, `common/dynamic_modifiers`, `common/ideas`) была непустой — обязательно сохранять имена, которые вызывает сам движок HOI4 1.20 (например, `should_initiate_resistance`, `should_activate_active_crypto_bonuses`, `sabotaged_resources`, `clear_sabotaged_resources_if_necesary`). Без `should_initiate_resistance` движок считает оккупированным каждый регион мира.
- **Обязательные базовые файлы при `replace_path`:** для `common/ideas` всегда нужны законы `economy`, `trade_laws`, `mobilization_laws` с `default = yes`; для сценариев вне 1936–1949 обязателен `common/defines/mo_defines.lua` (`START_DATE`, `END_DATE`, `TENSION_TIME_SCALE_START_DATE`). Не создавать `replace_path` на системные папки, которых нет в моде.
- **Семантический аудит `history/states/` и тегов:** проверять не только существование `owner` и `capital`, но и наличие `add_core_of` у владельца на своих регионах, а также отсутствие подменённых названий тегов в локализации (сверять имя тега с реальной страной).
- **Область видимости (`scope`) на старте:** в `on_startup` и эффектах проверять, что страновые переменные, духи и баланс власти выставляются внутри области конкретной страны.
- **Локализация и UI:** в `localisation/russian/` русская/украинская/белорусская/китайская техника пишется кириллицей (без `Msta-S`, `Tigr-M`, `BTR-82A`); базовые (глобальные) ключи техники — нейтральные, без названий США для всех стран.
- **Палитра карты:** в `common/countries/colors.txt` держать приглушённые цвета (`S <= 0.48`, `V <= 0.66`).
- **Лаунчер Paradox:** никогда не править внешний `.mod` файл — лаунчер перезаписывает его из `descriptor.mod` внутри папки мода.

## Документация проекта
- [docs/GDD.md](docs/GDD.md) — общий дизайн-документ и дорожная карта.
- [docs/LORE.md](docs/LORE.md) — лор, три акта, театры войны, ключевые особенности.
- [docs/TIMELINE.md](docs/TIMELINE.md) — детальная хронология событий 2027–2032.
- [docs/MECHANICS.md](docs/MECHANICS.md) — Часы Судного дня, эффект «растянутого одеяла», 5 параметров выживания.
- [docs/UKR_FOCUSES.md](docs/UKR_FOCUSES.md) — детальное дерево фокусов Украины.
- [docs/USA_FOCUSES.md](docs/USA_FOCUSES.md) — детальное дерево фокусов США.
- [docs/RUS_FOCUSES.md](docs/RUS_FOCUSES.md) — детальное дерево фокусов России.
- [docs/BALANCE.md](docs/BALANCE.md) — математика Часов, вязкость фронтов (эталон — Украина), сетка фокусов.

## Официальная документация HOI4 (Paradox Wiki)
- https://hoi4.paradoxwikis.com/Bookmark_modding
- https://hoi4.paradoxwikis.com/Decision_modding
- https://hoi4.paradoxwikis.com/Event_modding
- https://hoi4.paradoxwikis.com/On_actions
- https://hoi4.paradoxwikis.com/Effect
- https://hoi4.paradoxwikis.com/Conditions
- https://hoi4.paradoxwikis.com/Modifiers
- https://hoi4.paradoxwikis.com/Scopes
- https://hoi4.paradoxwikis.com/Localisation
- https://hoi4.paradoxwikis.com/Data_structures
- https://hoi4.paradoxwikis.com/National_focus_modding
- https://hoi4.paradoxwikis.com/Idea_modding
- https://hoi4.paradoxwikis.com/Dynamic_modifiers
- https://hoi4.paradoxwikis.com/Scripted_GUI_modding
- https://hoi4.paradoxwikis.com/Balance_of_power_modding
- https://hoi4.paradoxwikis.com/Interface_modding
- https://hoi4.paradoxwikis.com/State_modding
- https://hoi4.paradoxwikis.com/Country_creation
