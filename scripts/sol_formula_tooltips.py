"""Read-only L2 explanations. Compiled strings and scalar projections only."""
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from sol_living_standard_source import ESTATES
from sol_substitution_tooltips import ROW_SIZE, _text, _visible

LABELS = {
    "FULL": ("100%", "100%"),
    "BASIS": ("计算依据", "Calculation"),
    "PAIR": ("可支配资金 / 固定篮子", "Funds / fixed basket"),
    "POWER": ("购买力倍数 (y)", "Purchasing power (y)"),
    "LOCAL_NOTE": ("汇总各有效阶层的预算，奢侈取余款。", "Budgets sum eligible estates. Luxury uses the remainder."),
    "COMMON_NOTE": ("劳工、农民、士兵按各自人口快照计价，奢侈取余款。",
                    "Basket costs use separate laborer, peasant and soldier counts. The remainder goes to luxury."),
    "NATION": ("全国生活水平", "National living standard"),
    "WEIGHTED": ("全国生活水平加权构成", "Population-weighted living standard"),
    "SHARE": ("人口占比", "Pop. share"),
    "POINTS": ("贡献点数", "Points"),
    "YOY": ("同比计算明细", "Year-on-year change"),
    "LAST": ("去年同月", "Same month last year"),
    "NOW": ("当前值", "Current value"),
    "CHANGE": ("同比增长", "Growth"),
    "FIRST": ("首年数据积累中，暂无去年同期样本。", "First year of data. No matching sample yet."),
    "BASE": ("去年同期基数非正，同比记为 0。", "Last year's base was zero or lower. Growth is recorded as zero."),
    "LOCAL": ("本地生活水平", "Local living standard"),
    "EQUATION": ("生活水平算式代入", "Living standard calculation"),
    "ANNUAL": ("月可用资金 × 12", "Monthly funds × 12"),
    "FUNDS": ("五阶层月可用资金合计", "Monthly funds, all estates"),
    "POP": ("本地人口（千）", "Population (thousands)"),
    "PERCENT": ("比例修正", "Percentage modifier"),
    "FLAT": ("固定修正", "Flat modifier"),
    "RESULT": ("计算结果", "Result"),
    "MATH": ("年化资金 ÷ 人口 × (1 + 比例修正) + 固定修正", "Annual funds per thousand × (1 + modifier) + flat bonus"),
    "SAVED": ("本地生活水平（月结）", "Monthly living standard"),
    "CURRENT": ("人口与修正按现值代入，乘数和结果最低为零。总值以月结存值为准。", "Current population and modifiers apply. The factor and result stop at zero. The local total uses the monthly record."),
    "SOURCE": ("已入账资金项", "Recorded income and deductions"),
    "TRADE": ("贸易分成", "Trade share"),
    "UPKEEP": ("建筑维护扣减", "Building upkeep"),
    "PRESSURE": ("国家储蓄压力乘数", "National savings multiplier"),
    "SAVINGS": ("全国储蓄 / 目标", "Savings / target"),
    "TAX": ("本地基础税后收入于月结即时扣算，不单独留存历史税单。", "Base income is calculated after tax each month. Individual tax bills are not stored."),
    "RANK": ("世界排名", "World rank"),
    "PERCENTILE": ("百分位", "Percentile"),
    "SINGLE": ("仅一国参评，百分位记为 0%。", "Only one country ranked. Its percentile is recorded as 0%."),
}


def localization(lang):
    return {"SOL_CALC_" + k: v[int(lang == "english")] for k, v in LABELS.items()}


def projections():
    """All denominators are guarded here, including when a hidden widget evaluates."""
    values = []
    for e in (*ESTATES, "all"):
        for metric, field in (("points", "sol_total"), ("share", "pop")):
            if e == "all" and metric == "share":
                continue
            key = f"sol_ls_{field}_{e}"
            values.append(f"""sol_calc_{metric}_{e} = {{
    value = 0
    if = {{
        limit = {{ has_variable = sol_ls_pop_all has_variable = {key} var:sol_ls_pop_all > 0 }}
        value = var:{key}
        divide = var:sol_ls_pop_all
    }}
}}""")
    for metric, pattern in (("funds", "local_sol_{}_liquid_display"),
                            ("trade", "local_sol_trade_income_{}"),
                            ("maintenance", "local_sol_{}_building_maintenance_display")):
        adds = "\n".join(f"    add = {pattern.format(e)}" for e in ESTATES)
        values.append(f"sol_calc_{metric}_all = {{\n    value = 0\n{adds}\n}}")
    return "\n".join(values) + "\n"


def hook(name):
    return (f'alwaystransparent = no tooltipwidget = {{ sol_calc_{name} = {{ '
            f'using = sol_formula_header_{name} }} }}')


def field(*cells, test="", gold=False):
    bg = ('blockoverride "field_background" { background = { using = tooltip_table_field_texture alpha = 0.55 } }'
          if gold else "")
    return f'''TooltipManualTableField = {{ spacing = 6 {_visible(test)}
 {ROW_SIZE}
 {bg}
 blockoverride "field_content" {{ {" ".join(cells)} }}
}}'''


def row(key, number, width=170, test=""):
    return field(_text(key if key.startswith("SOL_") else "SOL_CALC_" + key),
                 _text(number, width, "right"), test=test)


def weak(key, width=376, test=""):
    return f'''TooltipTextBlock = {{ {_visible(test)}
 blockoverride "tooltip_minimumsize" {{ minimumsize = {{ {width} -1 }} }}
 blockoverride "text" {{ max_width = {width} fontsize = 12 default_format = "#weak" text = "{key}" }}
}}'''


def table(title, rows, test=""):
    body = "\n".join(rows)
    heading = field(_text("SOL_CALC_" + title, color="color_yellow"), gold=True) if title else ""
    return f'''TooltipListBase = {{ {_visible(test)}
 TooltipListRowContent = {{ {heading}
 {body}
 }}
}}'''


def positive(expr):
    return f"GreaterThan_CFixedPoint({expr}, '(CFixedPoint)0')"


def budget(kind, pool, scope, tiers):
    def pp(k):
        return f"{scope}.ScriptValue('sol_pp_{pool}_{k}_display')"

    funds, basket, y, balance = map(pp, ("funds", "basket", "y", "balance"))
    valid = positive(basket)
    rows = [
        row("PAIR", f"[{funds}|2] / [{basket}|2]  ([Subtract_CFixedPoint({funds}, {basket})|+=2] @gold!)", 247),
        row("POWER", f"F / B = [{y}|3]×   (y − 1 = [{balance}|+=1%])", 241),
    ]
    note = ""
    if kind == "local" and pool == "total":
        note = "LOCAL_NOTE"
    elif kind == "local" and pool != "tribesmen":
        factors = [f"[Localize('SOL_SUBTIER_{label}')] ×[{scope}.GetVariable('sol_engel_factor_{pool}_{k}').GetValue|3]"
                   for k, label, *_ in tiers]
        # TooltipManualTableField is an hbox. Expanding text would favor longer labels.
        column_width = (398 - 2 * 6) // 3
        rows.append(field(*(_text(value, column_width, "center") for value in factors),
                          test=positive(f"{scope}.ScriptValue('sol_engel_ready_display')")))
        if pool == "commoners":
            note = "COMMON_NOTE"
    result = table("BASIS", rows, valid)
    if note:
        result += "\n" + weak("SOL_CALC_" + note, 396, valid)
    return result


def national():
    def var(k):
        return f"Player.MakeScope.GetVariable('sol_ls_{k}')"

    def calc(k):
        return f"[Player.MakeScope.ScriptValue('sol_calc_{k}')|{'1%' if k.startswith('share') else '3'}]"

    def columns(label, share, mean, points, test="", heading=False):
        color = "color_yellow" if heading else "high"
        return field(_text(label, color=color),
                     *(_text(s, w, "right", 13, color) for s, w in zip((share, mean, points), (76, 86, 76))),
                     test=test)

    rows = [columns("SOL_LSHUD4_COL_ESTATE", "SOL_CALC_SHARE", "SOL_LSHUD4_COL_SOL", "SOL_CALC_POINTS", heading=True)]
    for e in ESTATES:
        mean = var("sol_" + e)
        rows.append(columns("SOL_ESTATE_" + e.upper(), calc("share_" + e),
                            f"[{mean}.GetValue|2]", calc("points_" + e), mean + ".IsSet"))
        # A nonzero numerator with zero population contributes without an estate mean.
        rows.append(columns("SOL_ESTATE_" + e.upper(), calc("share_" + e), "—", calc("points_" + e),
                            f"And(Not({mean}.IsSet), {positive(var('sol_total_' + e) + '.GetValue')})"))
    rows.append(columns("SOL_LSHUD4_NATION", "SOL_CALC_FULL", f"[{var('sol')}.GetValue|2]", calc("points_all")))
    prev, now, yoy = map(var, ("sol_prev", "sol", "sol_yoy"))
    sample = f"And({prev}.IsSet, {yoy}.IsSet)"
    changes = [row("LAST", f"[{prev}.GetValue|3]", test=sample),
               row("NOW", f"[{now}.GetValue|3]"),
               row("CHANGE", f"[{now}.GetValue|3] / [{prev}.GetValue|3] − 1 = [{yoy}.GetValue|+=2%]",
                   268, f"And({sample}, {positive(prev + '.GetValue')})")]
    return "\n".join([table("WEIGHTED", rows), table("YOY", changes),
                      weak("SOL_CALC_FIRST", test=f"Not({sample})"),
                      weak("SOL_CALC_BASE", test=f"And({sample}, Not({positive(prev + '.GetValue')}))")])


def local(e):
    def sv(key):
        return f"Location.MakeScope.ScriptValue('{key}')"

    def owner(key):
        return f"Location.GetOwner.MakeScope.GetVariable('gls_{key}')"

    stored = "Location.MakeScope.GetVariable('sol_location_sol')"
    valid = stored + ".IsSet"
    if e == "total":
        trade = sv("sol_calc_trade_all")
        maintenance = sv("sol_calc_maintenance_all")
        rows = [row("FUNDS", f"[{sv('sol_calc_funds_all')}|2] @gold!"),
                row("POP", f"[{sv('local_sol_population_sum')}|3]"),
                row("SAVED", f"[{stored}.GetValue|2] @sol_living_standard!"),
                row("SOL_D_MIGRATE", f"[{sv('sol_detail_migration')}|+=3]"),
                row("SOL_D_GROWTH", f"[Multiply_CFixedPoint({sv('sol_detail_growth')}, '(CFixedPoint)0.001')|+=1%]")]
    else:
        trade = sv(f"local_sol_trade_income_{e}")
        maintenance = sv(f"local_sol_{e}_building_maintenance_display")
        pop = {"commoners": "commoner", "nobles": "noble"}.get(e, e)
        count = sv(f"local_{pop}_pop_display")
        valid = f"And3({valid}, Location.MakeScope.GetVariable('sol_location_{e}_liquid_funds').IsSet, {positive(count)})"
        funds = sv(f"local_sol_{e}_liquid_display")
        annual = f"Multiply_CFixedPoint({funds}, '(CFixedPoint)12')"
        rows = [row("ANNUAL", f"[{funds}|2] × 12 = [{annual}|2] @gold!", 218),
                row("POP", f"[Divide_CFixedPoint({count}, '(CFixedPoint)1000')|3]"),
                row("PERCENT", f"[{sv('sol_location_' + e + '_local_sol_percent_value')}|+=2%]"),
                row("FLAT", f"[{sv('sol_location_' + e + '_local_sol_modifier_value')}|+=3]"),
                field(_text("SOL_CALC_MATH", size=12, color="medium")),
                row("RESULT", f"[{sv('sol_detail_' + e + '_sol')}|3] @sol_living_standard!")]
    pressure = owner("savings_pressure_adjustment")
    actual, target = owner("total_savings"), owner("total_savings_target")
    sources = [row("TRADE", f"[{trade}|2] @gold!"),
               row("UPKEEP", f"[{maintenance}|2] @gold!"),
               row("PRESSURE", f"[Max_CFixedPoint('(CFixedPoint)0', Add_CFixedPoint('(CFixedPoint)1', {pressure}.GetValue))|3]×",
                   test=pressure + ".IsSet"),
               row("SAVINGS", f"[{actual}.GetValue|2] / [{target}.GetValue|2] @gold!", 221,
                   f"And({actual}.IsSet, {target}.IsSet)")]
    parts = [weak("SOL_L2_PENDING", test=f"Not({valid})"), table("EQUATION", rows, valid)]
    if e != "total":
        parts.append(weak("SOL_CALC_CURRENT", test=valid))
    return "\n".join([*parts, table("SOURCE", sources, valid), weak("SOL_CALC_TAX", test=valid)])


def ranking(scope, estate):
    suffix = "" if estate == "total" else "_" + estate
    rank = f"{scope}.MakeScope.GetVariable('sol_ls_rank{suffix}')"
    total = f"GetGlobalVariable('sol_ls_rank_count{suffix}')"
    pct = f"{scope}.MakeScope.GetVariable('sol_ls_percentile{suffix}')"
    ready = f"And3({rank}.IsSet, {total}.IsSet, {pct}.IsSet)"
    many = f"GreaterThan_CFixedPoint({total}.GetValue, '(CFixedPoint)1')"
    r, n = f"[{rank}.GetValue|0]", f"[{total}.GetValue|0]"
    rows = [row("RANK", f"{r} / {n}"),
            row("PERCENTILE", f"({n} − {r}) / ({n} − 1) = [{pct}.GetValue|2%]", 274, many)]
    return "\n".join([table("", rows, ready), weak("SOL_CALC_SINGLE", test=f"And({ready}, Not({many}))"),
                      weak("SOL_L2_PENDING", test=f"Not({ready})")])


def render():
    from sol_location_detail import formatted

    headers, types = [], []

    def add(name, title, caption, body, rank=False):
        art = ('great_powers/banner_rank' if rank else 'icons/sol/sol_living_standard')
        head = f'''blockoverride "title_icon" {{ icon = {{ size = {{ 36 36 }} texture = "gfx/interface/{art}.dds" texture_density = 2 }} }}
 blockoverride "title_text" {{ fontsize = 16 text = "SOL_CALC_{title}" }}
 blockoverride "concept_link" {{ raw_text = "{caption}" }}
 blockoverride "tooltip_title_size" {{ minimumsize = {{ 420 -1 }} }}'''
        headers.append(f'template sol_formula_header_{name} {{\n using = sol_l2_nested\n{head}\n}}')
        types.append(f'''type sol_calc_{name} = ContextualTooltipType {{
 {head}
 blockoverride "tooltip_content" {{
 {body}
 }}
}}''')

    add("nation", "NATION", "[Player.GetNameWithNoTooltip]", national())
    for e in ("total", *ESTATES):
        estate = "" if e == "total" else f" [Localize('SOL_ESTATE_{e.upper()}')]"
        add("local_" + e, "LOCAL", "[Location.GetNameWithNoTooltip]" + estate, local(e))
        for kind, country in (("hud", "Player"), ("map", "Scope.GetCountry")):
            add(f"{kind}_rank_{e}", "RANK", f"[{country}.GetNameWithNoTooltip]{estate}",
                ranking(country, e), True)
    return formatted("\n".join([*headers, "types SOLFormulaTooltips {", *types, "}"]))

