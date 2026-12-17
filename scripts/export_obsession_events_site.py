"""Build the file:// Obsession review catalogue from stable and the local EU5 mirror."""
import argparse
from collections import Counter, deque
from dataclasses import dataclass
import json
from pathlib import Path
import re
import sys
import textwrap

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "src/stable"
BASE = ROOT / ".eu5-base/reference_game_files/game"
DIST = ROOT / "sites/obsession-events/dist"
PREFIX = "window.SOL_OBSESSION_EVENTS_DATA = "
LANG = {"zh": "simp_chinese", "en": "english"}
GOODS = {"coffee": "咖啡", "tea": "茶", "tobacco": "烟草"}
EVENT_ID = re.compile(r"[\w-]+\.\d+")
THEME = re.compile(r"sol_obs|obsession|fashion", re.I)
TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|#[^\n]*|[{}]|[?!<>]=|[=<>]|[^\s{}"=#<>!?]+|[!?]')
OPS = {"=", "?=", "!=", "<=", ">=", "<", ">"}


@dataclass
class Node:
    key: str
    op: str
    value: str
    children: list
    line: int
    raw: str

    def all(self, key):
        return [n for n in self.children if n.key == key]

    def first(self, key):
        return next((n for n in self.children if n.key == key), EMPTY)

    def get(self, key):
        return self.first(key).value

    def walk(self, path=()):
        for child in self.children:
            yield child, path
            yield from child.walk(path + (child,))


EMPTY = Node("", "", "", [], 0, "")


def parse(text, filename="<string>"):
    """Ordered assignments and bare list items. Preserve original spans and repeated keys."""
    tokens = []
    end, line = 0, 1
    for m in TOKEN.finditer(text):
        if text[end:m.start()].strip():
            raise ValueError(f"{filename}:{line}: invalid token")
        line += text.count("\n", end, m.start())
        if not m[0].startswith("#"):
            tokens.append((m[0], line, m.start(), m.end()))
        line += m[0].count("\n")
        end = m.end()
    if text[end:].strip():
        raise ValueError(f"{filename}:{line}: incomplete string")
    pos = 0

    def peek():
        return tokens[pos][0] if pos < len(tokens) else None

    def block(nested):
        nonlocal pos
        result = []
        while peek() not in (None, "}"):
            key, number, start, _ = tokens[pos]
            op = value = ""
            children = []
            if key != "{":
                pos += 1
                if peek() in OPS:
                    op = peek()
                    pos += 1
                    if peek() in (None, "}"):
                        raise ValueError(f"{filename}:{number}: missing value")
                    if peek() != "{":
                        value = peek().strip('"')
                        pos += 1
            if (key == "{" or (op and not value)) and peek() == "{":
                pos += 1
                children = block(True)
            raw = text[start:tokens[pos-1][3]]
            indent = text[text.rfind("\n", 0, start)+1:start]
            if not indent.strip():
                raw = textwrap.dedent(indent + raw)
            result.append(Node(key, op, value, children, number, raw.expandtabs(4)))
        if nested != (peek() == "}"):
            raise ValueError(f"{filename}:{tokens[max(0, pos-1)][1]}: unbalanced braces")
        if nested:
            pos += 1
        return result

    return block(False)


def read(path):
    return path.read_text(encoding="utf-8-sig")


def location(path, node):
    return dict(source_file=path.relative_to(ROOT).as_posix(), line_number=node.line)


def event_nodes():
    for path in sorted((MOD / "in_game/events").rglob("*.txt")):
        ns = ""
        for n in parse(read(path), path):
            if n.key == "namespace":
                ns = n.value
            elif EVENT_ID.fullmatch(n.key) and THEME.search(f"{path.stem} {ns} {n.key}"):
                yield path, ns, n


def common(root, folder):
    for part in ("main_menu", "in_game"):
        yield from sorted((root / part / "common" / folder).rglob("*.txt"))


def definitions(path, body=None):
    for n in parse(read(path) if body is None else body, path):
        yield n.key.split(":")[-1], (path, n)


LOC = re.compile(r'^\s*([\w.:-]+):\d*\s*"((?:\\.|[^"\\])*)"', re.M)


def localizations(root, lang):
    for path in sorted((root / "main_menu/localization" / LANG[lang]).rglob("*.yml")):
        yield from LOC.findall(read(path))


def duration(n):
    return {k: n.get(k) for k in ("years", "months", "days", "weeks") if n.get(k)}


def firing_sources(events, helpers):
    """Trace pulse registrations through scripted effects to the actual dispatch."""
    sources = {n.key: [] for _, _, n in events}
    blocks = dict(helpers)
    queue = deque()
    for folder in ("on_action", "situations"):
        for path in common(MOD, folder):
            text = read(path)
            if not THEME.search(text):
                continue
            for key, pair in definitions(path, text):
                blocks[key] = pair
                if folder == "situations" or pair[1].first("on_actions").raw:
                    queue.append((key, folder, [], []))
    for path in sorted((MOD / "in_game/events").rglob("*.txt")):
        for key, pair in definitions(path):
            if EVENT_ID.fullmatch(key):
                blocks[key] = pair
                queue.append((key, "event", [], []))

    visited = set()
    while queue:
        key, kind, trail, inherited = queue.popleft()
        if key in visited or key not in blocks:
            continue
        visited.add(key)
        path, root = blocks[key]
        for n, parents in root.walk():
            target = (n.get("id") or n.value) if n.key.startswith("trigger_event") else ""
            if parents and parents[-1].key in ("events", "random_events", "first_valid"):
                target = n.value or n.key
            if target not in sources and n.key not in blocks:
                continue
            chain = trail + [key] + [p.key for p in parents if p.key.startswith("on_") and p.key != "on_actions"]
            guards = inherited + [g.raw for p in (root, *parents)
                                  for g in p.children if g.key in ("limit", "trigger")]
            if target in sources:
                entry = dict(kind=kind, chain=chain, guards=guards, delay=duration(n),
                             dispatch=n.raw, **location(path, n))
                local_limit = next((p.first("limit") for p in reversed(parents) if p.first("limit").raw), EMPTY)
                entry["conditions"] = [bilingual(lambda lang: condition(c, lang)) for c in local_limit.children]
                for i, p in enumerate(parents):
                    if p.key == "random_list":
                        entry["weight"] = parents[i+1].key
                        entry["total_weight"] = sum(int(c.key) for c in p.children if c.key.isdigit())
                sources[target].append(entry)
            elif n.key in blocks and n.key not in visited:
                queue.append((n.key, kind, chain, guards))
    for path, _, n in events:
        dhe = n.first("dynamic_historical_event")
        if dhe.raw:
            sources[n.key].append(dict(kind="dhe", chain=[dhe.key], guards=[],
                                       dispatch=dhe.raw, **location(path, dhe)))
    return sources


# Bilingual condition summaries preserve alternatives, negation, scopes and comparisons.
TERMS = {
    "has_ports": "拥有港口", "has_owner": "有所有者", "has_variable": "存在变量",
    "has_global_variable": "存在全局变量", "is_human": "玩家国家", "capital": "首都",
    "religion": "宗教", "religion.group": "宗教组", "government_type": "政体",
    "num_locations": "地点数", "continent": "大洲", "region": "地区", "is_land": "陆地",
    "market": "市场", "any_country": "存在国家", "any_owned_location": "存在自有地点",
    "any_location_in_region": "区域内地点", "any_location_in_sub_continent": "次大陆内地点",
    "any_neighbor_location": "存在相邻地点", "any_market_with_merchants": "有商人的市场",
    "is_produced_in_market": "市场生产", "is_traded_in_market": "市场交易",
    "raw_material": "原料", "is_market_center": "市场中心", "is_subject": "附属国",
    "is_colonial_subject": "殖民附属国", "owner": "所有者", "overlord": "宗主国",
    "current_age_or_later": "所处时代不早于", "age": "时代", "at_war": "处于战争",
    "has_or_had_tag": "当前或曾用国标", "has_estate_privilege": "拥有特权",
    "dynamic_historical_event_fired": "历史事件已发生", "count": "数量", "exists": "存在",
    "sol_obs_incumbent": "主导饮品", "location_rank": "地点等级", "is_at_war_with": "交战对象",
    "is_rival_of": "宿敌", "this": "当前对象", "root": "本国", "location": "地点",
    "random_country": "随机国家", "random_owned_location": "随机自有地点",
    "hidden_effect": "隐藏效果", "else": "否则", "if": "若", "else_if": "否则若",
    "save_scope_as": "保存目标", "set_variable": "设置变量", "remove_variable": "移除变量",
    "add_prestige": "威望", "add_stability": "稳定度", "add_legitimacy": "正统性",
    "add_government_power": "政府力量", "add_estate_satisfaction": "阶层满意度",
    "add_casus_belli": "获得宣战理由", "add_gold": "金钱", "change_gold_effect": "金钱倍率",
    "change_societal_value": "社会价值观", "event_illustration_estate_effect": "阶层插画",
    "add_temporary_demand": "临时市场需求", "trigger_event_silently": "静默触发",
    "trigger_event_non_silently": "触发事件", "grant_estate_privilege": "授予特权",
    "revoke_estate_privilege": "撤销特权", "lock_estate_privilege_effect": "锁定特权",
    "add_policy": "实施政策", "clergy_estate": "教士", "burghers_estate": "市民",
    "nobles_estate": "贵族", "peasants_estate": "农民",
    "traditionalist_vs_innovative": "守旧 ↔ 创新", "absolutism_vs_liberalism": "专制 ↔ 自由",
    "individualism_vs_communalism": "个人 ↔ 集体", "outward_vs_inward": "外向 ↔ 内向",
    "mercantilism_vs_free_trade": "重商 ↔ 自由贸易", "spiritualist_vs_humanist": "宗教 ↔ 人文",
    "capital_economy_vs_traditional_economy": "资本经济 ↔ 传统经济",
    "catholic": "天主教", "orthodox": "东正教", "christian": "基督教", "muslim": "伊斯兰教",
    "monarchy": "君主制", "rome": "罗马", "europe": "欧洲", "asia": "亚洲",
    "age_3_discovery": "地理大发现时代", "age_4_reformation": "宗教改革时代",
    "age_5_absolutism": "专制主义时代", "city": "城市", "town": "城镇", "megalopolis": "大都市",
    "sol_obs_rus_tobacco_banned": "俄国禁烟令", "sol_obs_tea_pivot_offered": "已提出饮品转向",
    "sol_obs_tea_pivot_done": "已完成饮品转向", "sol_obs_initialized": "痴迷系统已初始化",
    "yes": "是", "no": "否", **GOODS,
}
METRICS = {
    "x": ("热度", "heat"), "policy": ("政策", "policy"), "mkt_origin": ("市场起源", "market origin"),
    "country_visible": ("局势可见", "situation visible"), "outcome": ("结局", "outcome"),
    "display_hot20_share": ("热度 ≥20 占比", "share at heat ≥20"),
    "display_hot45_share": ("热度 ≥45 占比", "share at heat ≥45"),
    "display_market_demand": ("市场需求", "market demand"),
    "display_market_fulfillment": ("市场满足率", "market fulfillment"),
    "display_policy": ("政策", "policy"), "hot20": ("热度 ≥20 的地点数", "locations at heat ≥20"),
    "legacy_cd": ("传承冷却", "legacy cooldown"), "ev_cd": ("事件冷却", "event cooldown"),
    "world_hot_countries": ("全球热潮国家数", "hot countries"), "sit_age": ("局势月龄", "situation age"),
}


def label(s, lang):
    key = s.split(":")[-1]
    m = re.fullmatch(r"sol_obs_(.+)_(coffee|tea|tobacco)(_\d+)?", key)
    if m:
        metric, good, num = m.groups()
        if metric == "count20":
            return GOODS[good] + "热度 ≥20 的地点数" if lang == "zh" else good + " locations at heat ≥20"
        if metric == "seen":
            return f"{GOODS[good]}事件 {num[1:]} 已见" if lang == "zh" else f"{good} event {num[1:]} seen"
        if metric in METRICS:
            return GOODS[good] + METRICS[metric][0] if lang == "zh" else good + " " + METRICS[metric][1]
    return TERMS.get(key, s) if lang == "zh" else s.replace("_", " ")


def condition(n, lang):
    zh = lang == "zh"
    if n.key == "NOT" and len(n.children) == 1:
        child = n.children[0]
        if child.key in ("has_variable", "has_global_variable"):
            if child.value.startswith("sol_obs_outcome_"):
                return label(child.value, lang) + ("尚未确定" if zh else " unsettled")
            if child.value.startswith("sol_obs_seen_"):
                return label(child.value, lang).replace(" 已见", "未处于已见状态").replace(" seen", " not marked seen")
            if "_cd_" in child.value:
                return label(child.value, lang) + ("未生效" if zh else " inactive")
            return (("不存在 " if zh else "Absent · ") + label(child.value, lang))
    if n.key == "current_age_or_later":
        return label(n.key, lang) + " " + label(n.get("age"), lang)
    if n.key in ("NOT", "AND", "OR", "NOR", "limit", "trigger"):
        prefix = {"NOT": "非", "NOR": "均不满足"}.get(n.key, "") if zh else (
            "not " if n.key in ("NOT", "NOR") else "")
        sep = (" 或 " if zh else " or ") if n.key in ("OR", "NOR", "NOT") else (" 且 " if zh else " and ")
        return prefix + "(" + sep.join(condition(c, lang) for c in n.children) + ")"
    name = label(n.key, lang)
    if n.children:
        return name + " (" + (" · ".join(condition(c, lang) for c in n.children)) + ")"
    if n.value == "yes" and n.op == "=":
        return name
    if n.key in ("has_variable", "has_global_variable"):
        return ("存在 " if zh else "Present · ") + label(n.value, lang)
    if n.key.startswith("var:sol_obs_outcome_") and n.value in ("1", "-1"):
        result = ("痴迷" if zh else "Obsession") if n.value == "1" else ("排斥" if zh else "Rejection")
        return f"{name} {n.op} {result}"
    if n.key == "sol_obs_incumbent" and n.value in ("1", "2"):
        return f"{name} {n.op} " + label("coffee" if n.value == "1" else "tea", lang)
    if (("_share_" in n.key or "_market_fulfillment_" in n.key)
            and re.fullmatch(r"\d*\.?\d+", n.value)):
        return f"{name} {n.op} {float(n.value)*100:g}%"
    return f"{name} {n.op} {label(n.value, lang)}".strip()


def bilingual(fn):
    return {lang: fn(lang) for lang in LANG}


def ai_data(n):
    if not n.raw:
        return None
    factors = []
    for c in n.children:
        if c.key in ("value", "base", "factor"):
            continue
        ops = [a for a in c.children if a.key in ("add", "subtract", "factor", "multiply", "divide", "value")]
        factors.append(dict(operations=[a.raw for a in ops] or [c.raw],
                            condition="\n".join(a.raw for a in c.children if a not in ops)))
    return dict(kind=n.key, raw=n.raw, base=n.get("value") or n.get("base") or n.get("factor") or n.value,
                factors=factors)


FOLDERS = dict(building="building_types", law="laws", advance="advances", policy="laws",
               estate_privilege="estate_privileges", government_reform="government_reforms",
               cabinet_action="cabinet_actions", parliament_issue="parliament_issues",
               modifier="static_modifiers", demand="goods_demand")


def reference(n):
    key = n.key
    kind = ""
    if key.startswith(("add_", "remove_")) and key.endswith("_modifier"):
        kind = "modifier"
    elif key.startswith("unlock_") and key.endswith("_effect"):
        kind = key[7:-7]
    elif key in ("grant_estate_privilege", "revoke_estate_privilege", "lock_estate_privilege_effect"):
        kind = "estate_privilege"
    elif key in ("add_policy", "add_temporary_demand"):
        kind = "policy" if key == "add_policy" else "demand"
    if kind:
        target = n.get("type") or n.get("modifier") or n.get("name") or n.get("policy") or n.value
        return kind, target.split(":")[-1]


class Exporter:
    def __init__(self):
        self.loc = {lang: dict(localizations(MOD, lang)) for lang in LANG}
        self.vanilla_loc = {}
        self.helpers = {}
        for path in common(MOD, "scripted_effects"):
            body = read(path)
            if THEME.search(body):
                self.helpers.update(definitions(path, body))
        self.objects = {}
        self.scripts = {}
        self.issues = set()
        self.lookup = {}
        self.values = {}
        for folder in (BASE / "main_menu/common/script_values", MOD / "main_menu/common/script_values",
                       MOD / "in_game/common/script_values"):
            for path in sorted(folder.rglob("*.txt")):
                self.values.update(re.findall(r"(?m)^\s*(\w+)\s*=\s*([-+]?\d*\.?\d+)\s*(?:#.*)?$", read(path)))

    def localized(self, key, required=True):
        if not key:
            return None
        result = {"key": key}
        for lang, table in self.loc.items():
            if key not in table and not THEME.search(key):
                if lang not in self.vanilla_loc:
                    self.vanilla_loc[lang] = dict(localizations(BASE, lang))
                if key in self.vanilla_loc[lang]:
                    table = self.vanilla_loc[lang]
            raw = table.get(key, "")
            if required and not raw:
                self.issues.add(f"Missing {lang}: {key}")

            def resolve(s, seen):
                def sub(m):
                    k = m.group(1)
                    return resolve(table[k], seen | {k}) if k in table and k not in seen else m[0]
                return re.sub(r"\$([\w.]+)\$", sub, s)

            result["raw_" + lang] = raw
            result[lang] = resolve(raw, {key}).replace(r'\"', '"')
        return result

    def lookup_definition(self, folder, key):
        cache_key = (folder, key)
        if cache_key not in self.lookup:
            for root in (MOD, BASE):
                for path in common(root, folder):
                    body = read(path)
                    if key not in body:
                        continue
                    for name, pair in definitions(path, body):
                        self.lookup.setdefault((folder, name), pair)
                        if folder == "laws":
                            for sub, _ in pair[1].walk():
                                if sub.children:
                                    self.lookup.setdefault((folder, sub.key), (path, sub))
                    if cache_key in self.lookup:
                        return self.lookup[cache_key]
            self.lookup[cache_key] = None
        return self.lookup[cache_key]

    def register(self, kind, key):
        if key in self.objects:
            return
        pair = self.lookup_definition(FOLDERS.get(kind, kind + "s"), key)
        if not pair:
            self.issues.add(f"Missing {kind}: {key}")
            return
        path, node = pair
        loc_key = "STATIC_MODIFIER_NAME_" + key if kind == "modifier" else key
        stats = []
        for c in node.children:
            if kind in ("modifier", "demand"):
                if c.key not in ("game_data", "hidden", "category", "icon"):
                    stats.append(c.raw)
            elif ("modifier" in c.key or c.key.startswith("on_") or c.key in
                  ("unique_production_methods", "effect", "years", "months", "estate", "ability", "chance")):
                stats.append(c.raw)
        constants = {c.value: self.values[c.value] for c, _ in node.walk() if c.value in self.values}
        entry = dict(kind=kind, name=self.localized(loc_key), stats=stats, constants=constants, raw=node.raw,
                     linked=[], **location(path, node))
        self.objects[key] = entry
        for c in node.children:
            if c.key.startswith("on_") or c.key == "effect":
                entry["linked"].append(dict(phase=c.key, effects=self.effects(c)))

    def helper_info(self, name):
        if name in self.scripts:
            return self.scripts[name]
        pair = self.helpers.get(name)
        if not pair and name in ("parliament_debate_failed_effect", "change_gold_effect"):
            pair = self.lookup_definition("scripted_effects", name)
        if not pair:
            return None
        path, node = pair
        info = dict(raw=node.raw, calls=[], refs=[], variables=[], **location(path, node))
        self.scripts[name] = info
        for c, ancestors in node.walk():
            if any(p.key in ("limit", "trigger") for p in ancestors):
                continue
            guards = [p.first("limit").raw for p in ancestors if p.first("limit").raw]
            if c.key in self.helpers and c.op == "=" and c.key != name:
                info["calls"].append(dict(key=c.key, guards=guards))
                self.helper_info(c.key)
            if ref := reference(c):
                self.register(*ref)
                info["refs"].append(dict(action=c.key, key=ref[1], duration=duration(c), guards=guards))
            if c.key in ("set_variable", "remove_variable", "change_variable"):
                info["variables"].append(dict(action=c.key, name=c.get("name") or c.value,
                                              raw=c.raw, guards=guards))
        return info

    def related(self, key, seen, inherited=()):
        if key in seen:
            return
        seen.add(key)
        info = self.helper_info(key)
        if info:
            yield key, info, inherited
            for other in info["calls"]:
                yield from self.related(other["key"], seen, inherited + tuple(other["guards"]))

    def effect(self, n, context):
        k = n.key
        value = n.get("value") or n.get("scale") or n.value
        amount = self.values.get(value, value)
        target = n.get("type").split(":")[-1]
        args = n.get("name") or n.get("target") or target
        refs, scripts, following = [], [], []
        if ref := reference(n):
            self.register(*ref)
            refs.append(dict(action=k, key=ref[1], duration=duration(n), guards=[]))
        if k.startswith("trigger_event"):
            following.append(n.get("id") or n.value)
        for script, info, inherited in self.related(k, set()):
            scripts.append(script)
            refs.extend(dict(r, via=script, guards=[*inherited, *r["guards"]]) for r in info["refs"])
            if script in self.helpers:
                following.extend(c.get("id") or c.value for c, _ in self.helpers[script][1].walk()
                                 if c.key.startswith("trigger_event"))
        negative = amount.startswith("-")
        keys = [k + "_tt" + ("_neg" if negative else ""),
                k.upper() + "_GLOBAL" + ("_NEG" if negative else "")]
        tooltip = next((self.localized(t) for t in keys if t in self.loc["en"]), None)

        def summary(lang):
            zh = lang == "zh"
            if tooltip:
                return re.sub(r"\$VALUE(?:\|[^$]+)?\$", amount.lstrip("-"), tooltip[lang])
            if k.endswith("_trade_pivot"):
                return ("贸易重心转向" if zh else "Shift trade to ") + label(k.split("_")[2], lang)
            if k == "parliament_debate_failed_effect" and scripts:
                body = self.lookup_definition("scripted_effects", k)[1]
                return " · ".join(label(c.key, lang) + " " + self.values.get(c.value, c.value)
                                  for c in body.children)
            if k.startswith("sol_obs_switch_policy_ignore_"):
                return ("改为不干预" if zh else "Ignore ") + label(k.split("_")[-1], lang)
            if k.startswith("unlock_"):
                return "解锁" if zh else "Unlock"
            if k.endswith("_modifier"):
                return ("移除修正" if k.startswith("remove") else "添加修正") if zh else label(k, lang)
            if k == "event_illustration_estate_effect":
                return label(k, lang) + " · " + " / ".join(dict.fromkeys(
                    label(c.value.split(":")[-1], lang) for c in n.children))
            if k == "add_casus_belli":
                return ("获得贸易冲突宣战理由" if zh else "Trade conflict casus belli") + " → " + args
            if k in ("set_variable", "remove_variable", "change_variable"):
                return label(k, lang) + " " + (args or n.value) + (
                    " = " + (n.get("value") or n.get("add")) if args else "")
            if refs or following:
                return label(k, lang)
            title = label(k, lang)
            if k == "change_gold_effect" and not zh:
                title = "Gold scale"
            if k in ("change_societal_value", "add_estate_satisfaction"):
                title += " · " + label(target, lang)
            if amount and re.fullmatch(r"\d*\.?\d+", amount):
                return title + " +" + amount
            return title + " " + (amount or n.raw)

        return dict(action=k, raw=n.raw, value=value, amount=amount, target=target,
                    summary=bilingual(summary), context=context, duration=duration(n), refs=refs,
                    scripts=scripts, follow_up=following, tooltip=tooltip)

    def effects(self, parent, context=()):
        result = []
        for c in parent.children:
            if c.key in ("name", "trigger", "ai_chance", "ai_will_select", "historical_option",
                         "fallback", "exclusive", "limit", "custom_tooltip", "text"):
                continue
            if c.key in ("if", "else", "else_if", "hidden_effect", "random_country",
                         "random_owned_location", "market", "capital") or c.key.startswith(("scope:", "c:")):
                def describe(lang):
                    guard = c.first("limit")
                    return label(c.key, lang) + (" " + condition(guard, lang) if guard.raw else "")
                result.extend(self.effects(c, context + (bilingual(describe),)))
            else:
                result.append(self.effect(c, context))
        return result

    def option(self, n):
        ai = n.first("ai_chance") if n.first("ai_chance").raw else n.first("ai_will_select")
        tips = [self.localized(c.value or c.get("text")) for c, _ in n.walk() if c.key == "custom_tooltip"]
        return dict(raw=n.raw, name=self.localized(n.get("name")), trigger=n.first("trigger").raw,
                    custom_tooltips=tips, ai=ai_data(ai), effects=self.effects(n),
                    **{flag: n.get(flag) == "yes" for flag in ("historical_option", "fallback", "exclusive")})

    def event(self, path, ns, n, sources):
        dhe = n.first("dynamic_historical_event")
        category = ("historical_dhe" if dhe.raw or "historical" in path.stem.lower() else
                    "legacy" if "legacy" in (path.stem + ns).lower() else
                    "generic" if "generic" in path.stem.lower() or ns.endswith("_gen") else "situation_core")
        goods = sorted(g for g in GOODS if re.search(rf"(?<![a-z]){g}(?![a-z])", n.raw.lower()))
        descriptions = []
        for c in n.children:
            if c.key in ("desc", "triggered_desc"):
                if c.value:
                    descriptions.append(dict(text=self.localized(c.value), condition=""))
                for item, parents in c.walk((c,)):
                    if item.key in ("desc", "text", "description") and item.value:
                        descriptions.append(dict(text=self.localized(item.value), condition="\n".join(
                            p.first("trigger").raw for p in parents if p.first("trigger").raw)))
        if not sources:
            self.issues.add("No firing source: " + n.key)
        return dict(id=n.key, namespace=ns, category=category, game_category=n.get("category"),
                    commodity=goods[0] if len(goods) == 1 else "shared", goods=goods,
                    title=self.localized(n.get("title")), desc=descriptions,
                    historical_info=self.localized(n.get("historical_info")),
                    type=n.get("type"), outcome=n.get("outcome"), image=n.get("image"),
                    illustration=n.first("illustration").raw or n.first("illustration_tags").raw,
                    dynamic_historical_event=({"tags": [x.value for x in dhe.all("tag")],
                                               **{k: dhe.get(k) for k in ("from", "to", "monthly_chance")}}
                                              if dhe.raw else None),
                    firing_sources=sources, raw=n.raw, options=[self.option(c) for c in n.all("option")],
                    conditions=[bilingual(lambda lang: condition(c, lang)) for c in n.first("trigger").children],
                    immediate_effects=self.effects(n.first("immediate")), after_effects=self.effects(n.first("after")),
                    **{k: n.first(k).raw for k in ("trigger", "immediate", "after", "weight_multiplier")},
                    **{k: n.get(k) == "yes" for k in ("hidden", "fire_only_once", "orphan", "minor", "major")},
                    **location(path, n))

    def build(self):
        nodes = list(event_nodes())
        sources = firing_sources(nodes, self.helpers)
        events = [self.event(p, ns, n, sources[n.key]) for p, ns, n in nodes]
        order = ["historical_dhe", "generic", "legacy", "situation_core"]
        events.sort(key=lambda e: order.index(e["category"]))
        concepts = {key.removeprefix("game_concept_"): self.localized(key) for key in self.loc["en"]
                    if key.startswith("game_concept_sol_obs_") and not key.endswith("_desc")}
        return dict(events=events, definitions=self.objects, scripts=self.scripts,
                    concepts=concepts, issues=sorted(self.issues))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check the catalogue without writing")
    args = parser.parse_args()
    data = Exporter().build()
    events = data["events"]
    output = DIST / "data.js"
    content = PREFIX + json.dumps(data, ensure_ascii=False, indent=2) + ";\n"
    if not output.is_file() or output.read_text(encoding="utf-8") != content:
        if args.check:
            sys.exit(f"Out of date: {output}")
        DIST.mkdir(parents=True, exist_ok=True)
        output.write_text(content, encoding="utf-8", newline="\n")
    print(len(events), "events,", sum(len(e["options"]) for e in events), "options")
    for field in ("category", "commodity"):
        print(field, dict(Counter(e[field] for e in events)))
    print("Definitions", dict(Counter(d["kind"] for d in data["definitions"].values())))
    print("Issues", data["issues"])


if __name__ == "__main__":
    main()
