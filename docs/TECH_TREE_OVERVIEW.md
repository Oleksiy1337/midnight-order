# Обзор дерева технологий — Midnight Order (1960–2040)

## Принцип дизайна
- **Полный реализм без sci-fi:** после 2027 года отсутствуют роботы, мехи и лазерное оружие — только практические модернизации (FPV, оптоволоконные каналы, КАЗ/ДЗ, антидрон-сетки, УМПК/JDAM-ER, мобильные группы ПВО, защита энергосетей и децентрализация цехов).
- **Единая шкала:** `1960–2040` во всех 14 файлах технологий (`common/technologies/*.txt`) и `interface/countrytechtreeview.gui`.
- **«Год дешёвых вещей» (2030+):** развилки `xor` позволяют выбирать между **дорогим высокоточным** вариантом (`mo_mbt_aps_2030`, `mo_semicon_local_2027`) и **массовым дешёвым** (`mo_mbt_mob_2035`, `mo_semicon_stockpile_2027`).
- **Оптимизация:** никаких `on_daily` циклов; эффекты выживания (`survival_bmd`, `survival_industry`, `survival_stockpile`, `survival_population`) начисляются однократно через `on_research_complete`.

## Ветки (встроены в штатные вкладки)
| Ветка | Вкладка HOI4 | Ключевые механики |
| :--- | :--- | :--- |
| Пехота и снаряжение | `infantry_folder` (`x=10, 12`) | `mo_infantry_eq` (1960→2035), ПТРК, ПЗРК, дробовики и рюкзаки РЭБ против FPV |
| Бронетехника / ОБТ | `nsb_armour_folder` / `armour_folder` (`x=8, 10`) | `mo_mbt_eq` (1960→2035), антидрон-сетки, `xor`: КАЗ vs мобилизационный пакет, СУВ 2040 |
| БПЛА и наземные дроны | `air_techs_folder` / `bba_air_techs_folder` (`x=12, 14` / `x=6, 8`) | `mo_drone_eq`: развед-БПЛА, FPV, оптоволокно против РЭБ, UGV снабжения |
| Авиация и планирующие бомбы | `air_techs_folder` / `bba_air_techs_folder` (`x=14` / `x=8`) | УМПК / JDAM-ER, модернизация БРЭО и ракет В-В |
| Артиллерия, ПВО/ПРО, ракеты | `artillery_folder` (`x=7, 9, 11`) | `mo_arty_eq`, `mo_sam_eq`, мобильные группы ПВО, контрбатарейные РЛС, `survival_bmd` |
| Флот и БЭК | `naval_folder` / `mtgnavalfolder` (`x=10`) | Береговые ПКР, минная война, морские ударные БПЛА (БЭК) |
| РЭБ и C4ISR | `electronics_folder` (`x=13`) | Тактическая РЭБ, LEO SATCOM, купольная РЭБ, сетецентричная РЭБ |
| Промышленность и выживание | `industry_folder` (`x=8, 10, 12`) | Линии БПЛА/БК, полупроводники (`xor`), защита энергосетей, децентрализация, ГО |

## Техническая привязка
- Новые категории: `common/technology_tags/00_technology.txt` (`mo_drone_tech`, `mo_ew_tech`, `mo_bmd_tech`, `mo_missile_tech`, `mo_resilience_tech`, `mo_usv_tech`).
- Архетипы техники: `common/units/equipment/mo_modern_equipment.txt`.
- Спрайты и иконки: `interface/zz_mo_technologies.gfx` + `docs/TECH_ICONS_MANIFEST.md`.
- Локализация (UTF-8 with BOM): `localisation/russian/mo_tech_l_russian.yml`, `localisation/english/mo_tech_l_english.yml`.
- **Важно по тегам:** Россия = `RUS`, КНДР = `NKO`, Индия = `RAJ` (`IND` — Индонезия), Талибан = `TAL`.
