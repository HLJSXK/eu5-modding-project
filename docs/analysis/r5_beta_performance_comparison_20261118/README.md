# R8（R5有效UI）与本地beta：仍卡后的差异核查

2026-11-18；只比较和写分析文档，未改源码、生成、部署、启动游戏或提交。当前用户反馈：R8／回到R5仍卡；用户明确原先“R5不卡”记录错了。原工件保留，但该反馈已被纠正，不能再用R5/R6推断恢复Engel是卡顿的充分原因。此前“beta不卡”仍是用户定性反馈，同存档、playset、日期和速度未独立核实。

## 当前证据与范围

- 指定工作树 `C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project`，分支 `codex/engel-curves`，HEAD `a5760570ca0ed1bc24b4a86c6b8cf0bde2f6fa8d`；本地beta仍是 `6e8897f3a409c2bf64fb73839f26b1fcc6d85a14`，等于旧参考。没有fetch，不代表远端最新。
- 本轮开始short status 244项；R8十二条恢复manifest全部after-hash匹配。调查对实际dirty＋untracked内容取样，不以beta..HEAD代替当前源码。最终既有源码哈希复核无变化。
- [evidence.json](evidence.json)保存分支、哈希、当前最终覆盖的字面GUI闭包、相同调度与JTG覆盖证据；[changed_actual_source_inventory.json](changed_actual_source_inventory.json)列src/scripts/data原始字节差异。该列表含换行、注释、metadata和图片变化，不能把359个原始差异条目当359项运行成本。beta独有已删除路径另列JSON；排除docs/tmp/预览/site噪音。
- 复用既有两个tmp audit；旧审计的“current UI新增components引用”描述早于R5，不能当当前R8。当前后台生成文件未随R6→R7→R8变动，旧后台117/546 profile结构计数与现行生成源相符。旧1395国／13542地点／143079 pop／1450次年度refresh仅属1352.4.1、EU5 1.4.7、JTG旧存档投影，不是本次实机条件。没有本次存档及设置枚举，不给新的全世界原生次数或CPU百分比。

## 剩余有效差异与可达链

| 差异 | R8是否执行、时机与规模 | 精确来源 | 已确认／未知 |
|---|---|---|---|
| Engel tooltip专属UI | 两级附件、类型、商品datamodel均0；sol_engel_ui早返之后的完整生成体不可达 | scripts/sol_engel_ui.py:159；R8 verification.json | 不计入当前GUI成本；移除UI没有停止同名后台统计 |
| 旧商品格／箭头／hover | 已回到beta combined T/B＋status-only链；后台六槽筛选仍T/E（与beta语义不同） | scripts/sol_goods_ui.py:128；scripts/sol_substitution.py:33–49；build.py:179 | stable/JTG原有combined/status getter定义与beta无变化；不再把已去掉的components guard当现行增量 |
| 外层PP | 仍由地点／国家／HUD读取新PP缓存；每次getter保留schema/字段检查，无diet循环 | SOL_country_substitute_values.txt:716–727；JTG zz_SOL_JTG_substitution_values.txt:482；sol_engel_runtime.py:84–128 | 公式转为常量阶cache read、静态算术少；不是已测快。PP必须保留，不能随Engel显示统计一起停 |
| 原生Resolution preview | native Resolution_tooltip→GetSuccessEffect→SOL resolution.effect→every_country→gls_full_refresh_country→solve/substitution | base reference_game_files/game/in_game/gui/shared/io_tooltips.gui:676,696–697；SOL_economy_resolution.txt:46；A_SOL_economy_effects.txt:6593–6610 | resolution定义与beta相同，但其预览进入的solve工作体更重；此resolution是否在所述政治地图场景被实例化、preview展开深度／频率均未知，不能称每帧world refresh |
| native周期调度 | 月度人类及正常AI solve+apply；减频AI通常月apply、周年solve+apply；缺solve状态首次兜底。situation每月查全体国家，人类面板月更新，世界market maps一月／缺缓存、ranking一月；新局post-lobby和设置回调显式world refresh | SOL_economy_on_actions.txt:8–99,162–171；SOL_economy_situation.txt:18–40；SOL_cmm_effects.txt:335–354；A:6604 | dispatcher/situation/Resolution与beta相同；JTG无on_action/situation/resolution覆盖，继承stable入口。不是新增每帧／每日后台入口，原有每次solve工作增加 |
| JTG最终组合 | 继承A country driver/B solver；覆盖世界market刷新、panel stats、unit-spending、替代/Engel effects、profile/factor和三ready helper | zz_A_SOL_economy_effects.txt:4,7261,8387；zz_SOL_JTG_substitution.txt:1693,217550,222834；zz_SOL_JTG_substitution_values.txt:482 | 必须用stable+JTG覆盖看消费者/producer；本次已如此处理。没有声称当前实机playset已重新核实 |

表内未带完整前缀的文件均在 `src/stable/in_game/common/`；A为scripted_effects/A_SOL_economy_effects.txt；JTG文件位于对应兼容目标的同类目录。

字面ScriptValue静态闭包的新扫描：stable beta为82根/84定义，R8为100/104；stable+JTG beta为112/114，R8为130/134。两种最终组合当前均无Engel字面根、无diet getter或迭代器可达。扫描屏蔽var:/local_var:缓存名和presence/name字面量，避免同名变量被误判成函数调用。节点更多主要因PP字段拆成多个便宜getter，节点数量不表示CPU更重。此闭包只覆盖源码字面ScriptValue及其静态脚本依赖；不覆盖动态localization分派、全部原生getter、GetSuccessEffect原生展开或调度频率。因此只能排除“已查字面getter直接进入diet遍历”的路径，不能排除整个UI或引擎更新成本。暂停不再卡可优先指向推进时间时的更新，但日期／缓存变化也可使UI更新，不能据此排除UI。

## 后台三类成本：同入口，工作体不同

### 1. 地点级基础计算

A:5099–5141将资金准备拆为sol_prepare_location_funds，新增sol_pp_prepare_location。PP每地点缓存5池＋total的funds/basket和6显示字段，finalize设置schema；sol_pp_finalize_display源码含85个set_variable语句，其中条件分支是否执行依篮子值而定，不是每次实测85次。国家在原raw/solver地点遍历里增加12个funds/basket累加（A:5422、5616），末尾PP finalize（5498）。这些PP读者仍存在。

unit-spending继续复用每country/market价格支出缓存，但新增每地点/每pop-type现存profile map遍历、profile flag→ID独立分派及禁忌商品成本扣除。出处scripts/sol_substitution.py:127–194；JTG zz_A:8387。每地点该段不无条件写新的diet global-map；正常diet global写在替代收集阶段。缺location map才触发sol_diet_cache_location的额外every_pop（stable C:53079；JTG C:216878），主替代刷新通常刚建立这些map。粗结构增量为Σ地点Σpop-type(地点活跃profile数×D＋禁忌商品因子判断)，D stable117／JTG546；这是源码结构，不是native复杂度常数或当前世界总数。

### 2. 国家求解器

B_SOL_country_demand_solver.txt与beta相同，size prefilter、分类/排序、matrix、exact/approx选择机制没有本轮新增。A driver改变准备和收尾（5454–5499），并把PP聚合塞入原遍历；这不等于整个country solve成本没变，因其前面的替代输入和后面的统计已改变。月apply-only的A:5779–5814仍只遍历国土写原modifier及living-standard modifiers，不调用profile/Engel统计；与beta相同，减频AI不等于新增工作每月运行。

### 3. 替代组计算

- **每country固定／goods项**：刷新先使schema/组件失效，探测market cache，重置goods E/B/T组件、预算统计等。sol_substitution.py:379–415；JTG C:1693、2511。固定group budgets/reference quantities在生成时构造，运行时价格只参与权重/成本归一；与beta旧分配不同，身份偏好也迁移为goods weight/native零mask保留。这是经济模型变化，不只是tooltip。
- **每地点**：sol_engel_prepare_location调用资金/PP准备，按共享资金池计算经济使用的16段Engel因子（sol_engel_runtime.py:286–312；stable C:53481）；这些factor进入实际allocation，不能随显示统计关掉。
- **每实际pop**：原beta无此every_pop身份收集；当前每pop一次culture/religion/profile getter，然后独立117／546个profile if找分支，形成P×D条件规模。JTG C:2524–2534；source sol_substitution.py:421–441；sol_diet_profiles.py:261–289。是独立if，不是命中后自动停止。每pop写country-owned location-pop/profile map；collect wrapper更新population/need/daily/luxury四个实际market-keyed global map，每字段remove+add，固定8条global-map写语句/被支持pop。首次出现pop-type/profile另初始化该country全部market的四字段（8M写语句），不是每pop都重初始化。出处sol_substitution.py:273–297；stable C:11267。map bucket随后清理，不是永久给全世界每pop保留四份map。
- **每market×country活跃profile×goods**：遍历country活跃profile lists，每个profile独立D分派，实际market population>0才allocation；重用class平均与混合权重。diet factor为profile-dependent值，JTG28个非平凡factor、最宽一个381个profile比较项是旧结构计数核对，不意味着每次都执行381项。source:442–519，JTG factor_values.txt:187,399。cleanup也按活跃profile×D×country market清理临时global bucket（source:302–311；JTG C:213010）。新增global-map churn和变量数量可增加引擎记账负担，但是否广泛cache invalidation／每帧读者失效没有测量。
- **仍运行但无Engel UI消费者的显示项**：每cohort/good的sol_engel_<estate>_good累加、total copy、country target reset/publish；每country六池goods maps/lists清空、正数商品排序（最多5个非空estate/total排序体），share/bar比值与typed-map写；末尾country finalize再次every_owned_location计算三类预算、share并聚合。source:519,554,560；sol_engel_runtime.py:196–227,234–284；JTG C:219733、220266、222672、222834–222875。与PP不同，这些预算/列表在R8无字面GUI消费者，但UI移除未停算；属于当前最干净可隔离增量。无排序原生时间测量，KlogK只能是比较模型。

全世界年度负载应为Σ国家(实际solve频次×上述三类工作)＋12次月apply各国国土遍历＋实际年度世界market/maintenance/ranking等共享项，冷启动/旧档修复单列。人类／正常AI通常12次solve，减频AI通常1次，状态缺失和设置回调另加；当前存档中各类国家数、活跃profile/market及设置未知，所以本轮不复用旧世界计数硬算新百分比。

## 下一轮最小实验建议（均未实施）

1. **优先：只停止无消费者的Engel显示统计，保留PP和经济factor。** source sol_substitution.py:415、519、554、560停止country display target reset/estate观察/total复制/publish；sol_engel_runtime.py:264–276停止budget/share计算和国家聚合，保留sol_engel_funds_prepared清除职责（不能直接整块丢掉，避免切换替代开关后的旧资金误用）。保留sol_engel_prepare_location、全部经济class factors、diet collection/allocation、sol_sub_base/target/effective/solver，尤其保留sol_sub_engel_only及E/B/T/E组件与六槽筛选，也保留全部PP准备/聚合/finalize。预期少display-only per-good加写、6池reset/maps、5个可用排序体及每地点预算/share算术；为清flags的地点遍历可能保留，不能宣称整条地点遍历消失。无GUI消费者不等于这些输出没有调试用途；临时无效显示schema及恢复需明确处理。经济AST/状态对照需证明T、系数、profile buckets和PP逐项不变；同一存档相同设置一次正常同步刷新后再比较。不会故意改变经济目标，原生存档/开关生命周期仍须验证。
2. **若1仍卡，再隔离外层PP绑定成本。** 保持控件/格式/数量不变，使用该场景固定真实样本替代PP动态绑定，保留所有后台PP计算；country/local/HUD一致替换，避免隐藏内容冒充提速。区分读取/原生失效与后台写入；日期更新也可能触发UI。不是先停PP缓存。必须先确定场景样本，本轮未准备或实施。
3. **若后台仍指向identity路径，做等价分派实验或原生按刷新观测。** 当前P×D独立if和活跃profile×D是明确结构增量；改为可停止/层级分派须证明每个profile与零mask、所有target及未知身份结果不变。直接关diet/substitution会改变T/系数/需求，可能触发world重算和存档经济反馈，只能是较粗路径诊断，不能把它当纯开销A/B。先记录时间戳对应月pulse/AI周年/一月/设置回调，原生计时缺失前不宣称某getter重。

目前确认的是：R8仍有大量beta后新增后台工作、旧商品新增UI guard已撤、字面缓存getter不直达diet循环、入口频率没有源码层面新增。不能确认唯一卡顿原因；Engel专属UI并非复现本次卡顿的必要条件。R5复测结论纠正了原先对照，不代表新源码修复。下一步应先取第一项可恢复实验的具体范围，得到实施授权后再行动。
