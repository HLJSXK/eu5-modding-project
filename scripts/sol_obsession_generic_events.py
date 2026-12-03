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


def market_surge_key(good):
    return f"sol_obs_{good}_market_surge"


def market_surge_demand(good):
    return block(market_surge_key(good), f"{good} = 10", "hidden = yes", "category = special_demands")


def templates(good):
    hot = f"sol_obs_display_hot20_share_{good}"
    producing = inline("any_owned_location", f"raw_material = goods:{good}")
    heat = invoke(f"pulse_capital_{good}", inline_args(value=12))
    stance_up = invoke(f"change_stance_{good}", inline_args(value=15))
    stance_down = invoke(f"change_stance_{good}", inline_args(value=-15))
    ignore = invoke(f"switch_policy_ignore_{good}")
    gold_up = inline("change_gold_effect", "scale = 2")
    gold_down = inline("change_gold_effect", "scale = -2")
    power_down = "add_government_power = government_power_extreme_penalty"
    burghers_down = satisfaction("burghers", "penalty")
    clergy_down = satisfaction("clergy", "penalty")

    return (
        Event(("New Cargo at the Wharves", "商港新风"),
            ("Word of a fresh shipment of {good} has reached the capital. The merchants at the wharves "
             "are offering samples to persuade city shopkeepers to take their first orders.",
             "一批新到港的{good}引得首都商贩纷纷打听。码头上的商人备了样货，正招揽城里的铺户订下第一批货。"),
            "burghers", ("has_ports = yes", f"{hot} < 0.45",
                        "capital ?= { is_land = yes has_owner = yes }"),
            (Option(("Let the capital sample the cargo", "让京城尝个新鲜"), (heat,)),)),
        Event(("Courtly Novelty", "宫廷新宠"),
            ("The steward has proposed serving {good} at the next court banquet. The younger courtiers "
             "are eager to set the fashion, while senior nobles insist that the old forms be observed.",
             "掌宴官提议在下次宫宴上奉上{good}。年轻侍臣争相赶这阵时兴，几位老臣却坚持一切照旧例行事。"),
            "nobles", (f"{hot} < 0.45",),
            (Option(("Serve it at court", "引入宫廷宴饮"), (stance_up,)),
             Option(("Uphold the old courtly forms", "恪守祖宗礼法"),
                    ("add_government_power = government_power_extreme_bonus", satisfaction("nobles", "penalty"))))),
        Event(("The Physicians' Dispute", "医者的争论"),
            ("Physicians have published rival tracts on {good}. One commends its power to sharpen the wits. "
             "The other lays sleeplessness and unruly passions at its door.",
             "医者各自刊文，争论{good}的利弊。一派称它能提神益智，另一派却将失眠与心神不宁都归咎于此。"),
            "clergy", (f"{hot} < 0.50",),
            (Option(("Credit its benefits to mind and body", "采信益神养生之说"), (stance_up,)),
             Option(("Heed the warnings about its harms", "采信损身乱性之说"), (stance_down,)))),
        Event(("Drain of Coin", "银货外流"),
            ("With no local source of {good}, dealers send more coin abroad with each order. "
             "The treasury has noticed the outflow, and merchants warn that a levy would fall on their shops.",
             "本国不产{good}，商贩每进一批货，便要多送一笔银钱出境。司库已留意到银钱外流，商人则说一旦加税，吃亏的还是自家铺户。"),
            "burghers", (f"{hot} >= 0.25", inline("NOT", producing)),
            (Option(("Levy a duty on the fashionable trade", "开征风尚厘金"), (gold_up, burghers_down)),
             Option(("Urge households to spare their coin", "倡导节用惜银"), (stance_down,)),
             Option(("Let trade flow freely", "顺应自由通商"), (satisfaction("burghers", "bonus"), gold_down)))),
        Event(("Shortage in the Market", "市面奇缺"),
            ("The stalls have nearly run out of {good}, and the last of the stock fetches a steep price. "
             "Householders petition for relief while magistrates debate what to do about the new habit.",
             "市集上的{good}几近售罄，剩下的丁点存货也被抬到了高价。百姓上书求助，地方官正为如何处置这股新风争执不下。"),
            "peasants", (f"sol_obs_display_market_demand_{good} > 0",
                         f"sol_obs_display_market_fulfillment_{good} < 0.45", f"{hot} >= 0.15"),
            (Option(("Buy supplies for the public market", "官府采买稳市"), (gold_down,)),
             Option(("Use the shortage to preach abstinence", "借缺货劝民戒绝"),
                    (stance_down, satisfaction("peasants", "penalty")))), seen_years=15),
        Event(("Planters' Windfall", "产区畅销"),
            ("Foreign factors are bidding against one another for our {good} harvest. "
             "Growers expect handsome returns, and local dealers are asking for a share of the crop.",
             "外商争相出价，抢订本地新收的{good}。种植户眼看就能大赚一笔，本地商贩也来求留些货在国内发卖。"),
            "burghers", (producing, f"has_global_variable = sol_obs_world_hot_countries_{good}",
                         f"global_var:sol_obs_world_hot_countries_{good} >= 3"),
            (Option(("Take a share of the proceeds in tax", "坐收产区税利"), (gold_up, burghers_down)),
             Option(("Encourage sales at home", "顺势引导内销"), (stance_up,)))),
        Event(("Rise of the {venues}", "新式馆肆"),
            ("New {venues} have opened near the market. Patrons gather to enjoy {good}, hear travelers' tales, "
             "settle bargains, and argue about the latest news. The magistrates have taken notice.",
             "市集附近新开了几家{venues}。客人相约来享用{good}，一坐便是半晌，听行旅说见闻，谈买卖，也议论新近的时事。地方官已经留意到了。"),
            "burghers", (f"{hot} >= 0.20",),
            (Option(("Let the gathering places flourish", "听任馆肆流行"), (stance_up,)),
             Option(("Raise revenue through licenses", "发照纳课增收"), (gold_up, power_down)),
             Option(("Break up the gatherings", "整肃聚众清谈"), ("add_stability = stability_mild_bonus", burghers_down)))),
        Event(("Moralists' Outcry", "卫道士的抨击"),
            ("Preachers denounce the vogue for {good} as a waste of time and money. The town guilds "
             "defend a respectable trade and ask that their livelihoods be heard from the pulpit, too.",
             "讲坛上有人斥责追捧{good}劳神费财。城中行会出面辩称这也是正经生意，请布道者也体谅以此为生的人。"),
            "clergy", (f"{hot} >= 0.30",),
            (Option(("Side with the moralists", "附和卫道士"), (satisfaction("clergy", "bonus"), burghers_down)),
             Option(("Defend the town's new fashion", "为市民新风辩护"), (satisfaction("burghers", "bonus"), clergy_down)),
             Option(("Use the outcry to curb the fashion", "顺势压制新风"), (stance_down,)))),
        Event(("Smugglers Under Restriction", "严管下的暗市走私"),
            ("Since the restrictions took effect, {good} has passed from back door to back door. "
             "Inspectors know which dealers keep a hidden stock, and some have begun charging for their silence.",
             "严管令施行后，{good}便成了暗地里交割的货物。巡查的差役知道哪些铺子藏了货，有人已开始收钱替商贩遮掩。"),
            "burghers", (f"sol_obs_display_policy_{good} = -1", f"{hot} >= 0.15"),
            (Option(("Take the occasion to lift restrictions", "顺势撤销严管"), (ignore, power_down)),
             Option(("Enforce the restrictions to the letter", "维持严管高压"), (stance_down, "add_stability = stability_mild_penalty")),
             Option(("Tacitly allow the inspectors' fees", "默许官吏收规费"), (gold_up, "add_prestige = prestige_mild_penalty"))),
            seen_years=15),
        Event(("Everyday Verse and Fashion", "市井风雅"),
            ("Street printers sell couplets in praise of {good}, and a new song about it has traveled "
             "from market stalls to private parlors. The clergy complain of verses too worldly for decent society.",
             "街头卖起了咏{good}的诗帖，唱它的小曲也从市集传进了寻常人家。教士嫌这些唱词太过世俗，早已颇有微词。"),
            "burghers", (f"sol_obs_display_hot45_share_{good} >= 0.20",),
            (Option(("Let the verses circulate", "风雅流布市井"), ("add_prestige = prestige_mild_bonus", clergy_down)),)),
        Event(("Merchants Place Bulk Orders", "商户集中采买"),
            ("Shopkeepers and tavern owners in [target_market.GetName] are pooling their orders for {good}. "
             "With customers asking for it daily, wholesalers are arranging regular shipments.",
             "[target_market.GetName]的铺户和酒馆掌柜正联手订购{good}。客人天天来问，批发商已着手安排定期进货。"),
            "burghers", (inline("any_owned_location", "is_market_center = yes"),),
            (Option(("Let the orders go through", "准其照单采买"), (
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
                good=name if chinese else name.lower(), venues=venues if chinese else venues.lower())
            for letter, option in zip("abc", event.options):
                strings[f"{key}.{letter}"] = option.label[chinese]
        strings[market_surge_key(good)] = f"{name}风尚集中采买" if chinese else f"{name} Fashion Bulk Demand"
    return "\n".join([f"l_{language}:", *(f' {key}: "{value}"' for key, value in strings.items())])
