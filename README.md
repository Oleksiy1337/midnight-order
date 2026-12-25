# Midnight Order: Last Days of the Old World

![Midnight Order Logo](assets/midnight_order_logo.jpg)

Глобальный мод для **Hearts of Iron IV** в жанре мрачного геополитического триллера: от современной войны в Украине и эффекта домино на ключевых театрах — через тотальную конвенциональную Третью мировую под тиканье **Часов Судного дня** — к ядерной полуночи **`00:00`** и формированию **Нового мирового порядка**.

> **Статус разработки:** Ранний концепт / прототип. Текущий фокус — **Акты I и II** (современность → эскалация → тотальная война → `00:00`).

---

## Ключевые идеи

* **Старт кампании — 1 января 2027 года.**
* **Эффект домино вместо одной линейной войны:** Украина и прямое столкновение НАТО и РФ переплетаются с кризисами вокруг Тайваня, Кореи, Южной Азии (Индия–Пакистан) и Ближнего Востока — где **США реально начинают войну из-за кризиса вокруг Ормузского пролива** (а также возможными операциями в Карибском бассейне / Кубе).
* **Часы Судного дня (`0–100` / `23:55 → 00:00`):** никакого ядерного обмена с первого дня. Государства ведут изнурительную обычную тотальную войну до самого срыва предохранителей.
* **Подготовка к неизбежному:** жёсткая дилемма между победой на фронте *сейчас* и выживанием государства *после `00:00`* (децентрализация промышленности, убежища, стратегические резервы, непрерывность власти, ПРО).

---

## Структура репозитория

```text
midnight-order/
├── assets/                          # Логотипы и брендинг
├── docs/
│   ├── GDD.md                       # Общий дизайн-документ и дорожная карта
│   ├── LORE.md                      # Подробный лор (2027, 3 акта, театры, тон мода)
│   ├── TIMELINE.md                  # Детальная хронология событий (2027–2032)
│   └── MECHANICS.md                 # Описание всех механик, переменных и связей с файлами
├── common/
│   ├── decisions/
│   │   ├── categories/              # Категории решений (Часы Судного дня, подготовка)
│   │   └── mo_doomsday_decisions.txt
│   └── on_actions/
│       └── mo_on_actions.txt        # Инициализация глобальных переменных и переменных выживания
├── events/
│   └── mo_doomsday_events.txt       # Стартовые события и каркас финала 00:00
├── history/
│   └── states/                      # Регионы (база Millennium Dawn, CC-BY-SA-4.0)
├── map/                             # Современная карта мира (база Millennium Dawn, CC-BY-SA-4.0)
├── localisation/
│   ├── english/
│   │   └── mo_l_english.yml         # Базовая английская локализация
│   └── russian/
│       └── mo_l_russian.yml         # Базовая русская локализация
├── AGENTS.md                        # Правила репозитория и ссылки на Paradox Wiki
├── CREDITS.md                       # Авторство и условия CC-BY-SA-4.0
├── LICENSE                          # Текст лицензии CC-BY-SA-4.0
└── descriptor.mod                   # Описание мода для HOI4 Launcher
```

---

## Лицензия и авторство карты

Современная карта (`map/`) и база регионов (`history/states/`) импортированы из **[Millennium Dawn: A Modern Day Mod](https://github.com/MillenniumDawn/Millennium-Dawn)** по лицензии **[CC-BY-SA-4.0](LICENSE)**. Подробности — в [CREDITS.md](CREDITS.md).

---

## Как подключить локально (для тестирования)

1. Скопируй или прилинкуй папку `midnight-order` в `Documents/Paradox Interactive/Hearts of Iron IV/mod/`.
2. Создай рядом файл `midnight-order.mod` с содержимым `descriptor.mod` + строкой `path="<путь_к_папке>"`.
3. Включи **Midnight Order: Last Days of the Old World** в лаунчере HOI4.

Документация проекта: [docs/GDD.md](docs/GDD.md) | [docs/LORE.md](docs/LORE.md) | [docs/TIMELINE.md](docs/TIMELINE.md) | [docs/MECHANICS.md](docs/MECHANICS.md) | [docs/BALANCE.md](docs/BALANCE.md) | [docs/ECONOMY.md](docs/ECONOMY.md) | [docs/ARMIES.md](docs/ARMIES.md) | [docs/FOCUSES_PLAN.md](docs/FOCUSES_PLAN.md) | [docs/UKR_FOCUSES.md](docs/UKR_FOCUSES.md) | [docs/USA_FOCUSES.md](docs/USA_FOCUSES.md) | [docs/RUS_FOCUSES.md](docs/RUS_FOCUSES.md) | [docs/AFRICA.md](docs/AFRICA.md).
