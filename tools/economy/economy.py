# -*- coding: utf-8 -*-
"""Перенос мировой экономики в Midnight Order по единой формуле.

Страна получает заводы, сырьё и электростанции только из своей статистики.
Ставка пересчёта у каждой величины одна на весь мир, поправок для отдельных стран нет.

  python tools/economy/economy.py            показать итоги, ничего не менять
  python tools/economy/economy.py --check    сравнить файлы регионов с формулой
  python tools/economy/economy.py --write    записать раскладку в history/states, законы торговли и импорт топлива в history/countries,
                                             линии заводов в history/units и стартовые данные в common/scripted_effects

countries.csv  годовые показатели стран (источники: docs/ECONOMY.md, CREDITS.md)
regions.csv    доли регионов внутри страны: где стоят заводы, месторождения и настоящие электростанции
Нужен только Python 3.9 и новее.
"""
import collections
import csv
import glob
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

# ---------------------------------------------------------------- мировые ставки
RATE = {
    'civ': 20.0,        # гражданский завод: 20 млрд долл. добавленной стоимости обработки по ППС в год
    'arms': 2.5,        # военный завод или верфь: 2,5 млрд долл. продукции по ППС в год
    'ship': 2.2,        # цена 1000 GT гражданского судна, млн долл.
    'oil': 1.25,        # 1 нефти: 1,25 млн т в год (25 тыс. баррелей в сутки)
    'fuel': 55.6,       # 1 угля и газа: 55,6 ТВт·ч тепла (0,2 ЭДж)
    'steel': 0.25,      # 1 стали: 0,25 млн т
    'alu': 50.0,        # 1 алюминия: 50 тыс. т
    'rubber': 25.0,     # 1 каучука и полимеров: 25 тыс. т; уровень нефтехимии даёт 4
    'wafers': 50.0,     # 1 микросхем: 50 тыс. пластин 200 мм в месяц; уровень завода даёт 4
    'lng': 20.0,        # уровень терминала СПГ: вывоз 20 млн т в год, даёт 5 угля и газа
    'metal': 1000.0,    # 1 металлов: 0,1 % мировой добычи (средняя доля по корзине)
    'power': 10.0,      # уровень электростанции: 10 ТВт·ч в год
    'datacenter': 10.0, # уровень центра обработки данных: 10 ТВт·ч потребления в год
}
EXPLOSIVES_WORLD = 80   # уровней на весь мир: половина по доле страны в аммиаке, половина по доле в выпуске оружия
SHELLS_PER_GUN = 300    # стартовый запас снарядов на ствол
SHELL_WAR_RATE = 3.5    # средний расход на ствол в сутки у воюющей страны, для стартовых линий
SHELL_YEAR = 657        # тысяч снарядов в год с одного военного завода
# Топливо электростанций. Числа повторяют common/defines/mo_defines.lua и common/scripted_effects/mo_power_effects.txt
ENERGY_BASE = 2.0       # энергия, которая есть у каждой страны без угля и газа
ENERGY_COAL = 2.0       # энергия одной единицы угля и газа
POWER_RESERVE = 1.2     # тепловые станции в нужде дают на 20 % больше
LNG_COAL = 5            # уголь и газ с уровня терминала СПГ
TRADE_UNIT = 8          # сырьё за один гражданский завод
BASE_CIV = 1            # заводов сверх статистики каждому правительству: один всегда уходит на товары народного потребления

# Помощь, которую страна получает не деньгами на границе, а чужими заводами: военные и гражданские заводы за границей.
# Украина, 2025 год, Кильский институт: 42 млрд долл. военной помощи минус 7 млрд заказов самим украинским заводам, по 2,5 млрд на завод;
# 44 млрд долл. бюджетной помощи по ППС (3,22) и 20 млрд на завод.
AID = {'UKR': (int(35 / RATE['arms']), int(44 * 3.22 / RATE['civ']))}
BASE_GAME_RES = {'motorized_equipment_1': {'steel': 1, 'rubber': 1}}  # грузовики мод берёт из базовой игры

# ---------------------------------------------------------------- правила карты
MAX_SLOTS = 50          # NDefines.NBuildings.MAX_SHARED_SLOTS
SLOT_CAP = {'industrial_complex': 30, 'arms_factory': 30, 'dockyard': 20, 'synthetic_refinery': 10, 'mo_chip_plant': 15,
            'mo_explosives_plant': 5, 'mo_lng_terminal': 5, 'mo_data_center': 5}
POWER = [('thermal', 'mo_power_plant'), ('nuclear', 'nuclear_reactor'), ('hydro', 'mo_hydro_plant'), ('renew', 'mo_renewable_plant')]
POWER_CAP = 50
FOREIGN_SLOTS = ('fuel_silo', 'rocket_site', 'stronghold_network', 'nuclear_reactor_heavy_water', 'energy_infrastructure', 'industrial_infrastructure', 'mega_gun_emplacement')
MANAGED = list(SLOT_CAP) + [b for _, b in POWER]
RES = [('steel', 'steel'), ('oil', 'oil'), ('fuel', 'coal'), ('alu', 'aluminium'), ('rubber', 'rubber'), ('rare', 'tungsten'), ('crti', 'chromium')]
RES_ORDER = ['oil', 'aluminium', 'rubber', 'tungsten', 'steel', 'chromium', 'coal']


# Закон торговли по доле вывоза топлива: сколько сырья уходит на рынок
LAWS = [('limited_exports', 0.25), ('export_focus', 0.50), ('free_trade', 0.80)]
GUNS = ('artillery_equipment', 'mo_arty_eq', 'mo_mlrs_eq')
SHELL = 'mo_shell_eq_1'


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return 0.0


def rnd(x):
    return int(math.floor(x + 0.5))


# ---------------------------------------------------------------- чтение
def read_csv(name):
    with open(os.path.join(HERE, name), encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f, delimiter=';'))


def tokens(text):
    return re.findall(r'"[^"]*"|[{}=<>]|[^\s{}=<>"]+', re.sub(r'#[^\n]*', '', text))


def parse(tk, i=0):
    out = []
    while i < len(tk):
        t = tk[i]
        if t == '}':
            return out, i + 1
        if i + 1 < len(tk) and tk[i + 1] == '=':
            if tk[i + 2] == '{':
                v, i = parse(tk, i + 3)
            else:
                v, i = tk[i + 2].strip('"'), i + 3
            out.append((t, v))
        else:
            out.append((None, t))
            i += 1
    return out, i


def get(b, k, d=None):
    for a, v in b:
        if a == k:
            return v
    return d


def load_states():
    slots = {}
    for fn in glob.glob(os.path.join(ROOT, 'common', 'state_category', '*.txt')):
        for k, v in get(parse(tokens(open(fn, encoding='utf-8-sig').read()))[0], 'state_categories', []):
            slots[k] = int(num(get(v, 'local_building_slots', 0)))
    coast = set()
    with open(os.path.join(ROOT, 'map', 'definition.csv'), encoding='utf-8', errors='replace') as f:
        for line in f:
            c = line.strip().split(';')
            if len(c) > 5 and c[4] == 'land' and c[5].lower() == 'true':
                coast.add(int(c[0]))
    st = {}
    for fn in glob.glob(os.path.join(ROOT, 'history', 'states', '*.txt')):
        s = get(parse(tokens(open(fn, encoding='utf-8-sig').read()))[0], 'state')
        h = get(s, 'history', [])
        if not get(h, 'owner'):
            continue
        b = {k: num(v) for k, v in get(h, 'buildings', []) if isinstance(v, str) and k}
        st[int(get(s, 'id'))] = dict(
            file=fn, name=os.path.basename(fn)[:-4], owner=get(h, 'owner'), tag=get(h, 'controller') or get(h, 'owner'), pop=max(1.0, num(get(s, 'manpower'))),
            cat=slots.get(get(s, 'state_category'), 0), b=b, res={k: num(v) for k, v in get(s, 'resources', []) if k},
            extra=int(num(get(h, 'add_extra_state_shared_building_slots', 0))), coastal=any(int(p) in coast for _, p in get(s, 'provinces', [])))
    return st


# ---------------------------------------------------------------- формула: страна
def countries():
    rows = read_csv('countries.csv')
    c = {r['iso']: {k: (v if k in ('iso', 'tags', 'fuel_from') else num(v)) for k, v in r.items()} for r in rows}
    arms = sum(p['arms'] * p['ppp'] for p in c.values())
    ammonia = sum(p['ammonia_kt'] for p in c.values())
    out = {}
    for i, p in c.items():
        q = {'tags': p['tags'].split(), 'need': p['need_ratio'] or 1.0}
        q['civ'] = p['mva_ppp'] / RATE['civ']
        q['mil'] = (p['arms'] - p['naval']) * p['ppp'] / RATE['arms']
        q['dock'] = (p['naval'] + p['ships_kgt'] * RATE['ship'] / 1000) * p['ppp'] / RATE['arms']
        q['oil'] = p['oil_mt'] / RATE['oil']
        # нефть, сожжённая в электростанциях страны, которая добывает её сама, идёт в общий счёт топлива
        burnt = p['oil_power_twh'] / 0.36
        q['fuel'] = (p['coal_twh'] + p['gas_twh'] + (burnt if p['oil_mt'] * 11.63 > burnt else 0)) / RATE['fuel']
        q['steel'] = p['steel_mt'] / RATE['steel']
        q['alu'] = p['alu_kt'] / RATE['alu']
        q['rubber'] = p['nat_rubber_kt'] / RATE['rubber']
        q['refinery'] = p['syn_rubber_kt'] / RATE['rubber'] / 4
        q['chips'] = p['wafers_k'] / RATE['wafers'] / 4
        q['lng'] = p['lng_out_mt'] / RATE['lng']
        q['rare'] = p['rare_share'] * RATE['metal']
        q['crti'] = p['crti_share'] * RATE['metal']
        q['explosives'] = EXPLOSIVES_WORLD * 0.5 * (p['ammonia_kt'] / ammonia + p['arms'] * p['ppp'] / arms)
        q['datacenter'] = p['datacenter_twh'] / RATE['datacenter']
        for k, _ in POWER:
            q[k] = p[k + '_twh'] / RATE['power']
        out[i] = q
    return out


def power_levels(q):
    """Уровни электростанций страны: целое число, виды делятся по наибольшему остатку."""
    v = {k: q[k] for k, _ in POWER}
    total = sum(v.values())
    n = rnd(total)
    if n == 0 and total >= 0.3:
        n = 1
    a = {k: math.floor(x) for k, x in v.items()}
    for k in sorted(v, key=lambda k: a[k] - v[k])[:max(0, n - sum(a.values()))]:
        a[k] += 1
    return a


# ---------------------------------------------------------------- формула: регионы
def alloc(total, w, cap):
    """Делит целое число по весам с потолками. Возвращает раскладку и остаток, которому не хватило места."""
    a = {s: 0 for s in w}
    left = int(total)
    while left > 0:
        act = [s for s in w if a[s] < cap[s] and w[s] > 0]
        if not act:
            break
        sw = sum(w[s] for s in act)
        f = {s: min(cap[s] - a[s], left * w[s] / sw) for s in act}
        add = {s: math.floor(f[s] + 1e-9) for s in act}
        got = sum(add.values())
        for s in act:
            a[s] += add[s]
        left -= got
        order = sorted((s for s in act if a[s] < cap[s]), key=lambda s: (add[s] - f[s], -w[s], s))
        if left and left <= len(order):
            for s in order[:left]:
                a[s] += 1
            left = 0
        elif got == 0:
            break
    return a, left


def yield_factor(s):
    """Во сколько раз игра увеличивает сырьё региона: +20 % за связь со столицей и +15 % за уровень инфраструктуры."""
    return 1.2 + 0.15 * s['b'].get('infrastructure', 0)


def layout(st, q):
    iso = {t: i for i, c in q.items() for t in c['tags']}
    w = {int(r['state']): {k: num(v) for k, v in r.items() if k not in ('state', 'name')} for r in read_csv('regions.csv')}
    zero = collections.defaultdict(float)
    group = collections.defaultdict(list)
    for s in sorted(st):
        group[iso.get(st[s]['tag'], '?')].append(s)
    out = {s: collections.Counter() for s in st}
    res = {s: {} for s in st}
    lost = []
    for g, ss in sorted(group.items()):
        c = q.get(g)
        if not c:
            lost.append((g, 'нет в countries.csv', len(ss)))
            continue
        weight = lambda k, among: {s: w.get(s, zero).get(k, 0.0) for s in among}
        own = {s: sum(int(st[s]['b'].get(b, 0)) for b in FOREIGN_SLOTS) for s in ss}
        slotted = [s for s in ss if st[s]['cat'] > 0 or any(w.get(s, zero).get(k, 0) for k in ('civ', 'mil', 'dock', 'refinery', 'chips', 'explosives', 'lng', 'datacenter'))]
        room = {s: (MAX_SLOTS - 2 - own[s] if s in slotted else 0) for s in ss}
        shore = [s for s in slotted if st[s]['coastal']]

        def place(b, total, weights, among):
            free = {s: min(SLOT_CAP[b] - out[s][b], room[s]) for s in among}
            a, left = alloc(total, {s: weights.get(s, 0) for s in among}, free)
            if left:
                a2, left = alloc(left, {s: st[s]['pop'] for s in among}, {s: free[s] - a[s] for s in among})
                for s, v in a2.items():
                    a[s] += v
            for s, v in a.items():
                out[s][b] += v
                room[s] -= v
            if left:
                lost.append((g, b, left))

        civ = weight('civ', slotted)
        for t in sorted({st[s]['tag'] for s in ss}):
            seat = [s for s in slotted if st[s]['tag'] == t]
            if seat:
                s = max(seat, key=lambda s: (civ[s], st[s]['pop']))
                out[s]['industrial_complex'] += BASE_CIV
                room[s] -= BASE_CIV
        place('mo_lng_terminal', rnd(c['lng']), weight('lng', shore), shore)
        place('mo_chip_plant', rnd(c['chips']), weight('chips', slotted), slotted)
        place('mo_explosives_plant', rnd(c['explosives']), {s: w.get(s, zero).get('explosives', 0) + 0.001 * w.get(s, zero).get('refinery', 0) for s in slotted}, slotted)
        place('mo_data_center', rnd(c['datacenter']), weight('datacenter', slotted), slotted)
        place('synthetic_refinery', rnd(c['refinery']), weight('refinery', slotted), slotted)
        place('dockyard', rnd(c['dock']), weight('dock', shore), shore)
        place('arms_factory', rnd(c['mil']), weight('mil', slotted), slotted)
        # гражданские заводы: корень из (доля промышленного района x доля населения)
        place('industrial_complex', rnd(c['civ']), {s: math.sqrt((civ[s] + 0.05) * st[s]['pop']) for s in slotted}, slotted)
        lv = power_levels(c)
        for k, b in POWER:
            pw = weight(k + '_mw', ss)
            if not any(pw.values()):
                pw = {s: st[s]['pop'] for s in ss}
            a, left = alloc(lv[k], pw, {s: POWER_CAP for s in ss})
            for s, v in a.items():
                out[s][b] += v
            if left:
                lost.append((g, b, left))
        for k, r in RES:
            t = c[k] - (5 * rnd(c['lng']) if k == 'fuel' else 0)
            pw = weight(k, ss)
            if t < 0.5:
                continue
            if not any(pw.values()):
                lost.append((g, r, round(t, 1)))
                continue
            sw = sum(pw.values())
            raw = {s: t * x / sw / yield_factor(st[s]) for s, x in pw.items() if x > 0}
            a = {s: math.floor(x) for s, x in raw.items()}
            for s in sorted(raw, key=lambda s: (a[s] - raw[s], s)):
                if sum(a[z] * yield_factor(st[z]) for z in a) + 0.5 * yield_factor(st[s]) <= t:
                    a[s] += 1
            for s, x in a.items():
                if x:
                    res[s][r] = x
    extra = {}
    for s in st:
        used = sum(out[s][b] for b in SLOT_CAP)
        other = sum(int(st[s]['b'].get(b, 0)) for b in FOREIGN_SLOTS)
        need = used + other + (max(2, math.ceil(0.15 * used)) if used else 0)
        extra[s] = max(0, min(MAX_SLOTS, need) - st[s]['cat'])
    return out, res, extra, lost


# ---------------------------------------------------------------- запись
def block(lines, start):
    """Номер строки, где закрывается блок, открытый в строке start."""
    d = 0
    for i in range(start, len(lines)):
        t = re.sub(r'#.*', '', lines[i])
        d += t.count('{') - t.count('}')
        if d == 0:
            return i
    raise ValueError('нет закрывающей скобки')


def find(lines, pattern, a=0, b=None):
    for i in range(a, len(lines) if b is None else b):
        if re.match(pattern, lines[i]):
            return i
    return -1


def rewrite(s, out, res, extra):
    raw = open(s['file'], encoding='utf-8', newline='').read()
    lines = raw.replace('\r\n', '\n').split('\n')
    # сырьё
    r = find(lines, r'\s*resources\s*=\s*\{')
    new = []
    if any(res.values()):
        new = ['\tresources = {'] + ['\t\t%s = %d' % (k, res[k]) for k in RES_ORDER if res.get(k)] + ['\t}']
    if r >= 0:
        e = block(lines, r)
        if not new and e + 1 < len(lines) and not lines[e + 1].strip():
            e += 1
        lines[r:e + 1] = new
    elif new:
        h = find(lines, r'\s*history\s*=\s*\{')
        lines[h:h] = new + ['']
    # ячейки сверх категории
    x = find(lines, r'\s*add_extra_state_shared_building_slots\s*=')
    if x >= 0:
        del lines[x]
    h = find(lines, r'\s*history\s*=\s*\{')
    if extra:
        o = find(lines, r'\s*owner\s*=', h)
        lines.insert(o + 1, '\t\tadd_extra_state_shared_building_slots = %d' % extra)
    # постройки
    he = block(lines, h)
    b = find(lines, r'\s*buildings\s*=\s*\{', h, he)
    add = ['\t\t\t%s = %d' % (k, out[k]) for k in MANAGED if out.get(k)]
    if b < 0:
        if add:
            lines[he:he] = ['\t\tbuildings = {'] + add + ['\t\t}']
    else:
        e = block(lines, b)
        body, d = [], 0
        for t in lines[b + 1:e]:
            m = re.match(r'\s*([A-Za-z_]+)\s*=\s*\d+', t)
            if not (d == 0 and m and m[1] in MANAGED):
                body.append(t)
            z = re.sub(r'#.*', '', t)
            d += z.count('{') - z.count('}')
        k = find(body, r'\s*infrastructure\s*=')
        body[k + 1:k + 1] = add
        lines[b + 1:e] = body
    text = '\n'.join(lines).replace('\n', '\r\n')
    if text != raw:
        open(s['file'], 'w', encoding='utf-8', newline='').write(text)
        return True
    return False


def army(tag):
    """Стволы артиллерии во всех дивизиях страны на старте."""
    global _need
    if _need is None:
        _need = {}
        for fn in glob.glob(os.path.join(ROOT, 'common', 'units', '*.txt')):
            for k, v in get(parse(tokens(open(fn, encoding='utf-8-sig').read()))[0], 'sub_units', []):
                if isinstance(v, list):
                    _need[k] = sum(num(n) for a, n in get(v, 'need', []) if a in GUNS)
    path = os.path.join(ROOT, 'history', 'units', 'MO_%s_2027.txt' % tag)
    if not os.path.exists(path):
        return 0
    body = parse(tokens(open(path, encoding='utf-8-sig').read()))[0]
    guns = {}

    def walk(b, key):
        for k, v in b:
            if k == key and isinstance(v, list):
                yield v
            elif isinstance(v, list):
                for x in walk(v, key):
                    yield x
    for t in walk(body, 'division_template'):
        guns[get(t, 'name', '').strip('"')] = sum(_need.get(k, 0) for part in ('regiments', 'support') for k, _ in get(t, part, []))
    return int(sum(guns.get(get(d, 'division_template', '').strip('"'), 0) for d in walk(body, 'division')))


_need = None


def wars():
    """Кто воюет в первый день: declare_war_on в history/countries."""
    out = set()
    for fn in glob.glob(os.path.join(ROOT, 'history', 'countries', '*.txt')):
        for m in re.finditer(r'declare_war_on\s*=\s*\{([^}]*)\}', open(fn, encoding='utf-8-sig').read()):
            out |= {os.path.basename(fn)[:3], re.search(r'target\s*=\s*(\w+)', m[1])[1]}
    return out


def shell_lines(guns, total, war):
    """Сколько военных заводов на старте точат снаряды."""
    if not guns or not total:
        return 0
    return min(max(1, rnd(guns * SHELL_WAR_RATE * 365 / 1000 / SHELL_YEAR)), max(1, total // 4)) if war else int(total >= 5)


LINE = """	add_equipment_production = {
		equipment = {
			type = %s
			creator = "%s"
		}
		requested_factories = %d
		progress = 0.2
		efficiency = 80
	}
"""


def scale_lines(total, path, shells):
    """Делит военные заводы страны между её линиями в прежних пропорциях. Снаряды идут отдельной линией."""
    data = open(path, 'rb').read()
    raw = data.decode('utf-8-sig').replace('\r\n', '\n')
    tag = os.path.basename(path)[3:6]
    one = r'\tadd_equipment_production = \{\n(?:(?!\tadd_equipment_production)[\s\S])*?\n\t\}\n'
    text = re.sub(one, lambda m: '' if SHELL in m[0] else m[0], raw)
    old = [int(x) for x in re.findall(r'requested_factories\s*=\s*(\d+)', text)]
    if not old or total <= 0:
        return False
    rest = total - shells
    if rest >= len(old):
        a, _ = alloc(rest - len(old), dict(enumerate(old)), {i: 150 for i in range(len(old))})
        new = [a[i] + 1 for i in range(len(old))]
    else:
        a, _ = alloc(rest, dict(enumerate(old)), {i: 150 for i in range(len(old))})
        new = [a[i] for i in range(len(old))]
    if sum(old) != rest:
        it = iter(new)
        text = re.sub(r'(requested_factories\s*=\s*)\d+', lambda m: m[1] + str(next(it)), text)
        # линия без заводов убирается целиком
        text = re.sub(one, lambda m: '' if 'requested_factories = 0\n' in m[0] else m[0], text)
    if shells:
        last = [m.end() for m in re.finditer(one, text)]
        k = last[-1] if last else text.index('\n', text.index('instant_effect = {')) + 1
        text = text[:k] + LINE % (SHELL, tag, shells) + text[k:]
    if text == raw:
        return False
    if b'\r\n' in data:
        text = text.replace('\n', '\r\n')
    open(path, 'wb').write((b'\xef\xbb\xbf' if data.startswith(b'\xef\xbb\xbf') else b'') + text.encode('utf-8'))
    return True


def write_laws(rows, by):
    """Закон торговли открытой экономики: ближайший к настоящей доле вывоза угля, газа и нефти.
    У стран почти без своего топлива (меньше 3 единиц) закон остаётся прежним: вывозят они другое."""
    n = 0
    share = {t: r['export_share'] for r in rows for t in r['tags'].split() if r.get('export_share')}
    for fn in glob.glob(os.path.join(ROOT, 'history', 'countries', '*.txt')):
        tag = os.path.basename(fn)[:3]
        if tag not in share or by[tag]['coal'] + by[tag]['oil'] < 3:
            continue
        law = min(LAWS, key=lambda x: abs(x[1] - num(share[tag])))[0]
        data = open(fn, 'rb').read()
        new = re.sub(br'(?m)^(\s*)(?:export_focus|free_trade)(\s*)$', lambda m: m[1] + law.encode() + m[2], data, count=1)
        if new != data:
            open(fn, 'wb').write(new)
            n += 1
    return n


def plants_burn(q, c):
    """Сколько энергии топлива просят тепловые станции страны на старте. Тот же расчёт, что в mo_power_baseline и mo_power_update."""
    heat = c['mo_power_plant']
    clean = c['nuclear_reactor'] + c['mo_hydro_plant'] + c['mo_renewable_plant']
    made = heat + clean
    works = c['industrial_complex'] + c['arms_factory'] + c['dockyard']
    if not made or not works:
        return 0.0, 0.0
    use = min(0.5, max(0.1, 0.6 * made / works)) * works + c['mo_data_center']
    demand = use + max(0.3 * made, made * q['need'] - use)
    return min(max(0.0, demand - clean), POWER_RESERVE * heat), demand


def write_imports(rows, q, by):
    """Топливо, которого странам не хватает в первый день, они уже покупают у своего главного поставщика (столбец fuel_from)."""
    n = 0
    row = {t: r for r in rows for t in r['tags'].split()}
    keep = {law: 1 - x for law, x in LAWS}
    for fn in glob.glob(os.path.join(ROOT, 'history', 'countries', '*.txt')):
        tag = os.path.basename(fn)[:3]
        if tag not in row:
            continue
        data = open(fn, 'rb').read()
        text = re.sub(r'# Топливо для электростанций[^\n]*\n(?:create_import[^\n]*\n)*', '', data.decode('utf-8-sig'))
        law = re.findall(r'(?m)^\s*(free_trade|export_focus|limited_exports|closed_economy)\b', text)
        burn, demand = plants_burn(q[row[tag]['iso']], by[tag])
        own = ENERGY_BASE + ENERGY_COAL * (by[tag]['coal'] + LNG_COAL * by[tag]['mo_lng_terminal']) * (keep.get(law[-1], 1) if law else 0.5)
        if burn - own > 0.05 * demand:
            lots = math.ceil((burn - own) / ENERGY_COAL / TRADE_UNIT - 1e-9)
            if row[tag]['fuel_from']:
                if not text.endswith('\n'):
                    text += '\r\n'
                text += '# Топливо для электростанций, записывает tools/economy/economy.py\r\n'
                text += 'create_import = { resource = coal factories = %d exporter = %s }\r\n' % (lots, row[tag]['fuel_from'])
            else:
                print('топлива не хватает, поставщик не указан: %s, нужно заводов %d' % (tag, lots))
        new = (b'\xef\xbb\xbf' if data.startswith(b'\xef\xbb\xbf') else b'') + text.encode('utf-8')
        if new != data:
            open(fn, 'wb').write(new)
            n += 1
    return n


def write_effects(q, st, by):
    """Стартовые данные механик: недостача электричества и запас снарядов."""
    need = collections.defaultdict(list)
    seen = sorted({st[s]['tag'] for s in st})
    for c in q.values():
        for t in c['tags']:
            if c['need'] != 1 and t in seen:
                need[c['need']].append(t)
    x = ['# Создано tools/economy/economy.py --write, вручную не править.', '',
         '# Во сколько раз спрос на электричество больше того, что вырабатывают станции (страны с отключениями)',
         'mo_power_start_need = {', '\tset_variable = { mo_pw_need = 1 }']
    for k in sorted(need):
        x += ['\tif = {', '\t\tlimit = {', '\t\t\tOR = {'] + ['\t\t\t\ttag = ' + t for t in sorted(need[k])] + ['\t\t\t}', '\t\t}', '\t\tset_variable = { mo_pw_need = %g }' % k, '\t}']
    x += ['}', '', '# Запас снарядов: %d выстрелов на ствол, единица снаряжения = 1000 выстрелов' % SHELLS_PER_GUN, 'mo_shell_start_stock = {']
    for t in seen:
        a = rnd(army(t) * SHELLS_PER_GUN / 1000)
        if a:
            x.append('\t%s = { add_equipment_to_stockpile = { type = %s amount = %d producer = %s } }' % (t, SHELL, a, t))
    x += ['}', '', '# Заводы партнёров за границей и сырьё, которое им возят. Дальше сырьём управляет mo_aid_update', 'mo_aid_start = {']
    for t, (arms, civ) in AID.items():
        x += ['\t%s = {' % t, '\t\tadd_offsite_building = { type = arms_factory level = %d }' % arms, '\t\tadd_offsite_building = { type = industrial_complex level = %d }' % civ]
        x += ['\t\tset_variable = { mo_aid_full_%s = %d }' % (r.replace('mo_', ''), a) for r, a in sorted(aid_materials(t, arms).items())]
        x += ['\t\tadd_dynamic_modifier = { modifier = mo_aid_state }', '\t\tmo_aid_update = yes', '\t}']
    x += ['}', '']
    path = os.path.join(ROOT, 'common', 'scripted_effects', 'mo_economy_start.txt')
    open(path, 'w', encoding='utf-8', newline='').write('\r\n'.join(x))


def equipment_resources():
    """Сырьё на завод у каждого вида снаряжения мода. Чего нет в файле, берётся у предка, потом у архетипа."""
    eq = {}
    for fn in glob.glob(os.path.join(ROOT, 'common', 'units', 'equipment', '*.txt')):
        for k, v in get(parse(tokens(open(fn, encoding='utf-8-sig').read()))[0], 'equipments', []):
            if isinstance(v, list):
                eq[k] = v
    out = dict(BASE_GAME_RES)
    for k in eq:
        e, r = k, None
        while e in eq and r is None:
            r = get(eq[e], 'resources')
            e = get(eq[e], 'parent') or get(eq[e], 'archetype')
        out[k] = {a: num(b) for a, b in r or []}
    return out


def aid_materials(tag, factories):
    """Сырьё для заводов за границей: их доля от того, что просят все линии страны."""
    eq, need, total = equipment_resources(), collections.Counter(), 0
    text = open(os.path.join(ROOT, 'history', 'units', 'MO_%s_2027.txt' % tag), encoding='utf-8-sig').read()
    for kind, n in re.findall(r'add_equipment_production = \{\s*equipment = \{\s*type = (\w+)[\s\S]*?requested_factories = (\d+)', text):
        total += int(n)
        for r, a in eq[kind].items():
            need[r] += a * int(n)
    return {r: math.ceil(need[r] * factories / total) for r in need if need[r]}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    st, q = load_states(), countries()
    out, res, extra, lost = layout(st, q)
    total = collections.Counter()
    by = collections.defaultdict(collections.Counter)
    for s in st:
        for b, v in out[s].items():
            total[b] += v
            by[st[s]['tag']][b] += v
        for r, v in res[s].items():
            total[r] += v * yield_factor(st[s])
            by[st[s]['tag']][r] += v * yield_factor(st[s])
    if '--write' in sys.argv:
        n = sum(rewrite(st[s], out[s], res[s], extra[s]) for s in st)
        m = 0
        war = wars()
        for path in glob.glob(os.path.join(ROOT, 'history', 'units', 'MO_*_2027.txt')):
            t = os.path.basename(path)[3:6]
            mil = by[t]['arms_factory'] + AID.get(t, (0, 0))[0]
            m += scale_lines(mil, path, shell_lines(army(t), mil, t in war))
        rows = read_csv('countries.csv')
        k = write_laws(rows, by)
        i = write_imports(rows, q, by)
        write_effects(q, st, by)
        print('записано регионов: %d, файлов с линиями: %d, законов торговли: %d, импорта топлива: %d' % (n, m, k, i))
    elif '--check' in sys.argv:
        bad = 0
        for s in st:
            have = {b: int(st[s]['b'].get(b, 0)) for b in MANAGED if st[s]['b'].get(b)}
            want = {b: v for b, v in out[s].items() if v}
            if have != want or {k: int(v) for k, v in st[s]['res'].items()} != res[s] or st[s]['extra'] != extra[s]:
                bad += 1
                print(st[s]['name'], have, want, st[s]['res'], res[s], st[s]['extra'], extra[s])
        print('расхождений с формулой:', bad)
        return bad
    else:
        cols = ['industrial_complex', 'arms_factory', 'dockyard', 'mo_power_plant', 'nuclear_reactor', 'mo_hydro_plant', 'mo_renewable_plant',
                'synthetic_refinery', 'mo_chip_plant', 'mo_explosives_plant', 'mo_lng_terminal', 'mo_data_center'] + RES_ORDER
        head = ['гражд', 'воен', 'верфи', 'ТЭС', 'АЭС', 'ГЭС', 'ВИЭ', 'нефтех', 'чипы', 'взрывч', 'СПГ', 'ЦОД', 'нефть', 'алюм', 'каучук', 'редкие', 'сталь', 'хромтит', 'топливо']
        print('тег  ' + ' '.join('%7s' % h for h in head))
        print('мир  ' + ' '.join('%7d' % round(total[k]) for k in cols))
        for t in sorted(by, key=lambda t: -(by[t]['industrial_complex'] + by[t]['arms_factory'] + by[t]['dockyard'])):
            print(t + '  ' + ' '.join('%7d' % round(by[t][k]) for k in cols))
    for x in lost:
        print('не размещено:', *x)
    return 0


if __name__ == '__main__':
    sys.exit(1 if main() else 0)
