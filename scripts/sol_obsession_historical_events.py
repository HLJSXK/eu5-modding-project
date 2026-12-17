"""Generate the first batch of native Fashion DHEs and their unlocks."""

from dataclasses import dataclass
import json
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import sol_obsession_art as art
from gen_sol_obsession_trial import (
    STANCE_THRESHOLD, block, inline, invoke, obs, remove, remove_if_present, set_, stance_shift,
    unresolved, when,
)


NAMESPACE = "sol_obs_dhe"
COMMON = "in_game/common"
STEM = "SOL_obs_historical_events"
AGE_DISCOVERY = "current_age_or_later = { age = age_3_discovery }"
AGE_REFORMATION = "current_age_or_later = { age = age_4_reformation }"
AGE_ABSOLUTISM = "current_age_or_later = { age = age_5_absolutism }"
EUROPE = "capital ?= { continent = continent:europe }"
ASIA = "continent = continent:asia"
CHRISTIAN = "religion.group = religion_group:christian"
CATHOLIC = "religion = religion:catholic"
MONARCHY = "government_type = government_type:monarchy"
INDEPENDENT = "is_subject = no"
GOLD = "change_gold_effect = { scale = 6 }"
RUSSIAN_TAGS = "MOS RUS NOV"
TEA_FRONTIER = ("west_siberia_region", "east_siberia_region", "steppes_region", "mongolia_region")
TEA_HORSE_FRONTIER = ("mongolia_region", "tibet_region", "steppes_region")
CHINA = ("north_china_region", "east_china_region", "south_china_region", "west_china_region")
QING_PROCLAIMED = block("AND", "has_or_had_tag = MCH", "dynamic_historical_event_fired = flavor_mch.17")
DISCOVERIES = {
    "discover_mocha_route": ("north_yemen_area", "south_yemen_area", "red_sea_area", "arabian_area"),
    "discover_tea_road": ("irkutsk_area", "upper_selenga_area", "lower_selenga_area"),
    "discover_virginia_interior": ("west_virginia_area", "westsylvania_area", "kentucky_area", "ohio_area"),
}
BAN_PRIVILEGE = "estate_privilege:sol_obs_orthodox_tobacco_ban"
HAS_BAN_PRIVILEGE = f"has_estate_privilege = {BAN_PRIVILEGE}"
BAN_FLAG = "has_variable = sol_obs_rus_tobacco_banned"
RESTRICTED_TOBACCO = "var:sol_obs_policy_tobacco ?= -1"
REJECTED_TOBACCO = "var:sol_obs_outcome_tobacco ?= -1"


@dataclass(frozen=True)
class Option:
    label: tuple[str, str]
    effects: tuple[str, str]
    trigger: str = ""


@dataclass(frozen=True)
class Event:
    tags: str
    year: int
    good: str
    title: tuple[str, str]
    description: tuple[str, str]
    historical_info: tuple[str, str]
    trigger: tuple[str, ...]
    options: tuple[Option, ...]
    immediate: str = ""


def regions(keys):
    conditions = [f"region = region:{key}" for key in keys]
    return block("OR", *conditions) if len(conditions) > 1 else conditions[0]


def outcome(good, value):
    return f"var:sol_obs_outcome_{good} ?= {value}"


def visible(good):
    return invoke(f"country_visible_{good}")


def market_stock(good):
    return inline("OR", f"is_produced_in_market = goods:{good} is_traded_in_market = goods:{good}")


def unlock(kind, name):
    return inline(f"unlock_{kind}_effect", f"type = {obs(name)}")


def unlocked(kind, name):
    return inline(f"has_unlocked_{kind}_trigger", f"type = {obs(name)}")


def stance(good, amount):
    return invoke(f"change_stance_{good}", f"{{ value = {amount} }}")


def society(axis, direction):
    return inline("change_societal_value", f"type = {axis} value = societal_value_move_to_{direction}")


def satisfaction(estate, direction):
    return inline("add_estate_satisfaction",
                  f"type = estate_type:{estate}_estate value = estate_satisfaction_severe_{direction}")


def eligible_plantation_land(good, region_keys, *, protect_precious=False):
    excluded = [f"raw_material ?= goods:{good}"]
    if protect_precious:
        excluded.extend(f"raw_material ?= goods:{key}" for key in ("goods_gold", "silver", "gems", "pearls", "amber"))
    return (
        "is_land = yes",
        regions(region_keys),
        block("owner ?=", block("OR", "this = root", block("AND", "is_colonial_subject = yes",
                                                          "overlord ?= root"))),
        block("NOR", *excluded),
    )


def plantation_scope(good):
    if good == "coffee":
        return "region:indonesia_region", "region", ("indonesia_region",)
    return "sub_continent:north_america", "sub_continent", ("east_coast_region", "caribbean_region")


def plantation_trigger(good):
    scope, kind, region_keys = plantation_scope(good)
    return block(scope, block(f"any_location_in_{kind}", "count >= 2",
                              *eligible_plantation_land(good, region_keys)))


def convert_plantations(good):
    scope, kind, region_keys = plantation_scope(good)
    return block(scope, block(f"ordered_location_in_{kind}",
                              block("limit", *eligible_plantation_land(
                                  good, region_keys, protect_precious=good == "coffee")),
                              "order_by = population", "max = 3", "check_range_bounds = no",
                              f"change_raw_material = goods:{good}"))


def tea_producer(geography):
    return block("any_owned_location", "raw_material ?= goods:tea", geography)


def dowry_partner():
    return block("AND", "this != root", INDEPENDENT, "at_war = no", CHRISTIAN, EUROPE,
                 "has_ports = yes", "NOR = { is_rival_of = root root = { is_rival_of = prev } }",
                 block("OR", block("any_market_with_merchants", block("location ?=", ASIA)),
                       block("any_owned_location", ASIA)))


def pick_dowry_partner():
    return "\n".join((
        when(block("c:POR ?=", dowry_partner()), block("c:POR ?=", "save_scope_as = dowry_partner")),
        block("else", block("random_country", block("limit", dowry_partner()),
                            "save_scope_as = dowry_partner")),
    ))


def create_dowry_character(country, target, *, female):
    house = f"sol_obs_{target}_house"
    details = (f"culture = {country}.culture", f"religion = {country}.religion",
               "estate = estate_type:nobles_estate", "age = 21",
               f"female = {'yes' if female else 'no'}", f"save_scope_as = {target}")
    return "\n".join((
        when("ruler ?= { has_dynasty = yes }",
             block("create_character", "dynasty = ruler.dynasty", *details)),
        block("else",
              block("capital ?=", "create_dynasty_from_location = random",
                    block("last_dynasty_in_location ?=", f"save_scope_as = {house}")),
              when(f"exists = scope:{house}",
                   block("create_character", f"dynasty = scope:{house}", *details)),
              block("else", block("create_character", *details))),
    ))


def royal_marriage():
    eligible = "is_female = no is_alive = yes is_adult = yes is_married = no is_eligible_for_marriage = yes"
    courtier = block("AND", eligible, "is_courtier = yes", "has_dynasty = yes",
                     "dynasty ?= root.ruler.dynasty")
    return when(block("scope:dowry_partner ?=", INDEPENDENT),
                when(block("ruler ?=", eligible), block("ruler ?=", "save_scope_as = dowry_groom")),
                when(block("heir ?=", eligible), block("heir ?=", "save_scope_as = dowry_groom"),
                     key="else_if"),
                block("else_if",
                      block("limit", "has_ruler = yes", "ruler ?= { has_dynasty = yes }",
                            block("any_character", courtier)),
                      block("random_character", block("limit", courtier), "save_scope_as = dowry_groom")),
                block("else", create_dowry_character("root", "dowry_groom", female=False)),
                block("scope:dowry_partner ?=",
                      create_dowry_character("scope:dowry_partner", "dowry_bride", female=True)),
                when("exists = scope:dowry_bride",
                     block("scope:dowry_groom ?=", "marry_character = scope:dowry_bride")))


def tea_rival():
    return block("AND", INDEPENDENT, "this != root", block("capital ?=", ASIA), tea_producer(ASIA),
                 "NOT = { is_at_war_with = root }")


def events():
    strong_coffee = block("OR", "sol_obs_display_hot20_share_coffee >= 0.25", outcome("coffee", 1))
    strong_tobacco = block("OR", "sol_obs_display_hot20_share_tobacco >= 0.25", outcome("tobacco", 1))
    innovative = society("traditionalist_vs_innovative", "right")
    traditionalist = society("traditionalist_vs_innovative", "left")
    mercantilism = invoke("dhe_move_mercantilist")
    free_trade = invoke("dhe_move_free_trade")
    not_tea_rejection = inline("NOT", outcome("tea", -1))
    return (
        Event("PAP", 1400, "coffee", ("The Baptism of Coffee", '教皇"洗礼咖啡"'),
              (
                  "Coffee has long been familiar in the ports of the Levant. As merchants carry it westward "
                  "with their cargoes of spices, the custom of drinking it has spread from the Mediterranean "
                  "seaports to the towns of Catholic Europe.\n\n"
                  "Some members of the clergy have taken exception to a custom so closely associated with the "
                  "Muslim world. Their objections have reached the Holy See, and bishops across Europe now look "
                  "to Rome for a ruling on the place of coffee in the daily lives of the faithful.",
                  "黎凡特沿岸的居民早就有饮用咖啡的习惯。随着商人把咖啡和香料一起运往西方，"
                  "饮用咖啡的风气从地中海沿岸的港口传到了欧洲各地的天主教城镇。\n\n"
                  "一些神职人员认为，这种习俗与穆斯林社会关系密切，信徒不宜仿效。争论已经传到教廷，"
                  "欧洲各地的主教都在等待罗马对信徒日常饮用咖啡的做法作出裁决。",
              ),
              ("A later tradition credits Pope Clement VIII with tasting and approving coffee around 1600. "
               "The story is poorly documented, but coffee did reach Europe through trade with the Ottoman world.",
               "后世流传着教皇克雷芒八世在1600年前后品尝并认可咖啡的故事。这一说法缺乏可靠记载，但咖啡确实经由与奥斯曼世界的贸易进入了欧洲。"),
              (unresolved("coffee"),
               block("OR", block("location:rome", block("market ?=", market_stock("coffee"))),
                     block("any_country", CATHOLIC, EUROPE, "sol_obs_hot20_coffee > 0")),
               block("any_country", inline("NOT", CHRISTIAN),
                     block("OR", "sol_obs_hot20_coffee > 0", outcome("coffee", 1)))),
              (Option(("This is too good to give up.", "这么好喝的东西，禁了太可惜。"),
                      (invoke("shift_catholic_coffee_stance", "{ value = 25 }"), unlock("estate_privilege", "blessed_beverage"))),
               Option(("Tell the faithful to abstain.", "告诫信徒不要饮用咖啡。"),
                      (invoke("shift_catholic_coffee_stance", "{ value = -25 }"), unlock("estate_privilege", "infidel_drink_ban"))))),
        Event("TUR", 1450, "coffee", ("The Iron Ban on Coffeehouses and Smoke", "铁血苏丹的双重禁令"),
              (
                  "Coffeehouses have spread from the imperial capital to towns throughout the Ottoman "
                  "provinces. Artisans and merchants gather there to drink coffee and smoke tobacco in the "
                  "company of Janissaries, who bring news of the campaigns and of conditions in the garrisons.\n\n"
                  "Disputes over arrears of pay, once confined to the barracks, now stir debate in the markets. "
                  "Reports reaching the palace speak of growing resentment among the people of the capital "
                  "against the ministers charged with paying the troops.",
                  "从帝国首都到奥斯曼各省的城镇，咖啡馆已经成为市民和军人聚会的地方。"
                  "手工业者和商人在这里同耶尼切里近卫军士兵一起喝咖啡、抽烟，听他们谈论前线的战况和各地驻军的处境。\n\n"
                  "过去只在军营里引起争执的欠饷问题，如今在市场上也引发了激烈的议论。据宫廷收到的报告，"
                  "首都居民对负责发放军饷的大臣越来越不满。",
              ),
              ("Sultan Murad IV imposed severe bans on coffee and tobacco during his reign in the seventeenth century. "
               "Ottoman policy changed over time as rulers weighed public order against the revenue these goods could bring.",
               "17世纪，奥斯曼苏丹穆拉德四世曾严禁咖啡和烟草。此后，统治者在维持地方秩序和获取税收之间反复权衡，政策也随之改变。"),
              ("religion.group = religion_group:muslim", MONARCHY, "num_locations >= 30",
               block("OR", block("AND", strong_coffee, visible("tobacco")),
                     block("AND", strong_tobacco, visible("coffee"))),
               block("OR", unresolved("coffee"), unresolved("tobacco"))),
              (Option(("Shut the doors and send the patrols.", "关停咖啡馆，派人连夜巡查。"),
                      (invoke("shift_dual_stance", "{ value = -40 }"), unlock("cabinet_action", "nocturnal_crackdown"))),
               Option(("Let them pay for the privilege.", "准许营业，由他们缴税。"),
                      (invoke("shift_dual_stance", "{ value = 25 }"), unlock("estate_privilege", "coffee_tobacco_tax_farm"))))),
        Event("HOL NED", 1500, "coffee", ("Smuggling the Mocha Beans", "偷运摩卡咖啡苗"),
              (
                  "For years European merchants have depended on the port of Mocha for their supplies of "
                  "coffee. Ships from the Indies take on whole cargoes of beans at this Red Sea port, but the "
                  "growers of Yemen guard their stocks of living plants closely.\n\n"
                  "Coffee trees of the same stock now flourish on the Malabar Coast, within reach of Dutch "
                  "shipping. For the first time, the merchants who carry coffee to Europe have the means to "
                  "raise a crop of their own in the East Indies.",
                  "多年来，欧洲商人一直依靠红海沿岸的摩卡港供应咖啡。从东印度驶来的商船在这里装满咖啡豆，"
                  "也门的种植者却严加看管咖啡树苗，防止有人把树苗带出产区。\n\n"
                  "如今，同一品种的咖啡树已经在马拉巴尔海岸扎根，荷兰商船经常在这里停靠。"
                  "长期依赖摩卡供货的欧洲咖啡商，第一次有了在东印度自行种植咖啡的机会。",
              ),
              ("The Dutch East India Company brought coffee plants from Malabar to Java in the late seventeenth "
               "century. After an early planting failed, a later shipment took root and Java became an exporter.",
               "17世纪末，荷兰东印度公司从马拉巴尔向爪哇引种咖啡。第一批种植未能成功，后来运抵的咖啡苗成活，爪哇逐渐成为咖啡出口地。"),
              (EUROPE, block("OR", "has_global_variable = sol_obs_sit_age_coffee", visible("coffee")),
               plantation_trigger("coffee")),
              (Option(("Get the seedlings aboard.", "把咖啡苗运上船。"),
                      (invoke("plant_java_coffee"), unlock("building", "java_coffee_estate"))),
               Option(("Chart the route and keep buying from Mocha.", "绘制航线，继续从摩卡采购。"),
                      (invoke("discover_mocha_route"), GOLD)))),
        Event("FRA", 1550, "coffee", ("The Enlightenment Coffeehouses", "普罗科普启蒙沙龙"),
              (
                  "The Café Procope has become a favourite haunt of writers and actors in Paris. Throughout the "
                  "city, coffeehouses now draw a wider public into literary and philosophical debates once "
                  "largely confined to the salons of the nobility and the learned societies.\n\n"
                  "Printers carry these disputes into the provinces, where readers follow the fortunes of a "
                  "minister as closely as the reception of a new play. The policies of the Crown now come "
                  "before a public whose judgements circulate well beyond the reach of the Paris police.",
                  "巴黎的作家和演员常在普罗科普咖啡馆聚会。过去，文学和哲学上的争论大多局限在贵族沙龙和学术团体之内。"
                  "如今，巴黎各家咖啡馆的常客也纷纷加入了辩论。\n\n"
                  "印刷商把争论传到外省，当地读者关注大臣的进退，就像关注新剧上演后的反响一样。"
                  "公众对王室政策的评论也随印刷品传遍各地，远远超出了巴黎警方的管辖范围。",
              ),
              ("The Café Procope opened in Paris in 1686. In the following century it became a meeting place for "
               "writers and intellectuals, part of a wider culture of discussion in Parisian cafés.",
               "普罗科普咖啡馆于1686年在巴黎开业。到了18世纪，作家和学者常在那里聚会。这样的讨论也出现在巴黎许多其他咖啡馆里。"),
              (AGE_REFORMATION, block("OR", "capital ?= { sol_obs_x_coffee >= 45 }", outcome("coffee", 1)),
               block("any_owned_location", "count >= 3",
                     block("OR", *(f"location_rank = location_rank:{rank}" for rank in ("town", "city", "megalopolis"))))),
              (Option(("Let the conversation continue.", "就让他们继续讨论吧。"),
                      (unlock("building", "enlightenment_coffeehouse"), innovative)),
               Option(("Reserve a table for our informants.", "给我们的密探留张桌子。"),
                      (unlock("cabinet_action", "salon_surveillance"), traditionalist)))),
        Event("ENG GBR", 1480, "tea", ("The Princess's Dowry of Tea", "凯瑟琳公主的嫁妆"),
              (
                  "English apothecaries have long sold small quantities of tea from Asia. Now the Crown is "
                  "negotiating a marriage with a princess from a nation prominent in the eastern trade. Reports "
                  "that tea is served daily to guests in her household have aroused considerable interest at "
                  "court.\n\n"
                  "News of the princess's taste has spread among the nobility. Merchants engaged in the eastern "
                  "trade are already receiving orders for tea from great households across the kingdom, well "
                  "before the terms of the marriage have been settled.",
                  "英格兰的药店很早就开始少量出售亚洲茶叶。最近，王室正与一个在东方贸易中占有重要地位的国家商谈联姻。"
                  "随着婚事的消息传回国内，公主家中每天以茶待客的习惯也引起了宫廷的关注。\n\n"
                  "公主爱喝茶的消息很快就在贵族之间传开了。婚约的条款还没有谈妥，"
                  "经营东方贸易的商人就已经陆续收到了来自王国各地贵族家庭的茶叶订单。",
              ),
              ("Catherine of Braganza married Charles II in 1662. Tea was already known in England, and its association "
               "with Catherine's household helped make it fashionable at court.",
               "布拉干萨的凯瑟琳于1662年嫁给查理二世。当时英格兰已经有人喝茶，而凯瑟琳及其家人的饮茶习惯使茶在宫廷里更受欢迎。"),
              (AGE_DISCOVERY, CHRISTIAN, MONARCHY, not_tea_rejection, block("any_country", dowry_partner())),
              (Option(("Arrange the wedding.", "筹备婚礼吧。"),
                      (invoke("arrange_royal_tea_marriage"), unlock("estate_privilege", "royal_tea_charter"))),
               Option(("Decline the match. We have coffee.", "回绝婚事吧。我们有咖啡。"),
                      (stance("coffee", 25), traditionalist))), pick_dowry_partner()),
        Event(RUSSIAN_TAGS, 1500, "tea", ("The Great Tea Road", "万里茶道与恰克图茶市"),
              (
                  "The growing demand for tea in the Russian lands has given new importance to the frontier "
                  "market at Kyakhta. Caravans bring tea north across the Mongolian steppe, and merchants who "
                  "once dealt chiefly in Siberian furs now carry it west to the towns of European Russia.\n\n"
                  "Much of this commerce depends on the winter roads. When the rivers are slow to freeze, a "
                  "whole season's consignments can accumulate at the frontier while tea prices rise in markets "
                  "west of the Urals.",
                  "随着俄国各地对茶叶的需求不断增长，边境集市恰克图逐渐成了东西贸易的重镇。"
                  "商队带着茶叶向北穿过蒙古草原。过去主要经营西伯利亚毛皮的商人在这里接货，"
                  "再把茶叶向西运往俄国欧洲部分的城镇。\n\n"
                  "这条商路的许多路段只有在冬季封冻后才能通行。河流如果迟迟不结冰，整季的茶叶就可能积压在边境，"
                  "乌拉尔山以西的茶价也随之上涨。",
              ),
              ("The Treaty of Kyakhta in 1727 regulated trade on the Russian and Qing frontier. Kyakhta became "
               "a major entry point for tea carried across Siberia to Russian markets.",
               "俄国与清朝在1727年签订《恰克图条约》，约定边境贸易规则。此后，大批茶叶从恰克图进入俄国，经西伯利亚运往各地市场。"),
              ("capital ?= { region = region:russian_region }", block("any_owned_location", regions(TEA_FRONTIER)),
               block("any_country", INDEPENDENT, tea_producer(regions(CHINA))), not_tea_rejection),
              (Option(("Survey the road and provide caravan stops.", "勘查商路，沿途修建商队驿站。"),
                      (invoke("discover_tea_road"), unlock("building", "tea_road_caravanserai"))),
               Option(("Keep the border trade under tighter control.", "加强对边境贸易的管制。"),
                      (stance("tea", -25), mercantilism)))),
        Event("MNG MCH CHI YUA", 1360, "tea", ("The Tea-Horse Bureau", "茶马司与以茶治边"),
              (
                  "The cavalry stationed along the frontier depends on the herds of the neighbouring grasslands "
                  "for fresh mounts. Tea from the interior is highly prized among the herders, and for "
                  "generations the garrisons have traded it for horses at designated frontier markets.\n\n"
                  "Private merchants now carry tea deep into the grasslands and buy up the best horses before "
                  "the herds reach the markets. As fewer herders accept the official rate of exchange, the "
                  "army's tea reserves grow even as its supply of remounts dwindles.",
                  "驻守边境的骑兵常年需要从邻近的草原补充战马。当地牧民对内地出产的茶叶需求很大。长期以来，"
                  "各地驻军都在指定的边市用茶叶向牧民换取马匹。\n\n"
                  "如今，民间茶商深入草原，在马群抵达边市之前就买走了最好的马匹。"
                  "随着愿意按官定比价交易的牧民逐渐减少，茶叶开始在边境仓库里积压，驻军的战马却日益短缺。",
              ),
              ("Chinese states used tea to procure horses from frontier communities for centuries. Under the Ming, "
               "tea-horse offices supervised the exchange and tried to keep tea out of unauthorized channels.",
               "中国历代王朝曾用茶叶向边境各地换取马匹。明朝设立茶马司管理交易，并试图阻止茶叶经未经许可的渠道流出。"),
              (block("OR", "tag = MNG", "tag = YUA", QING_PROCLAIMED),
        "sol_obs_incumbent = 2", inline("any_owned_location", "count >= 5 raw_material ?= goods:tea"),
               block("OR", block("any_owned_location", regions(TEA_HORSE_FRONTIER)),
                     block("any_owned_location", block("any_neighbor_location", "is_land = yes",
                                                      regions(TEA_HORSE_FRONTIER))))),
              (Option(("Put the horse trade under the bureau.", "由茶马司管理这项贸易。"),
                      (unlock("government_reform", "tea_horse_bureau"), mercantilism)),
               Option(("Let the merchants make their own deals.", "让茶商自行谈价。"),
                      (unlock("estate_privilege", "free_tea_trade_charter"), free_trade)))),
        Event("ENG GBR NED HOL", 1550, "tea", ("The Tea Smuggling Crisis", "东方茶贸与《减税法案》危机"),
              (
                  "Tea has become a daily necessity in households throughout the country, yet the customs "
                  "returns show little of the growth in consumption. Heavy duties leave smugglers a handsome "
                  "profit even after they have paid for passage from foreign ports and carriage inland.\n\n"
                  "From the fishing villages along the coast, a thriving trade in untaxed tea now reaches "
                  "grocers far into the interior. Merchants at the public auctions find themselves competing "
                  "with the very dealers who once bought their stocks.",
                  "饮茶已经成为全国各地许多家庭的日常习惯，海关记录的茶叶进口量却远远赶不上消费的增长。茶叶关税高昂，"
                  "走私商即使付清从外国港口渡海和转运内陆的费用，仍能赚取丰厚的利润。\n\n"
                  "走私茶叶从沿海渔村运往各地，连内陆腹地的杂货店也能常年买到。过去在公开拍卖会上大批购茶的经销商，"
                  "如今成了合法进口商的竞争对手。",
              ),
              ("Britain's Commutation Act of 1784 cut tea duties sharply to make smuggling less profitable. "
               "Higher taxes on windows were used to make up revenue.",
               "英国在1784年通过《减税法案》，大幅削减茶税，以压缩走私利润。政府提高窗户税来弥补收入损失。"),
              ("has_variable = sol_obs_outcome_tea", outcome("tea", 1), EUROPE,
              block("NOT", inline("any_owned_location", "raw_material ?= goods:tea"))),
              (Option(("Put the duty cut before Parliament.", "把茶税削减案提交议会。"),
                      (unlock("parliament_issue", "commutation_act"), free_trade)),
               Option(("Seize the cargoes and collect the fines.", "查扣货物，收缴罚金。"),
                      (GOLD, satisfaction("burghers", "penalty"))),
               Option(("Press the suppliers overseas.", "向海外茶叶供应国施压。"),
                      ("add_casus_belli = { target = scope:tea_rival type = casus_belli:cb_trade_conflict }",
                       society("outward_vs_inward", "left")),
                      block("scope:tea_rival ?=", tea_rival(), AGE_DISCOVERY))),
              block("random_country", block("limit", tea_rival()), "save_scope_as = tea_rival")),
        Event("ENG GBR", 1480, "tobacco", ("Virginia's Brown Gold", '弗吉尼亚"棕色黄金"'),
              (
                  "Demand for tobacco in England has transformed farming in the American colonies. Planters are "
                  "clearing land along the navigable rivers, where ships can take on tobacco for the Atlantic "
                  "crossing, and the cultivation of food crops is giving way to production for export.\n\n"
                  "Coin remains scarce in the settlements. Merchants have begun to reckon debts in pounds of "
                  "tobacco, and the price the leaf fetches in England now determines how much credit a planter "
                  "can obtain against the coming harvest.",
                  "英格兰对烟草的需求改变了美洲殖民地的农业。种植园主沿着可通航的河流开垦土地，"
                  "方便横渡大西洋的商船装运烟叶。原本用来供应当地粮食的农田，也逐渐改种了供出口的烟草。\n\n"
                  "殖民地长期缺少硬币，商人开始用烟叶的磅数来计算债务。种植园主用下一季的收成作抵押能借到多少钱，"
                  "如今取决于烟叶在英格兰的售价。",
              ),
              ("Commercial tobacco cultivation expanded in Virginia after John Rolfe's early experiments in the "
               "1610s. Tobacco later served as a means of payment for taxes and private debts.",
               "17世纪10年代，约翰·罗尔夫在弗吉尼亚试种烟草，此后当地的商业化种植不断扩大。烟草后来还被用来缴税和偿还私人债务。"),
              (AGE_DISCOVERY, EUROPE, plantation_trigger("tobacco")),
              (Option(("Recognize tobacco as payment.", "准许用烟草支付款项。"),
                      (invoke("plant_virginia_tobacco"), unlock("estate_privilege", "tobacco_currency_charter"))),
               Option(("Survey the interior before expanding.", "先勘查内陆，再谈扩张。"),
                      (invoke("discover_virginia_interior"), traditionalist)))),
        Event("MNG MCH CHI", 1500, "tobacco", ("The Imperial Tobacco Prohibition", "崇祯严令禁烟"),
              (
                  "Since its introduction through the seaports, tobacco has spread along the inland trade "
                  "routes to the frontier garrisons. Soldiers smoke to ward off the cold on night duty, and the "
                  "demand from the camps has encouraged farmers along the supply routes to plant tobacco. "
                  "Merchants send the leaf to the frontier alongside shipments of grain.\n\n"
                  "Commanders report that the practice has spread even to the guards at the powder magazines. "
                  "Attempts to enforce the rules against open flames have brought the extent of the tobacco "
                  "trade within the army to the attention of the imperial court.",
                  "商人把从沿海港口传入的烟草沿着内地商路运到了边防驻地。士兵习惯在夜间值勤时吸烟驱寒，"
                  "军营对烟草的需求促使沿线农民纷纷种起了烟草。商人把烟叶和军粮一起运往边境。\n\n"
                  "各地守将报告，连看守火药库的士兵也养成了吸烟的习惯。随着各地驻军清查违反用火规定的行为，"
                  "军中烟草贸易的规模逐渐引起了朝廷的关注。",
              ),
              ("The Chongzhen emperor tried to ban tobacco late in the Ming dynasty. The restrictions were difficult "
               "to enforce, and tobacco cultivation and consumption continued under the Qing.",
               "明末，崇祯皇帝曾下令禁止烟草。禁令难以执行，清代仍有不少地方种植烟草，吸烟也持续流行。"),
              (block("OR", "tag = MNG", QING_PROCLAIMED), "num_locations >= 40", unresolved("tobacco"),
               block("OR", visible("tobacco"), "sol_obs_hot20_tobacco > 0")),
              (Option(("Issue the prohibition.", "下令禁烟。"),
                      (stance("tobacco", -40), unlock("cabinet_action", "enforce_tobacco_ban"))),
               Option(("Collect a levy at the frontier.", "在边境对烟草征税。"),
                      (stance("tobacco", 25), unlock("estate_privilege", "frontier_tobacco_levy"))))),
        Event("FRA HAB PRU BRA", 1550, "tobacco", ("The Royal Tobacco Monopoly", "皇家烟草专卖局"),
              (
                  "The fashion for snuff at court and the growing popularity of pipe smoking in the towns have "
                  "made tobacco one of the most profitable articles of trade in the realm. A succession of "
                  "dealers handles the leaf on its way from the warehouses to the mills and shops.\n\n"
                  "The Crown draws a duty on tobacco at the frontier. Once the leaf has passed the customs "
                  "houses, however, the considerable increase in its value through processing and sale yields "
                  "little further revenue to the treasury.",
                  "宫廷里流行吸鼻烟，城镇居民也越来越喜欢用烟斗吸烟。烟草已经成为国内利润最丰厚的商品之一。"
                  "烟叶从仓库运到磨制鼻烟的作坊，再送往各地店铺，沿途几经转手，价格不断上涨。\n\n"
                  "王室在边境向进口烟叶征收关税。烟叶一旦通过海关，加工和销售带来的大部分收益就落入了商人手中，"
                  "国库从中得到的额外收入却很有限。",
              ),
              ("Several European monarchies monopolized tobacco revenue. France established a royal tobacco "
               "monopoly in 1674, and the Habsburgs later used their own monopoly to raise revenue.",
               "多个欧洲君主国曾通过烟草专卖获取收入。法国于1674年建立王室烟草专卖制度，哈布斯堡王朝后来也通过专卖筹集收入。"),
              (AGE_REFORMATION, EUROPE, MONARCHY, "num_locations >= 25",
               block("OR", "sol_obs_display_hot20_share_tobacco >= 0.30", outcome("tobacco", 1))),
              (Option(("Reserve the trade for the Crown.", "将烟草贸易收归王室专营。"),
                      (unlock("government_reform", "royal_tobacco_monopoly"), GOLD)),
               Option(("Keep the market open.", "允许商人自由买卖。"),
                      (unlock("estate_privilege", "free_tobacco_market"), society("mercantilism_vs_free_trade", "right"))))),
        Event(RUSSIAN_TAGS, 1500, "tobacco", ("The Devil's Weed and the Moscow Fires", "沙皇割鼻禁烟令"),
              (
                  "In Moscow and the other towns of the Russian lands, closely built wooden houses allow a fire "
                  "to consume whole parishes in a matter of hours. In the wake of a series of fires, the "
                  "Orthodox clergy have laid much of the blame on the growing custom of smoking tobacco.\n\n"
                  "The clergy have long condemned smoking as a sin. Their petitions now cite the danger to "
                  "entire towns in support of a demand for severe corporal punishment, including the slitting "
                  "of offenders' nostrils.",
                  "莫斯科和俄国其他城镇的木屋密集相连，一场大火几小时内就能烧毁整个教区。最近接连发生火灾，"
                  "东正教神职人员认为，日益盛行的吸烟习惯是引起火灾的主要原因之一。\n\n"
                  "教士们一向把吸烟视为罪过。如今，他们在请愿书中强调吸烟引发的火灾会危及全城居民，"
                  "要求对吸烟者施以严厉的肉刑，其中包括割鼻。",
              ),
              ("Seventeenth-century Muscovy repeatedly restricted tobacco. The law code of 1649 prescribed "
               "severe corporal punishment for tobacco offenses, including mutilation.",
               "17世纪，莫斯科国家曾多次限制烟草。《1649年法典》规定，违反烟草禁令者可被处以严厉的肉刑，包括割鼻。"),
              ("religion = religion:orthodox", inline("NOT", outcome("tobacco", 1)),
               block("OR", visible("tobacco"), block("capital ?=", block("market ?=", market_stock("tobacco"))))),
              (Option(("Back the clergy and enforce the ban.", "支持教士的主张，严禁烟草。"),
                      (stance("tobacco", -40), invoke("grant_orthodox_tobacco_ban"))),
               Option(("We have enough laws already.", "现有的法令已经够多了。"),
                      (stance("tobacco", 25), satisfaction("clergy", "penalty"))))),
        Event(RUSSIAN_TAGS, 1600, "tobacco", ("The Westernizer's Tobacco Decree", "彼得大帝解禁诏书"),
              (
                  "Restrictions on tobacco have kept a lucrative branch of the western trade largely beyond the "
                  "reach of the Russian customs service. As commercial ties with the ports of western Europe "
                  "grow closer, foreign merchants are seeking the exclusive right to supply the Russian market "
                  "with tobacco.\n\n"
                  "In return for the concession, the merchants have offered the treasury a substantial annual "
                  "payment. At court, advocates of reform along western lines now have a measure of how much "
                  "revenue the state loses each year under the prohibition long defended by the clergy.",
                  "俄国长期限制烟草买卖，海关很难从这项利润丰厚的对外贸易中取得收入。"
                  "随着俄国与西欧各港口的商业往来日益密切，外国商人开始争取向俄国市场独家供应烟草的权利。\n\n"
                  "商人为取得这项特权，愿意每年向国库支付一笔巨款。宫廷中主张仿效西欧推行改革的人开始根据这份报"
                  "价估算，教士们长期支持的禁烟令每年让国库损失了多少收入。",
              ),
              ("Peter I reversed Muscovy's prohibition on tobacco in the late seventeenth century. In 1698, "
               "English merchants obtained a contract to supply tobacco to Russia.",
               "17世纪末，彼得一世取消了莫斯科国家的烟草禁令。1698年，英国商人取得了向俄国供应烟草的合同。"),
              (AGE_ABSOLUTISM, block("OR", BAN_FLAG, HAS_BAN_PRIVILEGE, REJECTED_TOBACCO, RESTRICTED_TOBACCO)),
              (Option(("Lift the ban and legalize the trade.", "解除禁令，准许烟草贸易。"),
                      (invoke("overturn_tobacco_rejection"), GOLD)),
               Option(("Uphold the prohibition.", "维持禁令。"),
                      (satisfaction("clergy", "bonus"), traditionalist)))),
    )


def render_event(number, event):
    key = f"{NAMESPACE}.{number}"
    options = []
    for letter, option in zip("abc", event.options):
        weight = {"a": 75, "b": 25, "c": 12.5}[letter]
        ai = inline("ai_will_select", f"value = {weight}")
        if letter == "b" and len(event.options) == 3:
            ai = block("ai_will_select", "value = 25", when(event.options[2].trigger, "subtract = 12.5"))
        options.append(block("option", f"name = {key}.{letter}", "historical_option = yes" if letter == "a" else "",
                             block("trigger", option.trigger) if option.trigger else "", ai, *option.effects))
    image = art.vanilla_icon(f"historical_{event.good}")
    return block(key, "type = country_event", f"title = {key}.title", f"desc = {key}.desc",
                 f"historical_info = {key}.historical_info", "outcome = neutral", "fire_only_once = yes",
                 f'image = "{image}"',
                 block("dynamic_historical_event", *(f"tag = {tag}" for tag in event.tags.split()),
                       f"from = {event.year}.1.1", "to = 1836.1.1", "monthly_chance = 5"),
                 block("trigger", *event.trigger),
                 block("immediate", event.immediate) if event.immediate else "", *options)


PRIVILEGES = (
    ("blessed_beverage", "clergy", "0.20", "medium_privilege_target_satisfaction",
     "cultural_influence_modifier = 0.10", "monthly_towards_innovative = societal_value_minor_monthly_move"),
    ("infidel_drink_ban", "clergy", "0.50", "medium_privilege_target_satisfaction",
     "tolerance_own = 1", "monthly_towards_traditionalist = societal_value_minor_monthly_move"),
    ("orthodox_tobacco_ban", "clergy", "1.0", "large_privilege_target_satisfaction",
     "stability_investment = 0.05", "monthly_towards_traditionalist = societal_value_monthly_move"),
    ("coffee_tobacco_tax_farm", "burghers", "1.0", "large_privilege_target_satisfaction",
     "tax_income_efficiency = large_tax_income_efficiency_bonus", "global_merchant_capacity_modifier = 0.10"),
    ("royal_tea_charter", "burghers", "0.50", "medium_privilege_target_satisfaction",
     "trade_range_modifier = 0.25", "global_merchant_capacity_modifier = 0.10"),
    ("free_tea_trade_charter", "burghers", "1.0", "large_privilege_target_satisfaction",
     "global_merchant_capacity_modifier = 0.15", "monthly_towards_free_trade = societal_value_monthly_move"),
    ("tobacco_currency_charter", "burghers", "0.10", "medium_privilege_target_satisfaction",
     "colonial_migration_size_modifier = 0.25", "trade_sea_efficiency = 0.10"),
    ("frontier_tobacco_levy", "burghers", "-0.25", "medium_privilege_target_satisfaction_penalty",
     "army_maintenance_efficiency = 0.10", "burghers_estate_max_tax = 0.10"),
    ("free_tobacco_market", "burghers", "0.50", "medium_privilege_target_satisfaction",
     "global_merchant_power = 0.30", "monthly_towards_free_trade = societal_value_minor_monthly_move"),
)


def privileges():
    return [
        block(obs(name), f"estate = {estate}_estate",
              block("potential", unlocked("estate_privilege", name)),
              block("country_modifier", f"global_{estate}_estate_power = {power}",
                    f"{estate}_estate_target_satisfaction = {target}", *signatures))
        for name, estate, power, target, *signatures in PRIVILEGES
    ]


def reforms():
    details = (
        ("tea_horse_bureau", "",
         ("monthly_towards_mercantilism = societal_value_monthly_move", "army_light_cavalry_power = 0.15",
          "army_light_cavalry_maintenance_cost_modifier = -0.15")),
        ("royal_tobacco_monopoly", "age = age_4_reformation",
         ("monthly_towards_absolutism = societal_value_monthly_move",
          "tax_income_efficiency = large_tax_income_efficiency_bonus", "global_merchant_power = -0.10")),
    )
    return [block(obs(name), age, block("potential", unlocked("government_reform", name)),
                  block("country_modifier", *modifiers), "years = 2")
            for name, age, modifiers in details]


def building(name, category, pop, employment, levels, build_time, construction, pm_icon, inputs,
             *, location="", output=(), modifiers=(), rural=False):
    pm, icon_type = pm_icon
    return block(obs(name), "forbidden_for_estates = yes", "is_foreign = no", f"category = {category}_category",
                 f"pop_type = {pop}", f"employment_size = {employment}", f"max_levels = {levels}",
                 "rural_settlement = yes" if rural else "", "town = yes", "city = yes", "megalopolis = yes",
                 f"build_time = {build_time}", f"construction_demand = {construction}",
                 block("country_potential", unlocked("building", name)),
                 block("location_potential", location) if location else "",
                 block("unique_production_methods",
                       block(obs(f"{name}_maintenance"), f"icon_type = {icon_type}", f"icon = {pm}",
                             *output, *inputs, "category = building_maintenance")),
                 block("modifier", *modifiers) if modifiers else "")


def buildings():
    java = "\n".join(("raw_material ?= goods:coffee",
                      block("OR", "region = region:indonesia_region", "is_overseas_for_owner = yes",
                            block("owner ?=", "is_colonial_subject = yes"))))
    return [
        building("java_coffee_estate", "colonial", "laborers", "plantation_employment", "plantation_cap",
                 "plantation_build_time", "plantation_construction", ("coffee", "goods"),
                 ("tools = 0.05", "lumber = 0.05", "leather = 0.05"),
                 location=java, output=("produced = coffee", "output = 1.2"), rural=True),
        building("enlightenment_coffeehouse", "cultural", "burghers", "cultural_employment", "1",
                 "cultural_building_time", "library_construction", ("university", "building_type"),
                 ("coffee = 0.25", "paper = 0.10"),
                 modifiers=("local_burghers_max_literacy = 10", "local_cultural_influence = 0.30")),
        building("tea_road_caravanserai", "trade", "burghers", "trade_employment", "1",
                 "merchant_build_time", "town_building_construction", ("marketplace", "building_type"),
                 ("tea = 0.15", "lumber = 0.10"), location=regions(("russian_region", *TEA_FRONTIER)),
                 modifiers=("local_merchant_capacity = 2", "local_market_access = 0.10")),
    ]


def cabinet_actions():
    details = (
        ("nocturnal_crackdown", "adm", art.VANILLA["nocturnal_crackdown"].split("/")[-1],
         "global_max_control = 0.05", ""),
        ("salon_surveillance", "dip", art.VANILLA["salon_surveillance"].split("/")[-1],
         "counter_espionage = 0.75", ""),
        ("enforce_tobacco_ban", "adm", art.CABINET.name, "stability_investment = 0.10",
         block("progress", block("scope:actor", "value = stability"))),
    )
    return [
        block(obs(name), f"ability = {ability}", "allow_multiple = no", f"icon = {icon}",
              block("potential", unlocked("cabinet_action", name)), block("country_modifier", effect), progress)
        for name, ability, icon, effect, progress in details
    ]


def parliament_issue():
    return block("sol_obs_commutation_act", "estate = burghers_estate",
                 inline("modifier_when_in_debate", "global_merchant_capacity_modifier = 0.05"),
                 block("allow", unlocked("parliament_issue", "commutation_act"),
                       block("custom_tooltip", "text = sol_obs_commutation_act_not_passed_tt",
                             "NOT = { has_variable = sol_obs_commutation_act_passed }")),
                 inline("on_debate_passed", invoke("pass_commutation_act")),
                 inline("on_debate_failed", "parliament_debate_failed_effect = yes"), "chance = 50")


def clear_tobacco_rejection():
    return (
        when(HAS_BAN_PRIVILEGE, f"revoke_estate_privilege = {BAN_PRIVILEGE}"),
        when(unlocked("estate_privilege", "orthodox_tobacco_ban"),
             "lock_estate_privilege_effect = { type = sol_obs_orthodox_tobacco_ban }"),
        when(block("OR", REJECTED_TOBACCO,
                   block("AND", unresolved("tobacco"), f"sol_obs_stance_tobacco <= {-STANCE_THRESHOLD}")),
             set_("stance_tobacco", 0), remove_if_present("wave_seen_tobacco"),
             remove_if_present("wave_months_tobacco")),
        when(REJECTED_TOBACCO, remove("outcome_tobacco"), remove_if_present("outcome_month_tobacco")),
        when("has_country_modifier = sol_obs_tobacco_rejection_mod",
             "remove_country_modifier = sol_obs_tobacco_rejection_mod"),
        when(RESTRICTED_TOBACCO, invoke("clear_policy_tobacco")),
        when("has_country_modifier = sol_obs_tobacco_restrict_mod",
             "remove_country_modifier = sol_obs_tobacco_restrict_mod"),
        when("var:sol_obs_f_tobacco ?= 100", remove("f_tobacco"), key="every_owned_location"),
        remove_if_present("rus_tobacco_banned"),
    )


def effect(key, *body, signed=False):
    name = obs(key)
    return block(name, block("custom_description", f"text = {name}", "value = $value$" if signed else "", *body))


def trade_shift(direction, early_direction):
    return (when(AGE_REFORMATION, society("mercantilism_vs_free_trade", direction)),
            block("else", society("capital_economy_vs_traditional_economy", early_direction)))


def effects():
    return [
        effect("shift_catholic_coffee_stance",
               when(f"{CATHOLIC}\n{unresolved('coffee')}",
                    invoke("change_stance_coffee", "{ value = $value$ }"), key="every_country"),
               signed=True),
        effect("shift_dual_stance", *(invoke(f"change_stance_{good}", "{ value = $value$ }")
                                      for good in ("coffee", "tobacco")), signed=True),
        effect("plant_java_coffee", convert_plantations("coffee")),
        effect("plant_virginia_tobacco", convert_plantations("tobacco")),
        *(effect(key, *(f"discover_area = area:{area}" for area in areas)) for key, areas in DISCOVERIES.items()),
        effect("arrange_royal_tea_marriage", royal_marriage()),
        effect("dhe_move_mercantilist", *trade_shift("left", "right")),
        effect("dhe_move_free_trade", *trade_shift("right", "left")),
        effect("grant_orthodox_tobacco_ban", unlock("estate_privilege", "orthodox_tobacco_ban"),
               when(f"NOT = {{ {HAS_BAN_PRIVILEGE} }}", f"grant_estate_privilege = {BAN_PRIVILEGE}"),
               block("hidden_effect", set_("rus_tobacco_banned", 1))),
        effect("overturn_tobacco_rejection", *clear_tobacco_rejection()),
        effect("pass_commutation_act", set_("commutation_act_passed", 1),
               block("add_country_modifier", "modifier = sol_obs_commutation_act_mod", "years = 25",
                     "mode = add_and_extend"),
               society("mercantilism_vs_free_trade", "right")),
    ]


OBJECT_TEXT = {
    "blessed_beverage": (("Blessed Beverage", "获准饮用咖啡"),
                         ("The clergy permit coffee to be served in Christian households and meeting places.",
                          "教士准许信徒在家中和聚会场所饮用咖啡。")),
    "infidel_drink_ban": (("Prohibition on Coffee", "禁止饮用咖啡"),
                         ("The clergy are authorized to prohibit the sale and serving of coffee to the faithful.",
                          "教士有权禁止向信徒出售和供应咖啡。")),
    "orthodox_tobacco_ban": (("Orthodox Tobacco Prohibition", "东正教禁烟令"),
                            ("The clergy enforce the ban on smoking and the sale of tobacco.",
                             "教士负责执行禁令，查处吸烟和烟草销售。")),
    "coffee_tobacco_tax_farm": (("Coffee and Tobacco Tax Farm", "咖啡与烟草包税权"),
                               ("Licensed merchants pay for the right to collect duties on coffee and tobacco.",
                                "获准经营的商人向政府缴款，换取征收咖啡与烟草税的权利。")),
    "royal_tea_charter": (("Royal Tea Charter", "王室茶贸特许状"),
                          ("A royal charter gives merchants the right to organize and finance tea voyages.",
                           "王室授予商人筹资和组织航运的权利，以便从海外进口茶叶。")),
    "free_tea_trade_charter": (("Free Tea Trade Charter", "茶叶自由贸易特许状"),
                              ("Private merchants may negotiate and sell tea on their own account.",
                               "私人商人可以自行谈价和买卖茶叶。")),
    "tobacco_currency_charter": (("Tobacco Currency Charter", "烟草支付特许状"),
                                 ("Colonial merchants may accept weighed tobacco as payment.",
                                  "殖民地商人可以按重量收取烟草，用来结算货款。")),
    "frontier_tobacco_levy": (("Frontier Tobacco Levy", "边境烟草税"),
                             ("Officials levy duties on tobacco entering through the frontier to help pay the army.",
                              "官员向经边境运入的烟草征税，将收入用于维持军队。")),
    "free_tobacco_market": (("Free Tobacco Market", "烟草自由市场"),
                            ("Tobacco may be traded by private merchants without a royal monopoly.",
                             "私人商人可以自由买卖烟草，无须通过王室专卖机构。")),
    "tea_horse_bureau": (("Tea-Horse Bureau", "茶马司"),
                         ("State offices license exchanges of tea for horses and oversee supplies for the cavalry.",
                          "官府发放茶马交易许可，并监督骑兵所需马匹的供应。")),
    "royal_tobacco_monopoly": (("Royal Tobacco Monopoly", "皇家烟草专卖局"),
                               ("A royal office purchases tobacco and licenses its distribution.",
                                "王室机构统一收购烟草，并向经销商发放销售许可。")),
    "java_coffee_estate": (("Java Coffee Estate", "爪哇咖啡种植园"),
                           ("Workers grow and prepare coffee for sale using practices developed on Java.",
                            "工人采用在爪哇发展起来的种植和加工方法，生产供市场销售的咖啡。")),
    "enlightenment_coffeehouse": (("Enlightenment Coffeehouse", "启蒙咖啡馆"),
                                  ("Readers and writers meet over coffee and share books, papers and news.",
                                   "读者和作家在这里喝咖啡，交换书籍、报刊和消息。")),
    "tea_road_caravanserai": (("Tea Road Caravanserai", "茶道商队驿站"),
                              ("The inn gives tea caravans shelter, storage and a place to find buyers.",
                               "驿站为运茶的商队提供住宿和仓储，也方便商人寻找买家。")),
    "nocturnal_crackdown": (("Night Patrols", "夜间巡查"),
                            ("The cabinet organizes patrols to enforce restrictions in coffeehouses and smoking rooms.",
                             "内阁组织夜间巡逻，在咖啡馆和吸烟场所执行禁令。")),
    "salon_surveillance": (("Coffeehouse Surveillance", "监视咖啡馆"),
                            ("Officials discreetly monitor coffeehouses frequented by writers and political circles.",
                             "官员暗中监视作家和政界人士常去的咖啡馆。")),
    "enforce_tobacco_ban": (("Enforce the Tobacco Ban", "执行禁烟令"),
                            ("The cabinet coordinates local officials enforcing the tobacco prohibition.",
                             "内阁协调各地官员执行烟草禁令。")),
    "commutation_act": (("Commutation Act", "《减税法案》"),
                        ("Parliament considers cutting the tea duty to bring trade back into legal markets.",
                         "议会审议降低茶税的提案，争取让茶叶交易回到合法市场。")),
}

# Each tuple gives the current and past text. Explicit plurals work in every engine perspective.
EFFECT_TEXT = {
    "shift_catholic_coffee_stance": (
        ("Increase coffee stance by $VALUE|0Y$ in Catholic countries where the fashion is unsettled",
         "尚未形成咖啡风尚的天主教国家对咖啡的态度提高 $VALUE|0Y$"),
        ("Increased coffee stance by $VALUE|0Y$ in Catholic countries where the fashion was unsettled",
         "当时尚未形成咖啡风尚的天主教国家对咖啡的态度已提高 $VALUE|0Y$"),
        ("Decrease coffee stance by $VALUE|0Y$ in Catholic countries where the fashion is unsettled",
         "尚未形成咖啡风尚的天主教国家对咖啡的态度降低 $VALUE|0Y$"),
        ("Decreased coffee stance by $VALUE|0Y$ in Catholic countries where the fashion was unsettled",
         "当时尚未形成咖啡风尚的天主教国家对咖啡的态度已降低 $VALUE|0Y$"),
    ),
    "shift_dual_stance": (
        ("Increase coffee and tobacco stance by $VALUE|0Y$ each where the respective fashion is unsettled",
         "咖啡和烟草各自在风尚尚未定型时，态度提高 $VALUE|0Y$"),
        ("Increased coffee and tobacco stance by $VALUE|0Y$ each where the respective fashion was unsettled",
         "咖啡和烟草在各自风尚尚未定型的情况下，态度已提高 $VALUE|0Y$"),
        ("Decrease coffee and tobacco stance by $VALUE|0Y$ each where the respective fashion is unsettled",
         "咖啡和烟草各自在风尚尚未定型时，态度降低 $VALUE|0Y$"),
        ("Decreased coffee and tobacco stance by $VALUE|0Y$ each where the respective fashion was unsettled",
         "咖啡和烟草在各自风尚尚未定型的情况下，态度已降低 $VALUE|0Y$"),
    ),
    "plant_java_coffee": (
        ("Convert up to 3 eligible locations in Indonesia to coffee production", "在印度尼西亚最多选三处合适的地点改种咖啡"),
        ("Converted up to 3 eligible locations in Indonesia to coffee production", "已在印度尼西亚将最多三处合适的地点改为种植咖啡"),
    ),
    "plant_virginia_tobacco": (
        ("Convert up to 3 eligible locations on the East Coast or in the Caribbean to tobacco production",
         "在北美东海岸或加勒比地区最多选三处合适的地点改种烟草"),
        ("Converted up to 3 eligible locations on the East Coast or in the Caribbean to tobacco production",
         "已在北美东海岸或加勒比地区将最多三处合适的地点改为种植烟草"),
    ),
    "discover_mocha_route": (
        ("Discover areas along the Yemen, Red Sea and Arabian Sea route", "探索也门、红海和阿拉伯海沿线地区"),
        ("Discovered areas along the Yemen, Red Sea and Arabian Sea route", "已探索也门、红海和阿拉伯海沿线地区"),
    ),
    "discover_tea_road": (
        ("Discover the tea route through the Siberian and Mongolian frontier", "探索穿过西伯利亚和蒙古边境的茶道"),
        ("Discovered the tea route through the Siberian and Mongolian frontier", "已探索穿过西伯利亚和蒙古边境的茶道"),
    ),
    "discover_virginia_interior": (
        ("Discover inland areas west of the North American coast", "探索北美东海岸以西的内陆地区"),
        ("Discovered inland areas west of the North American coast", "已探索北美东海岸以西的内陆地区"),
    ),
    "arrange_royal_tea_marriage": (
        ("Arrange a royal marriage with the selected trading partner", "与选定的贸易伙伴国联姻"),
        ("Arranged a royal marriage with the selected trading partner", "已与选定的贸易伙伴国联姻"),
    ),
    "dhe_move_mercantilist": (
        ("Move 10 points toward Mercantilism, or toward Traditional Economy before the Age of Reformation",
         "向重商主义移动10点。宗教改革时代以前，改为向传统经济移动10点。"),
        ("Moved 10 points toward Mercantilism, or toward Traditional Economy before the Age of Reformation",
         "已向重商主义移动10点。宗教改革时代以前，改为向传统经济移动10点。"),
    ),
    "dhe_move_free_trade": (
        ("Move 10 points toward Free Trade, or toward Capital Economy before the Age of Reformation",
         "向自由贸易移动10点。宗教改革时代以前，改为向资本经济移动10点。"),
        ("Moved 10 points toward Free Trade, or toward Capital Economy before the Age of Reformation",
         "已向自由贸易移动10点。宗教改革时代以前，改为向资本经济移动10点。"),
    ),
    "grant_orthodox_tobacco_ban": (
        ("Unlock and grant the Orthodox Tobacco Prohibition privilege", "解锁并立即授予东正教禁烟令特权"),
        ("Unlocked and granted the Orthodox Tobacco Prohibition privilege", "已解锁并授予东正教禁烟令特权"),
    ),
    "overturn_tobacco_rejection": (
        ("Lift the tobacco ban, reverse tobacco rejection and clear full tobacco fatigue in owned locations",
         "解除烟草禁令，撤销烟草排斥结果，并清除我国地点已经达到上限的烟草疲劳"),
        ("Lifted the tobacco ban, reversed tobacco rejection and cleared full tobacco fatigue in owned locations",
         "已解除烟草禁令、撤销烟草排斥结果，并清除我国地点已经达到上限的烟草疲劳"),
    ),
    "pass_commutation_act": (
        ("Enact the Commutation Act for 25 years and move 10 points toward Free Trade",
         "《减税法案》生效25年，社会价值观向自由贸易移动10点"),
        ("Enacted the Commutation Act for 25 years and moved 10 points toward Free Trade",
         "《减税法案》已生效，有效期25年，社会价值观已向自由贸易移动10点"),
    ),
}


def effect_localization():
    definitions = []
    strings = {}
    for key, variants in EFFECT_TEXT.items():
        name = obs(key)
        mappings = []
        for index, translation in enumerate(variants):
            suffix = ("", "_past", "_neg", "_past_neg")[index]
            loc_key = f"{name}_tt{suffix}"
            mappings.extend(f"{scope}{suffix} = {loc_key}" for scope in ("global", "first", "third"))
            strings[loc_key] = translation
        definitions.append(block(name, *mappings))
    return definitions, strings


def localization(event_list, effect_strings):
    strings = dict(effect_strings)
    for number, event in enumerate(event_list, 1):
        key = f"{NAMESPACE}.{number}"
        strings.update({f"{key}.title": event.title, f"{key}.desc": event.description,
                        f"{key}.historical_info": event.historical_info})
        strings.update({f"{key}.{letter}": option.label for letter, option in zip("abc", event.options)})
    for name, (title, description) in OBJECT_TEXT.items():
        key = obs(name)
        strings[key] = title
        strings[f"{key}_desc"] = description
    for name, action, active in (
        ("nocturnal_crackdown", ("Organize night patrols", "组织夜间巡查"), ("Organizing night patrols", "正在组织夜间巡查")),
        ("salon_surveillance", ("Monitor coffeehouses", "监视咖啡馆"), ("Monitoring coffeehouses", "正在监视咖啡馆")),
        ("enforce_tobacco_ban", ("Enforce the tobacco ban", "执行禁烟令"), ("Enforcing the tobacco ban", "正在执行禁烟令")),
    ):
        strings[obs(f"{name}_action")] = action
        strings[obs(f"{name}_active")] = active
    current = "[SCOPE.sCountry('actor').GetCurrencyValue('stability')|2%]"
    contribution = "[SCOPE.sCabinet('cabinet').GetEffectiveSkillOnlyEffect]"
    balance = "[SCOPE.sCountry('actor').GetCurrencyBalance('stability')|+=2]"
    months = "[SCOPE.sCountry('actor').GetCurrencyMonthsToMax('stability')]"
    progress = obs("enforce_tobacco_ban_action_progress")
    strings[progress] = (current, current)
    strings[progress + "_wordier"] = (f"[stability|e]: {current}", f"[stability|e]：{current}")
    strings[progress + "_long_wordier"] = (f"@stability! #W {current}#!", f"@stability!#W {current}#!")
    strings[progress + "_tooltip"] = (
        f"Enforcing the ban adds {contribution} @stability! [stability|e] each month. "
        f"Total monthly change: {balance}\n"
        f"Months to maximum stability: #W {months}#!",
        f"执行禁烟令每月提供{contribution}@stability![stability|e]，每月总变化为{balance}。\n"
        f"还需#W {months}#!个月才能达到上限。")
    for name in ("java_coffee_estate", "enlightenment_coffeehouse", "tea_road_caravanserai"):
        strings[obs(f"{name}_maintenance")] = OBJECT_TEXT[name][0]
    strings["sol_obs_commutation_act_not_passed_tt"] = (
        "The Commutation Act has not yet passed", "《减税法案》尚未通过")
    strings["STATIC_MODIFIER_NAME_sol_obs_commutation_act_mod"] = OBJECT_TEXT["commutation_act"][0]
    strings["STATIC_MODIFIER_DESC_sol_obs_commutation_act_mod"] = (
        "Lower tea duties have brought more business into legal markets.", "茶税降低后，更多茶叶交易回到了合法市场。")
    return strings


def generated_files(header):
    event_list = events()
    effect_loc, effect_strings = effect_localization()
    scripts = {
        f"in_game/events/{STEM}.txt": [f"namespace = {NAMESPACE}", *(
            render_event(number, event) for number, event in enumerate(event_list, 1))],
        f"{COMMON}/estate_privileges/SOL_obs_privileges.txt": privileges(),
        f"{COMMON}/government_reforms/SOL_obs_reforms.txt": reforms(),
        f"{COMMON}/building_types/SOL_obs_buildings.txt": buildings(),
        f"{COMMON}/cabinet_actions/SOL_obs_cabinet_actions.txt": cabinet_actions(),
        f"{COMMON}/parliament_issues/SOL_obs_parliament_issues.txt": [parliament_issue()],
        f"{COMMON}/scripted_effects/SOL_obs_historical_effects.txt": effects(),
        f"{COMMON}/effect_localization/SOL_obs_historical_effect_loc.txt": effect_loc,
        "main_menu/common/static_modifiers/SOL_obs_historical_modifiers.txt": [
            block("sol_obs_commutation_act_mod", inline("game_data", "category = country"),
                  "trade_sea_efficiency = 0.10", "global_merchant_capacity_modifier = 0.10")],
    }
    files = {path: (header + "\n\n".join(parts) + "\n").encode("utf-8-sig")
             for path, parts in scripts.items()}
    strings = localization(event_list, effect_strings)
    for index, language in enumerate(("english", "simp_chinese")):
        path = f"main_menu/localization/{language}/{STEM}_l_{language}.yml"
        lines = [f"l_{language}:", *(f" {key}: {json.dumps(value[index], ensure_ascii=False)}"
                                    for key, value in strings.items())]
        files[path] = ("\n".join(lines) + "\n").encode("utf-8-sig")
    files.update(art.payloads(art.HISTORICAL))
    return files
