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

    return (
        Event(("New Cargo at the Wharves", "港口的新货物"),
            {
                "coffee": (
                    "A torn sack on the wharf has afforded our porters their first sight of coffee. The pale beans "
                    "looked so worthless that the men swept quite a few into the gutter before the owner came running "
                    "from the scales.\\n\\n"
                    "He has since set up a brazier beside the customs shed. Drawn by the smell of roasting beans, "
                    "several shopkeepers from the capital have stayed to taste the brew and gone home with samples "
                    "sewn into their purses.",
                    "码头上，一袋货物突然裂开，浅绿色的豆子撒了一地。搬运工从没见过咖啡豆，"
                    "看颜色以为是些不值钱的东西。等货主从磅秤旁边跑过来，他们已经把不少豆子扫进了排水沟。\\n\\n"
                    "货主干脆在海关的棚子旁架起炭炉，烘起了咖啡豆。几位从首都来进货的店主闻到香味，"
                    "停下来尝了尝煮好的咖啡。临走前，他们各要了一把豆子，仔细地缝进了钱袋里。",
                ),
                "tea": (
                    "After a long and stormy passage, the stench of the bilge sent the buyers back up the ladder. A "
                    "merchant cut through the matting of a chest and showed them the thin metal lining that had kept "
                    "his tea dry.\\n\\n"
                    "A kettle was borrowed from the galley. By the time the customs clerk came aboard, the "
                    "shopkeepers of the capital were passing a bowl from hand to hand and comparing the leaves spread "
                    "upon the lid.",
                    "商船在海上颠簸了好几个星期，刚靠岸，买家就急着下去看货，结果被舱底的臭气熏得顺着梯子退了回来。"
                    "一位商人割开茶箱外的草席，指给大家看里面那层薄薄的金属衬里。箱里的茶叶一点也没受潮。\\n\\n"
                    "有人从船上的厨房借来一把水壶。海关的办事员登船时，从首都来的几位店主正传递着一碗茶，"
                    "轮流品尝，还把泡开的叶子摊在碗盖上，仔细比较大小和颜色。",
                ),
                "tobacco": (
                    "A ship lately arrived has brought great rolls of tobacco, so tightly twisted that the customs "
                    "men entered them at first among the cordage. The master cut a slice from one and offered it to "
                    "the pilot for his pipe.\\n\\n"
                    "Before the cargo was weighed the tale had reached the capital. The ship's boy now sits astride a "
                    "coil on the quay, cutting samples for the visiting shopkeepers with the broad knife he uses on "
                    "the rigging.",
                    "刚进港的商船上堆着一大卷一大卷的烟草，烟叶拧得太紧，海关人员起初把它们全登记成了缆绳。"
                    "直到船长从一卷上切下薄薄一片，递给领航员装进烟斗，大家才看清那是什么。\\n\\n"
                    "货还没过秤，这件事就传到了首都。几位店主特地赶到码头来看货。"
                    "船上的小水手正跨坐在一盘烟草上，拿着平时割缆绳的宽刃刀，给他们一人切下一片样品。",
                ),
            }[good],
            "burghers", ("has_ports = yes", f"{hot} < 0.45",
                        "capital ?= { is_land = yes has_owner = yes }"),
            (Option(("Let us see what the city makes of it.", "那就看看大家喜不喜欢吧。"), (heat,)),)),
        Event(("A Novelty at Court", "宫廷的新时尚"),
            {
                "coffee": (
                    "Rehearsing for the next feast, the steward found a servant carrying a steaming copper pot in the "
                    "procession of the sweetmeats. Young courtiers had engaged a foreign cook to prepare coffee in "
                    "the manner of his country.\\n\\n"
                    "The master of ceremonies called a halt. His book gives the precedence of every officer bearing "
                    "dishes to the high table. The coffee bearer has now passed them all and stands at the very steps "
                    "of the dais.",
                    "宫廷总管正在为下一场宴会排练上菜的顺序，发现端甜点的队伍里有个侍从提着一把冒热气的铜壶。"
                    "几位年轻的廷臣请来一名外国厨师，让他照家乡的做法煮了一壶咖啡。\\n\\n"
                    "礼仪官连忙叫停了排练，翻开手里的礼仪手册。给主桌上菜的人谁先走、谁跟在后面，"
                    "书里都写得很清楚。等他抬起头，提咖啡壶的侍从已经走到了所有人前面，正站在主桌前的台阶下。",
                ),
                "tea": (
                    "The porcelain bowls presented to our court have at last found a use. The younger ladies of the "
                    "household gather each afternoon in a deep window recess, taking turns to prepare the tea.\\n\\n"
                    "Yesterday an elderly noblewoman arrived in the midst of this little ceremony. By long custom she "
                    "takes precedence over every lady present. There was some embarrassment when she found the "
                    "youngest of them seated at the head of the table, kettle in hand.",
                    "前些日子送到宫廷的那套瓷碗终于派上了用场。每天下午，"
                    "几位年轻的宫廷女官都会搬来椅子，围坐在大厅一角的窗边，轮流给大家泡茶。\\n\\n"
                    "昨天，一位年长的贵妇恰好在她们喝茶时走了进来。按照宫廷礼节，她的座次排在屋里所有人之前。"
                    "大家一时有些尴尬。坐在主位上的是她们当中年纪最小的姑娘，手里还提着一壶滚烫的水。",
                ),
                "tobacco": (
                    "A little gold box has made the round of our court, passing from one embroidered cuff to the next "
                    "during the long wait for an audience. It contains tobacco ground as fine as flour and scented "
                    "with oil of roses.\\n\\n"
                    "Young courtiers have taken to offering a pinch to their neighbours. At yesterday's reception a "
                    "foreign envoy had just unfolded his credentials when a prodigious fit of sneezing overtook the "
                    "entire front rank of the nobility.",
                    "廷臣们在大厅里等候接见，已经站了很久。有人从绣花的袖口里摸出一只小金盒，递给身边的朋友。"
                    "没过多久，盒子就传了一圈。里面装着磨得像面粉一样细的鼻烟，打开盖子就能闻到一股玫瑰油的香味。\\n\\n"
                    "年轻的廷臣最近很喜欢请身边的人也捏上一小撮。昨天的接见仪式上，"
                    "外国使节刚刚展开国书，站在最前排的贵族就一个接一个打起了喷嚏，好半天都没能停下来。",
                ),
            }[good],
            "nobles", (f"{hot} < 0.45",),
            (Option(("Introduce it at court.", "在宫廷中引入这种新风尚。"), (stance_up, innovative)),
             Option(("The court has its own traditions.", "宫廷有宫廷的规矩，别搞这些花样。"),
                    ("add_government_power = government_power_extreme_bonus", satisfaction("nobles", "penalty"),
                     traditionalist)))),
        Event(("The Physicians' Debate", "医生的争论"),
            {
                "coffee": (
                    "An eminent physician has published an account of a scholar restored to his studies by a daily "
                    "draught of coffee. Formerly overcome by sleep after supper, the fellow now reads by lamplight "
                    "until the first stirrings of the household.\\n\\n"
                    "A reply from a rival physician has appeared in the booksellers' stalls. Appended to it is a bill "
                    "for repeated visits to the very same scholar, who has lately sought relief from a most obstinate "
                    "wakefulness.",
                    "城里一位名医最近印了本小册子，用一位学者的经历来说明咖啡的好处。过去，这位学者吃完晚饭就犯困，"
                    "书上积了厚厚一层灰。自从开始每天喝咖啡，他常常在灯下读到天亮，听见家人起床才合上书。\\n\\n"
                    "没过几天，书店里就摆出了另一位医生写的小册子，专门反驳这位名医。"
                    "最后一页附了一张出诊账单，病人正是那位勤奋的学者。医生接连上门好几次，治的都是失眠。",
                ),
                "tea": (
                    "Tea has found its way into the learned disputes of our physicians. One doctor publicly exhibited "
                    "the greasy remains of a supper and showed how readily a little hot tea carried the fat from the "
                    "sides of the dish.\\n\\n"
                    "His account of the benefits to the stomach met with great applause until a colleague sent for a "
                    "second dish and a jug of plain hot water. Several irreconcilable accounts of the experiment are "
                    "now in circulation.",
                    "一位医生把昨晚吃剩的菜端到众人面前，盘子边上凝着一圈油脂。他往盘里倒了点热茶，"
                    "轻轻一晃，油脂就顺着盘沿滑了下来。接着，他向大家解释了饭后喝茶对肠胃的好处。\\n\\n"
                    "掌声还没停，另一位医生就请人再拿一个沾满油脂的盘子来。他也准备了一把壶，"
                    "壶里只装了热水。关于接下来发生的事，城里已经传出了好几种说法，谁也说服不了谁。",
                ),
                "tobacco": (
                    "An apothecary has hung a painting of the tobacco plant in his window, with a list of the many "
                    "infirmities for which a celebrated physician prescribes its smoke. The leaves in his jars have "
                    "sold so briskly that he has taken on another apprentice.\\n\\n"
                    "Another physician has published observations upon the pale faces, trembling hands and unsettled "
                    "stomachs of habitual smokers. His principal subjects were the young men employed in the "
                    "preparation of the first doctor's remedy.",
                    "一家药店在橱窗里挂出了烟草植株的画像，旁边列出了一长串病名。按照一位名医的说法，"
                    "吸几口烟就能治疗这些病。店里几罐烟叶卖得飞快，药剂师又雇了一名学徒。\\n\\n"
                    "另一位医生最近发表了对长期吸烟者的观察记录。他发现，这些人经常脸色苍白，双手发抖，"
                    "还总是胃里不舒服。报告里提到次数最多的几个年轻人，正是每天给那位名医加工烟叶的学徒。",
                ),
            }[good],
            "clergy", (f"{hot} < 0.50",),
            (Option(("Sounds promising—surely better than drinking all day.", "听起来不错，反正总比整天喝酒强。"), (stance_up,)),
             Option(("Better heed the warnings for everyone's health.", "为了健康着想，还是听从警告吧。"), (stance_down,)))),
        Event(("Outflow of Coin", "资金外流"),
            {
                "coffee": (
                    "Our money changers do a brisk trade sorting out the heaviest silver pieces for the coffee "
                    "merchants. Dealers abroad accept the coin by weight and make scant allowance for wear in "
                    "circulation.\\n\\n"
                    "As no coffee grows on our soil, each fresh order sends another bag of good silver over the "
                    "frontier. The collectors of our revenues now complain that scarcely a piece comes into their "
                    "hands upon which the full rim can still be seen.",
                    "最近，钱币兑换商多了一笔好生意。每天都有咖啡商带着一袋袋银币上门，"
                    "请他们用天平挑出分量最足的那些。国外的卖家收钱只看重量，银币磨掉了多少，买家就得补上多少。\\n\\n"
                    "我国种不出咖啡，商人每下一笔新订单，就有一袋足重的银币流到国外。"
                    "税务官抱怨说，现在收到的银币摊开来摆满一桌，连一枚边缘花纹完整的都很难找出来。",
                ),
                "tea": (
                    "Our tea merchant is among the best customers for our fine cloth. For many years a few bales of "
                    "woollens sufficed to settle his account. Since tea came into favour in our towns, the balance "
                    "has turned very much to his advantage.\\n\\n"
                    "Our soil yields none of the leaf. At the last fair he took away his customary load of cloth, "
                    "together with a strongbox of silver so heavy that it broke the axle of his cart.",
                    "常来我国卖茶的那位商人，也是本地高级毛料的大买家。过去，几包呢绒就能抵清一整批茶叶的货款。"
                    "自从城里流行起喝茶，我们向他买的茶叶越来越多，卖给他的布料却没增加多少。\\n\\n"
                    "国内没有地方出产茶叶。上次集市散场时，茶商照常装走了一车布料，"
                    "剩下的货款用白银结清，装了满满一箱。搬运工刚把箱子抬上车，车轴就被压断了。",
                ),
                "tobacco": (
                    "Though we grow no tobacco, the cutting of the leaf and the grinding of snuff now employ many of "
                    "our people. The mills along the river work late into the night to fill the orders of the town "
                    "dealers.\\n\\n"
                    "Their owners pay the hands in small copper coin. For the purchase of leaf abroad they require "
                    "silver, and our mint master reports that merchants are offering the silversmiths a better price "
                    "for bullion than he can give.",
                    "我国虽然不种烟草，却有不少人靠切烟丝和磨鼻烟养家。为了按时交付城里商人订购的那批货，"
                    "河边的磨坊一直忙到深夜，住在对岸的人躺在床上都能听见磨盘转动的声音。\\n\\n"
                    "磨坊主用小额铜币给工人发工资，到国外买烟叶却得付白银。铸币厂的主管报告说，"
                    "烟草商人也开始向银匠收购银块，出价比铸币厂能给的最高价还高。",
                ),
            }[good],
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
            {
                "coffee": (
                    "The iron pan in which the grocer roasts coffee has hung cold above the hearth for a week. Word "
                    "that he had found a little stock in a bin brought a crowd to his door before he could put a "
                    "light to the kindling.\\n\\n"
                    "So dear were the beans by the time the shutters came down that the journeymen from a "
                    "neighbouring workshop pooled their breakfast money. Their purchase scarcely covered the bottom "
                    "of the mill.",
                    "杂货店里烘咖啡豆的铁锅在炉子上挂了整整一星期，一直是凉的。今天早上，"
                    "店主从一只储物箱底下翻出了一点存货。消息传开时，他连引火的木屑都还没点着，店门口就挤满了人。\\n\\n"
                    "到了傍晚快关店时，咖啡豆的价钱还在不断上涨。附近作坊的几个工匠把各自吃早饭的钱凑在一起，"
                    "合伙买了一份。把豆子倒进咖啡磨里，连底都没盖严。",
                ),
                "tea": (
                    "In the tea merchants' lane the custom was to brew a pinch of each variety for prospective "
                    "buyers. So little tea remains here that the shop boys now show the dry leaf through the glass of "
                    "a stoppered bottle.\\n\\n"
                    "Yesterday a woman who takes in washing brought her usual copper coins to the counter. Since her "
                    "last visit the price had risen beyond her means. She left with a paper of sweepings from the "
                    "scales.",
                    "在茶商聚集的那条街上，顾客以前可以把店里每种茶都尝一遍再决定买哪种。现在存货少得可怜，"
                    "店员只肯从架子上取下玻璃瓶，隔着玻璃给人看一眼干茶叶，连瓶塞都舍不得拔。\\n\\n"
                    "昨天，一位靠替人洗衣服为生的妇女照常带了几枚铜币来。才隔了几天，"
                    "柜台上的茶她已经一样都买不起了。最后，店员把秤盘上剩的茶末扫到纸上，给她包了一小包。",
                ),
                "tobacco": (
                    "So scarce has tobacco become that a plug which once lasted a labourer a week now sells for the "
                    "better part of his day's wages. One pipe goes round a tavern table until the bowl is too hot to "
                    "hold.\\n\\n"
                    "This morning an angry crowd detained a pedlar whose wares seemed remarkably cheap. The beadle "
                    "emptied his pouch upon a drumhead. Beneath a thin dressing of good tobacco lay a handful of "
                    "chopped cabbage leaves.",
                    "烟草越来越难买了。过去够一名工人抽上一个星期的烟砖，现在得花掉他一天的大半工钱。"
                    "酒馆里，一桌人轮流抽同一支烟斗，传到最后，斗钵已经烫得拿不住了。\\n\\n"
                    "今天早上，一群气愤的顾客围住了一个小贩。他卖的烟丝价格低得出奇。"
                    "治安员把他袋里的东西倒在鼓面上，拨开薄薄一层好烟丝，底下露出了一把切碎的卷心菜叶。",
                ),
            }[good],
            "peasants", (f"sol_obs_display_market_demand_{good} > 0",
                         f"sol_obs_display_market_fulfillment_{good} < 0.45", f"{hot} >= 0.15"),
            (Option(("Fund emergency purchases to steady the market.", "由国库出资采购，稳住市场供应。"), (gold_down,)),
             Option(("If it is out of stock, perhaps they can do without.", "既然买不到，正好趁机戒了吧。"),
                    (stance_down, satisfaction("peasants", "penalty")))), seen_years=15),
        Event(("Boom in the Producing Regions", "产区的抢购潮"),
            {
                "coffee": (
                    "The berries high on our coffee trees are still green, yet buyers from abroad have already ridden "
                    "through the plantations with bags of earnest money. Some growers have received more in advance "
                    "than the whole of last year's crop brought them.\\n\\n"
                    "In the drying yards a foreign factor has chalked his mark on the paving stones. The dealers "
                    "supplying our towns have ridden up from the plain to find even the space reserved for the next "
                    "picking bespoken.",
                    "咖啡树高处的果子还是青的，外国买家已经带着一袋袋订金，骑马穿过了种植园。"
                    "有些种植户光是这次预收的货款，就超过了去年一整年卖咖啡的收入。\\n\\n"
                    "一名外国商行的采购员蹲在晾晒场上，用粉笔在石板上画下自家的标记。"
                    "给国内各城镇供货的商人从平原一路骑马赶来，发现连留给下一批果子晾晒的那块空地都让人订走了。",
                ),
                "tea": (
                    "At the first spring picking, women crowd the narrow paths down from our tea gardens, carrying "
                    "baskets to the curing sheds. This year foreign buyers met them halfway and bought the tenderest "
                    "shoots on the hillside.\\n\\n"
                    "The silver paid for a single basket has set whole families to work among the bushes. In town the "
                    "dealers have opened their warehouses for the season. The scent of last year's tea still lingers "
                    "in the empty rooms.",
                    "春天采第一批茶的时候，背着茶篓的女工挤满了下山的小路。往年，"
                    "她们要一路把鲜叶送进山下的制茶棚。今年，外国买家在半山腰就拦住了她们，把最嫩的茶芽全买走了。\\n\\n"
                    "听说一篓茶能卖那么多银币，附近的种植户全家都上山采茶去了。城里的茶商也像每年这个时候一样，"
                    "敞开库房大门准备收货。空荡荡的库房里，还能闻到去年那批茶留下的香气。",
                ),
                "tobacco": (
                    "Foreign ships lie at anchor below our tobacco fields, their masters vying for first choice of "
                    "the crop. A buyer who waited last year for cured leaf has this year paid for it while it hangs "
                    "green in the sheds.\\n\\n"
                    "The growers are extending their barns with the proceeds. Our own tobacconists, who twist the "
                    "leaf into ropes for sale in the towns, have taken to buying back odd bundles from the sailors at "
                    "the water's edge.",
                    "烟田下方的河面上停满了外国商船，船长们都想抢先挑走今年最好的烟叶。"
                    "去年有位买家一直等到烟叶烤好才付钱，今年烟叶还青着，刚挂进棚子，他就付清了货款。\\n\\n"
                    "种植户用这笔钱扩建了烤烟房。给国内各城镇供货的烟草商平时都在产地收购烟叶，"
                    "搓成绳状出售。最近，他们却常常等在水边，从水手手里零零散散地买回几捆烟叶。",
                ),
            }[good],
            "burghers", (producing, f"has_global_variable = sol_obs_world_hot_countries_{good}",
                         f"global_var:sol_obs_world_hot_countries_{good} >= 3"),
            (Option(("Take our share in taxes.", "趁机多收一笔税款。"), (gold_up, burghers_down)),
             Option(("Keep more of the supply for the home market.", "引导更多货源转向国内销售。"), (stance_up,)))),
        Event(("Rise of the {venues}", "兴起的{venues}"),
            {
                "coffee": (
                    "Several coffeehouses have opened under the arcades of the market. For the price of a cup a man "
                    "may sit all afternoon within earshot of merchants newly returned from abroad, and have the "
                    "latest letters read aloud to him besides.\\n\\n"
                    "The habit has spread to the clerks of our courts. Long before the magistrate takes his seat of a "
                    "morning, the day's cases have been argued at considerable length over coffee in the square "
                    "below.",
                    "市集的拱廊下新开了几家咖啡馆。花一杯咖啡的钱就能坐上整整一个下午，"
                    "听刚从国外回来的商人聊旅途见闻。碰上有新信送到，还有人当场拆开，大声读给大家听。\\n\\n"
                    "最近，法院的书记员也成了这里的常客。每天早上，楼上的法官还没入座，"
                    "楼下广场的咖啡桌旁已经坐满了人。等到正式开庭，当天要审的案子在这里早就争论过好几轮了。",
                ),
                "tea": (
                    "The new teahouses about the market furnish their guests with writing brushes, paper and a pot of "
                    "tea for a modest sum. Farmers bringing produce to town discovered they could have a letter "
                    "written for the price of a second pot.\\n\\n"
                    "Several clerks now make a living at these tables. On market days crowds gather outside the "
                    "windows to hear them read back the grievances of entire villages before the petitions go up to "
                    "the magistrate.",
                    "市集周围新开的几家茶馆都备有纸笔，客人花不了多少钱就能坐下来喝上一壶茶。"
                    "进城卖菜的农民很快发现，只要再花一壶茶的钱，就能请人替自己写一封信。\\n\\n"
                    "现在已经有好几位抄写员靠茶馆里的生意养活自己。每到集市开张的日子，茶馆窗外就挤满了人。"
                    "写给地方法官的请愿书送出去之前，抄写员要把全村人的诉求大声读一遍，让大家听听有没有遗漏。",
                ),
                "tobacco": (
                    "About the market square several houses now let out pipes by the hour. A boy tends the brazier "
                    "and carries a live coal from bench to bench, scarcely visible at times through the blue haze "
                    "that fills the rooms.\\n\\n"
                    "Carters waiting for a return load have made these smoking parlors their own. From them the "
                    "townsmen learn where our troops are marching, down to the number of wagons requisitioned in each "
                    "village for the carriage of powder.",
                    "市集广场周围新开了几家烟馆，烟斗按小时出租。一个男孩守着炭炉，客人一招手，"
                    "他就夹起一块烧红的木炭，穿过几排长凳去帮人点烟。屋里有时烟雾浓得连他的身影都看不清。\\n\\n"
                    "等着拉货回去的车夫最喜欢来这里消磨时间。城里人只要在旁边坐一会儿，"
                    "就能听说我们的部队正往哪里行进，连沿途每个村子征用了几辆马车来运火药都能打听到。",
                ),
            }[good],
            "burghers", (f"{hot} >= 0.20",),
            (Option(("Let them be.", "随他们去吧。"), (stance_up, innovative)),
             Option(("Issue licenses and collect the fees.", "颁发营业许可，顺便收点费用。"), (gold_up, power_down)),
             Option(("Crack down on these noisy gatherings.", "把这些聚众闲聊的场所管起来。"),
                    ("add_stability = stability_mild_bonus", burghers_down, traditionalist)))),
        Event(("Moral Criticism", "道德批评"),
            {
                "coffee": (
                    "A sermon much repeated in our towns concerns the hour a craftsman loses every morning over his "
                    "coffee. The preacher reckons that in a year a devout man might have shod all the barefoot "
                    "children of his parish in the time thus squandered.\\n\\n"
                    "The guild of shoemakers took particular offence. At its last assembly the wardens read out the "
                    "names of the widows of their fellows who earn their bread by roasting and selling coffee.",
                    "最近，许多城镇都在谈论一场布道。讲道的人算了一笔账，一名工匠每天早上要花一小时喝咖啡。"
                    "把一年里这样浪费的时间加起来，够他给当地所有光脚的孩子各做一双鞋。\\n\\n"
                    "制鞋行会的成员听了这番话尤其气愤。上次集会时，行会负责人当众念了一长串名字。"
                    "名单上的女人都是已故鞋匠的妻子，丈夫去世后，她们就靠烘焙和出售咖啡豆维持生计。",
                ),
                "tea": (
                    "A preacher much esteemed among the poor now displays a painted tea jar in the pulpit. He tells "
                    "of the family that pawned its winter bedding to entertain the neighbours in the style of their "
                    "richest neighbour.\\n\\n"
                    "The jar is a fine piece of work. Its maker, a warden of the potters' guild, sat among the "
                    "congregation with his apprentices. Within the week every stall selling his wares had acquired "
                    "the unflattering name of the pawnbroker's shop.",
                    "一位深受穷人敬重的传教士把一只彩绘茶罐带上了讲坛。他告诉大家，"
                    "有户人家为了像街上最有钱的邻居那样请大家喝茶，把过冬用的被褥都送进了当铺。\\n\\n"
                    "那只茶罐做得很精美，制作者是陶工行会的一位负责人。讲道那天，他就带着几个学徒坐在台下。"
                    "还没到周末，市集上所有出售他家陶器的店铺就都有了同一个绰号——当铺。",
                ),
                "tobacco": (
                    "On the day appointed for alms a preacher gathered up the broken pipes littering the steps of the "
                    "poorhouse. Holding them aloft, he reckoned aloud how many loaves of bread had gone up in smoke "
                    "since his last visit.\\n\\n"
                    "The sermon has deeply offended the makers of clay pipes in a neighbouring street. The poorhouse "
                    "itself has long been in the habit of binding out its orphans to the master potters of that very "
                    "street.",
                    "发放救济的那天，一位传教士把散落在救济院台阶上的碎烟斗捡了起来。他把这些碎片高高举过头顶，"
                    "当着大家的面算了算，从上次来这里到现在，他们花在烟草上的钱原本能买多少个面包。\\n\\n"
                    "这番话传到隔壁街上，做陶烟斗的工匠们都很生气。多年来，"
                    "救济院一直把收养的孤儿送到这条街上当学徒。跟救济院签学徒合同的，正是这些教孩子们做烟斗的陶工。",
                ),
            }[good],
            "clergy", (f"{hot} >= 0.30",),
            (Option(("The preachers have a point.", "布道者说得有道理。"),
                    (satisfaction("clergy", "bonus"), burghers_down,
                     change_societal_value("spiritualist_vs_humanist", "minor", "left"))),
             Option(("It is an honest trade; leave them alone.", "这只是正当生意，没什么可指责的。"),
                    (satisfaction("burghers", "bonus"), clergy_down,
                     change_societal_value("spiritualist_vs_humanist", "minor", "right"))),
             Option(("Use the outcry to cool the craze.", "借这个机会给这股风潮降降温。"), (stance_down,)))),
        Event(("Smuggling Under Restrictions", "管制下的走私"),
            {
                "coffee": (
                    "Since the restrictions on coffee took effect, bakers in one quarter of the capital have profited "
                    "handsomely by hiring out their ovens after dark. The smell of roasting beans hangs about the "
                    "lane until the first loaves go in at dawn.\\n\\n"
                    "An apprentice brought the matter to the notice of the watch. He could name the night each "
                    "inspector made his rounds, for it fell to him to put the man's money under a loaf.",
                    "自从限制咖啡交易的规定生效，首都一条街上的面包师靠着夜间出租烤炉赚了不少钱。"
                    "每到天黑，巷子里就飘起烘烤咖啡豆的香味，直到天亮第一批面包送进炉子，味道才慢慢散去。\\n\\n"
                    "一个学徒把这件事报告给了巡夜队。他能准确说出每个检查员会在哪天晚上来巡视。"
                    "每次有人要来，师傅都会交给他一笔钱，让他把钱藏在一块面包下面。",
                ),
                "tea": (
                    "Under the new restrictions a chest of tea seldom passes the town gate. The loads of firewood "
                    "brought in each morning, however, seem to find an extraordinary number of willing buyers even in "
                    "the heat of summer.\\n\\n"
                    "A cart overturned yesterday and several neatly wrapped packets of tea slipped from the hollow "
                    "billets. Each bore a dab of coloured wax. The carter's account book records a payment to the "
                    "gatekeeper for every packet so marked.",
                    "新的限制措施生效后，守卫很少再看到有人运整箱茶叶进城。"
                    "倒是每天早上送进城的木柴格外抢手，哪怕在一年中最热的那几天，也有不少人等在城门口买柴。\\n\\n"
                    "昨天一辆柴车翻了，几包裹得严严实实的茶叶从掏空的木头里滑了出来。每包茶上都点了一滴彩色的蜡。"
                    "车夫的账本上写得很清楚，每运进一包带蜡印的茶，守门人就能分到一笔钱。",
                ),
                "tobacco": (
                    "Our restrictions on tobacco have proved a boon to the secondhand clothes dealers. Coats of "
                    "astonishing weight come in from the country, their linings quilted from collar to hem with the "
                    "finest cut leaf. A tailor can empty and resew a coat in an hour.\\n\\n"
                    "The inspector of the district has lately acquired a fine new winter cloak. According to the "
                    "tailor's testimony it was the customary payment for a full season's passage through the gates.",
                    "烟草管制让旧衣商做起了一笔好生意。从乡下送来的外套重得出奇，拆开衬里，从衣领到下摆，"
                    "每个夹层里都塞满了上好的烟丝。熟练的裁缝只用一个小时就能取出烟丝，把衣服重新缝好。\\n\\n"
                    "负责检查这个街区的官员最近穿上了一件做工精细的厚斗篷。裁缝作证说，"
                    "他们每季都得送上这样一件衣服。送过之后，运旧衣的车整个季度都能顺利通过城门。",
                ),
            }[good],
            "burghers", (f"sol_obs_display_policy_{good} = -1", f"{hot} >= 0.15"),
            (Option(("If it cannot be enforced, lift the restrictions.", "既然管不住，干脆取消限制吧。"), (ignore, power_down)),
             Option(("Enforce the ban to the letter!", "严厉打击走私，绝不姑息！"), (stance_down, "add_stability = stability_mild_penalty")),
             Option(("As long as the treasury gets its cut, look the other way.", "只要国库也能分到一杯羹，就先睁一只眼闭一只眼吧。"),
                    (gold_up, "add_prestige = prestige_mild_penalty"))),
            seen_years=15),
        Event(("Popular Verses and Songs", "街头流传的歌谣"),
            {
                "coffee": (
                    "A street singer has made a small fortune with a ballad about a sleepy bridegroom who owes the "
                    "happiness of his marriage to a pot of coffee. Printers have set the words beneath a woodcut of "
                    "the wedding night, and copies hang for sale from strings across the market.\\n\\n"
                    "Our clergy have heard rather more of it than they wished. The tune belongs to a familiar hymn, "
                    "and the congregation has begun to confuse the verses.",
                    "一名街头歌手靠一首新歌赚了不少钱。歌里的新郎在新婚之夜困得睁不开眼，多亏了一壶咖啡，"
                    "婚后的日子才过得这么美满。印刷商把歌词印在描绘新婚之夜的木刻画下方，一张张挂在市集的绳子上出售。\\n\\n"
                    "神职人员最近也常常听到这首歌，尤其是在礼拜的时候。"
                    "这首歌的曲调来自一首大家从小就会唱的赞美诗。会众唱到第二段，有人就把新郎的故事唱了出来。",
                ),
                "tea": (
                    "Two singers at the fair draw crowds with a tea merchant's courtship of a potter's daughter. Each "
                    "verse ends with the girl finding some new fault in the tea, obliging her suitor to call again "
                    "the following morning.\\n\\n"
                    "The printed song has gone home in the baskets of the country girls. To the vexation of the local "
                    "clergy, the names of several respectable young men of the parish have since found their way into "
                    "the verses.",
                    "市集上，两个歌手唱起了茶商追求陶工女儿的故事，围观的人挤了好几层。"
                    "每段唱到最后，姑娘总能从茶里挑出一点新毛病，茶商只好答应第二天早上换一种茶再来。\\n\\n"
                    "乡下的姑娘们把印着歌词的纸装进篮子，带回了家。最近，当地的神职人员发现，"
                    "歌里那位茶商有了好几个不同的名字。让他们恼火的是，这些名字全都属于本地几位名声很好的年轻人。",
                ),
                "tobacco": (
                    "A ballad in praise of tobacco has travelled from the taverns to the workshops of our towns. A "
                    "soldier tells how his pipe kept him company on the march long after his purse, his boots and his "
                    "sweetheart had forsaken him.\\n\\n"
                    "The printers have given the soldier a handsome uniform and a most disreputable face. Each new "
                    "impression carries a fresh verse, and veterans gathering about the stalls can be heard hotly "
                    "disputing its authorship.",
                    "一首赞美烟草的歌从酒馆传到了城里的作坊。歌里的士兵说，行军路上，他先丢了钱袋，"
                    "接着穿破了靴子，后来连心上人也离开了他。走了这么远，只有那支烟斗还一直陪着他。\\n\\n"
                    "印刷商在歌词旁边画了个穿着漂亮军装的士兵，偏偏给他配了一张无赖的脸。歌词每重印一次就多出一段。"
                    "出售这些歌页的店铺前，老兵们围在一起，为了最新那段到底是谁写的争得面红耳赤。",
                ),
            }[good],
            "burghers", (f"sol_obs_display_hot45_share_{good} >= 0.20",),
            (Option(("Catchy enough—let them sing.", "挺有意思的，随他们唱去吧。"), ("add_prestige = prestige_mild_bonus", clergy_down)),)),
        Event(("Merchants Pool Their Orders", "商人联合进货"),
            {
                "coffee": (
                    "Until lately the innkeepers of [target_market.GetName] bought their coffee by the handful from "
                    "the grocers. A single sack would last a shop most of a season. Now a single morning's custom "
                    "will often exhaust the day's supply.\\n\\n"
                    "The innkeepers and grocers have put their seals to a common order. Each market day a carrier is "
                    "to bring the sacks to the largest inn's yard, where a sworn weigher will divide the beans among "
                    "the subscribers.",
                    "前不久，[target_market.GetName]的旅店老板还去杂货店买咖啡豆，每次只买几把，"
                    "一袋豆子够店主卖上大半个季度。现在，旅店常常光是招待早晨那批客人，就把一整天的存货用完了。\\n\\n"
                    "旅店老板和杂货商在同一份订单上盖了印。以后每逢集市开张，"
                    "运货人就把整袋的咖啡豆送到最大的旅店后院，负责过秤的人宣誓保证公平，再按各家的份额分装。",
                ),
                "tea": (
                    "The tea dealers of [target_market.GetName] have long complained of losses when a chest lies open "
                    "in a damp shop. No single inn could use up the contents before the leaf had taken on the smell "
                    "of the place.\\n\\n"
                    "As tea becomes customary for travellers, the innkeepers have met at the guildhall. They have "
                    "subscribed for regular deliveries, each chest to be divided on arrival and the shares carried "
                    "off in their own small sample tins.",
                    "[target_market.GetName]的茶商每开一箱茶都担心赔钱。店里潮气重，"
                    "茶叶放上几天就会串味。过去，哪怕是生意最好的旅店，也没法赶在茶叶变味之前用完一整箱。\\n\\n"
                    "现在，出门在外的旅客住店时都习惯要一壶茶。旅店老板们聚在行会大厅，和茶商约好定期送货。"
                    "每次一到货，大家就围着茶箱当场分茶，再拿出平时装茶样的小锡罐，把自己那份带回去。",
                ),
                "tobacco": (
                    "Outside the largest tavern in [target_market.GetName] a notice invites tobacco dealers to enter "
                    "their names in a book behind the bar. Beside each name the host sets down the weight of leaf the "
                    "subscriber expects to sell in a month.\\n\\n"
                    "Small as these entries are, together they have secured the services of a wholesale merchant. His "
                    "cutter has set up a bench in the stable yard and is sharpening the long blade for the first "
                    "delivery.",
                    "[target_market.GetName]最大的酒馆门外贴出了一张告示，"
                    "请烟草商在柜台后面的簿子上登记。老板挨个问他们一个月能卖掉多少烟叶，再把估计的重量写在每个人的名字旁边。\\n\\n"
                    "单看每一笔，谁都要不了多少货。把整页的数字加起来，就有批发商愿意定期送货了。"
                    "他雇的切烟工已经在马厩前的院子里架好了工作台，正磨着长刀，等第一批烟叶送到。",
                ),
            }[good],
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
