"""Round 1 Fashion event templates for the native situation generator."""

from dataclasses import dataclass
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from gen_sol_obsession_trial import block, inline, inline_args, invoke, unresolved, when


NAMESPACE = "sol_obs_gen"
GOOD_OFFSETS = {"coffee": 0, "tea": 100, "tobacco": 200}
MARKET_SURGE_YEARS = 10
VENUES = {
    "coffee": ("Coffeehouses", "咖啡馆"),
    "tea": ("Teahouses", "茶馆"),
    "tobacco": ("Smoking Parlors", "烟馆"),
}


@dataclass(frozen=True)
class Option:
    label: tuple[str, str]
    effects: tuple[str, ...]


@dataclass(frozen=True)
class Event:
    title: tuple[str, str]
    description: tuple[str, str]
    estate: str
    conditions: tuple[str, ...]
    options: tuple[Option, ...]
    seen_years: int | None = None
    immediate: tuple[str, ...] = ()


def event_id(good, number):
    return f"{NAMESPACE}.{GOOD_OFFSETS[good] + number}"


def cooldown_absent(good):
    return inline("NOT", f"has_variable = sol_obs_ev_cd_{good}")


def monthly_dispatch(good):
    return block("every_country",
        block("limit", "is_human = yes", invoke(f"country_visible_{good}"), unresolved(good),
              cooldown_absent(good)),
        block("random_list", "260 = { }", *(
            inline("10", inline("trigger_event_non_silently", f"id = {event_id(good, n)} days = 1"))
            for n in range(1, len(templates(good)) + 1)
        )))


def satisfaction(estate, direction):
    return inline("add_estate_satisfaction",
                  f"type = estate_type:{estate}_estate value = estate_satisfaction_mild_{direction}")


def change_societal_value(axis, size, direction):
    return inline("change_societal_value",
                  f"type = {axis} value = societal_value_{size}_move_to_{direction}")


def market_surge_key(good):
    return f"sol_obs_{good}_market_surge"


def market_surge_demand(good):
    return block(market_surge_key(good), f"{good} = 10", "hidden = yes", "category = special_demands")


def templates(good):
    hot = f"sol_obs_display_hot20_share_{good}"
    producing = inline("any_owned_location", f"raw_material ?= goods:{good}")
    heat = invoke(f"pulse_capital_{good}", inline_args(value=12))
    stance_up = invoke(f"change_stance_{good}", inline_args(value=15))
    stance_down = invoke(f"change_stance_{good}", inline_args(value=-15))
    ignore = invoke(f"switch_policy_ignore_{good}")
    gold_up = inline("change_gold_effect", "scale = 2")
    gold_down = inline("change_gold_effect", "scale = -2")
    power_down = "add_government_power = government_power_extreme_penalty"
    burghers_down = satisfaction("burghers", "penalty")
    clergy_down = satisfaction("clergy", "penalty")
    innovative = change_societal_value("traditionalist_vs_innovative", "minor", "right")
    traditionalist = change_societal_value("traditionalist_vs_innovative", "minor", "left")
    reformation = "current_age_or_later = { age = age_4_reformation }"

    if good == "tobacco":
        court_description = (
            "Several younger courtiers have taken up {good} at court gatherings and proposed offering it to guests. "
            "Senior nobles, however, insist that court etiquette should not be spoiled by such a novelty.",
            "一些年轻朝臣开始在宫廷聚会中流行起{good}，并提议在招待宾客时也备上一些。"
            "但几位年长的贵族坚持认为，宫廷礼仪不该被这种新玩意破坏。",
        )
    else:
        court_description = (
            "The court steward has proposed serving {good} at the next royal banquet. Younger courtiers are eager "
            "to try the new fashion, while several senior nobles insist that court etiquette should not be changed on a whim.",
            "宫廷总管提议在下一次宫廷宴会上供应{good}。年轻的朝臣们对这种新潮流跃跃欲试，"
            "但几位年长的贵族坚持认为，宫廷礼仪不该轻易改动。",
        )

    return (
        Event(("New Cargo at the Wharves", "港口的新货物"),
            ("A fresh shipment of {good} at the docks has quickly caught the eye of merchants in the capital. "
             "Traders at the wharves are handing out samples to local shopkeepers, hoping to secure their first regular orders.",
             "一批新运抵港口的{good}很快引起了首都商人的注意。码头上的贸易商正在向城里的店主分发样品，试图促成第一批正式订单。"),
            "burghers", ("has_ports = yes", f"{hot} < 0.45",
                        "capital ?= { is_land = yes has_owner = yes }"),
            (Option(("Let us see what the city makes of it.", "那就看看大家喜不喜欢吧。"), (heat,)),)),
        Event(("A Novelty at Court", "宫廷的新时尚"),
            court_description,
            "nobles", (f"{hot} < 0.45",),
            (Option(("Introduce it at court.", "在宫廷中引入这种新风尚。"), (stance_up, innovative)),
             Option(("The court has its own traditions.", "宫廷有宫廷的规矩，别搞这些花样。"),
                    ("add_government_power = government_power_extreme_bonus", satisfaction("nobles", "penalty"),
                     traditionalist)))),
        Event(("The Physicians' Debate", "医生的争论"),
            ("Physicians across the country have published conflicting opinions on {good}. One camp claims it sharpens "
             "the mind and aids the constitution, while the other warns that regular use causes sleeplessness and nervous agitation.",
             "最近，国内的医生围绕{good}发表了针锋相对的看法。一派认为它有助于提神醒脑、调理身体，"
             "另一派则警告称，长期使用会导致失眠和精神亢奋。"),
            "clergy", (f"{hot} < 0.50",),
            (Option(("Sounds promising—surely better than drinking all day.", "听起来不错，反正总比整天喝酒强。"), (stance_up,)),
             Option(("Better heed the warnings for everyone's health.", "为了健康着想，还是听从警告吧。"), (stance_down,)))),
        Event(("Outflow of Coin", "资金外流"),
            ("Because our country produces no {good} of its own, every imported shipment sends silver abroad. "
             "Treasury officials have noted this growing drain, while merchants warn that new tariffs would only hurt domestic commerce.",
             "由于我国本地并不出产{good}，商人每进口一批货物，就会有大量白银流向国外。"
             "财政部门已经注意到这笔持续扩大的开支，但商人们警告称，加征关税只会打击本国的商业。"),
            "burghers", (f"{hot} >= 0.25", inline("NOT", producing)),
            (Option(("Tax the imports.", "对这种进口商品加征关税。"), (
                 gold_up, burghers_down,
                 when(reformation, change_societal_value("mercantilism_vs_free_trade", "minor", "left")),
                 block("else", change_societal_value("capital_economy_vs_traditional_economy", "minor", "right")),
             )),
             Option(("Encourage people to spend less on it.", "鼓励民众减少在这方面的开销。"), (stance_down,)),
             Option(("Leave trade alone.", "别去干扰自由贸易。"), (
                 satisfaction("burghers", "bonus"), gold_down,
                 when(reformation, change_societal_value("mercantilism_vs_free_trade", "minor", "right")),
                 block("else", change_societal_value("capital_economy_vs_traditional_economy", "minor", "left")),
             )))),
        Event(("Shortage in the Market", "市场短缺"),
            ("{good_cap} has nearly sold out across local markets, pushing the price of the remaining stock sharply higher. "
             "Ordinary buyers are complaining, and local officials are debating whether the state should step in.",
             "近来市场上的{good}几乎售罄，仅存的一点货源也被炒到了高价。许多民众对此抱怨连连，地方官员正在商议是否应该出面干预。"),
            "peasants", (f"sol_obs_display_market_demand_{good} > 0",
                         f"sol_obs_display_market_fulfillment_{good} < 0.45", f"{hot} >= 0.15"),
            (Option(("Fund emergency purchases to steady the market.", "由国库出资采购，稳住市场供应。"), (gold_down,)),
             Option(("If it is out of stock, perhaps they can do without.", "既然买不到，正好趁机戒了吧。"),
                    (stance_down, satisfaction("peasants", "penalty")))), seen_years=15),
        Event(("Boom in the Producing Regions", "产区的抢购潮"),
            ("Driven by rising foreign demand, outside merchants are bidding up our {good} harvest. "
             "Growers stand to make handsome profits, while local dealers ask the government to keep part of the supply for the domestic market.",
             "随着海外需求高涨，外国商人纷纷抬价抢购我国出产的{good}。种植户正迎来丰厚的利润，而本地商人则希望政府能留下一部分货源供应国内市场。"),
            "burghers", (producing, f"has_global_variable = sol_obs_world_hot_countries_{good}",
                         f"global_var:sol_obs_world_hot_countries_{good} >= 3"),
            (Option(("Take our share in taxes.", "趁机多收一笔税款。"), (gold_up, burghers_down)),
             Option(("Keep more of the supply for the home market.", "引导更多货源转向国内销售。"), (stance_up,)))),
        Event(("Rise of the {venues}", "兴起的{venues}"),
            ("Several new {venues} have opened near the market. Patrons gather there to enjoy {good}, trade news from abroad, "
             "settle business deals, and debate current affairs. Local magistrates have already taken notice.",
             "市场附近接连开出了几家{venues}。客人们聚在这里享用{good}，交流旅途见闻、谈生意，也经常高谈阔论各种时政消息。"
             "地方治安官已经注意到了这些新去处。"),
            "burghers", (f"{hot} >= 0.20",),
            (Option(("Let them be.", "随他们去吧。"), (stance_up, innovative)),
             Option(("Issue licenses and collect the fees.", "颁发营业许可，顺便收点费用。"), (gold_up, power_down)),
             Option(("Crack down on these noisy gatherings.", "把这些聚众闲聊的场所管起来。"),
                    ("add_stability = stability_mild_bonus", burghers_down, traditionalist)))),
        Event(("Moral Criticism", "道德批评"),
            ("Several preachers have publicly condemned the craze for {good} as a wasteful habit. "
             "Town guilds and merchants counter that it is an honest livelihood and ask critics not to meddle in their business.",
             "不少布道者公开抨击追捧{good}是浪费时间与金钱的陋习。城里的行会和商人则反驳称，这只是一门正当生意，要求批评者不要随意干涉市民的生计。"),
            "clergy", (f"{hot} >= 0.30",),
            (Option(("The preachers have a point.", "布道者说得有道理。"),
                    (satisfaction("clergy", "bonus"), burghers_down,
                     change_societal_value("spiritualist_vs_humanist", "minor", "left"))),
             Option(("It is an honest trade; leave them alone.", "这只是正当生意，没什么可指责的。"),
                    (satisfaction("burghers", "bonus"), clergy_down,
                     change_societal_value("spiritualist_vs_humanist", "minor", "right"))),
             Option(("Use the outcry to cool the craze.", "借这个机会给这股风潮降降温。"), (stance_down,)))),
        Event(("Smuggling Under Restrictions", "管制下的走私"),
            ("Since restrictions were put in place, the {good} trade has moved underground. Inspectors know well enough "
             "which shops hide contraband stock, and some have begun taking bribes to look the other way.",
             "自从实行管制措施以来，{good}的交易就转入了地下。负责巡查的官员其实很清楚哪些商铺藏有私货，"
             "其中一些人甚至开始收受贿赂，替商人打掩护。"),
            "burghers", (f"sol_obs_display_policy_{good} = -1", f"{hot} >= 0.15"),
            (Option(("If it cannot be enforced, lift the restrictions.", "既然管不住，干脆取消限制吧。"), (ignore, power_down)),
             Option(("Enforce the ban to the letter!", "严厉打击走私，绝不姑息！"), (stance_down, "add_stability = stability_mild_penalty")),
             Option(("As long as the treasury gets its cut, look the other way.", "只要国库也能分到一杯羹，就先睁一只眼闭一只眼吧。"),
                    (gold_up, "add_prestige = prestige_mild_penalty"))),
            seen_years=15),
        Event(("Popular Verses and Songs", "街头流传的歌谣"),
            ("Street printers are selling pamphlets praising {good}, and popular songs about it have spread from market stalls "
             "into ordinary homes. Some clergy complain that the verses are far too worldly.",
             "街头的印刷商开始售卖赞美{good}的小册子，关于它的流行歌谣也很快从集市传进了寻常家庭。"
             "不过，部分神职人员觉得这些内容过于世俗，对此颇为不满。"),
            "burghers", (f"sol_obs_display_hot45_share_{good} >= 0.20",),
            (Option(("Catchy enough—let them sing.", "挺有意思的，随他们唱去吧。"), ("add_prestige = prestige_mild_bonus", clergy_down)),)),
        Event(("Merchants Pool Their Orders", "商人联合进货"),
            ("Shopkeepers and tavern owners in [target_market.GetName] are pooling their orders for {good}. "
             "With customers asking for it every day, wholesalers are arranging regular shipments.",
             "[target_market.GetName]的店主和酒馆老板正在联合订购大批{good}。由于每天都有大批顾客上门询问，批发商已经开始安排长期稳定的进货渠道。"),
            "burghers", (inline("any_owned_location", "is_market_center = yes"),),
            (Option(("Very well—that will keep demand high.", "好吧，这会推高当地的需求。"), (
                when("exists = scope:target_market", block("scope:target_market",
                     block("add_temporary_demand", f"type = demand:{market_surge_key(good)}",
                           f"years = {MARKET_SURGE_YEARS}"))),
            )),),
            seen_years=MARKET_SURGE_YEARS,
            immediate=(block("random_owned_location", inline("limit", "is_market_center = yes exists = market"),
                             inline("market", "save_scope_as = target_market")),)),
    )


def events(good):
    for number, event in enumerate(templates(good), start=1):
        key = event_id(good, number)
        seen = f"sol_obs_seen_{good}_{number}"
        dedup = (inline("set_variable", f"name = {seen} value = yes years = {event.seen_years}")
                 if event.seen_years is not None else f"set_variable = {seen}")
        estate = f"estate_type:{event.estate}_estate"
        yield block(key, "type = country_event", "category = situation_event",
            f"title = {key}.title", f"desc = {key}.desc", "outcome = neutral",
            block("illustration_tags", "10 = regular", "10 = interior"),
            block("trigger", invoke(f"country_visible_{good}"), unresolved(good),
                  inline("NOT", f"has_variable = {seen}"), *event.conditions),
            block("immediate",
                  inline("event_illustration_estate_effect", f"foreground = {estate} background = {estate}"),
                  inline("set_variable", f"name = sol_obs_ev_cd_{good} value = yes months = 18"),
                  dedup, *event.immediate),
            *(block("option", f"name = {key}.{letter}", *option.effects)
              for letter, option in zip("abc", event.options)))


def localization(language, good_names):
    chinese = language == "simp_chinese"
    strings = {}
    for good, names in good_names.items():
        name = names[chinese]
        venues = VENUES[good][chinese]
        for number, event in enumerate(templates(good), start=1):
            key = event_id(good, number)
            strings[f"{key}.title"] = event.title[chinese].format(venues=venues)
            strings[f"{key}.desc"] = event.description[chinese].format(
                good=name if chinese else name.lower(), good_cap=name, venues=venues if chinese else venues.lower())
            for letter, option in zip("abc", event.options):
                strings[f"{key}.{letter}"] = option.label[chinese]
        strings[market_surge_key(good)] = f"{name}集中采购" if chinese else f"{name} Bulk Demand"
    return "\n".join([f"l_{language}:", *(f' {key}: "{value}"' for key, value in strings.items())])
