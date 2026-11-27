# beta → 当前：完整源码覆盖矩阵

2026-11-18。只读源码审计；本工件不修改生产代码、不运行测试或生成、部署、游戏。比较本地 beta `6e8897f3a409c2bf64fb73839f26b1fcc6d85a14` 与实际 dirty/untracked 工作树，非仅 beta..HEAD。实际工作树 `C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project`，分支 `codex/engel-curves`，HEAD `a5760570`。

以下路径相对实际工作树。①地点级基础计算；②国家求解器；③替代组计算。UI、调度和输入变更是边界说明，不建立第四性能类别。此表为静态覆盖及计时入口线索，不是native成本测量。R5“不卡”旧记录已被用户纠正；R9/R10诊断未解决卡顿。

| 模块／归属 | beta→当前实际差异 | 触发与维度 | R9/R10状态 | profile入口与源码证据 |
|---|---|---|---|---|
| 地点资金准备／① | 原资金计算拆出 sol_prepare_location_funds，提前到替代前；新增PP准备，资金本身多为迁移原语句 | 经济refresh，每地点；已有funds marker避免重复准备 | 生效 | stable scripted_effects/A_SOL_economy_effects.txt:5099–5141；scripts/sol_economy_effects_source.py；A self与prepare调用 |
| 地点PP缓存／① | 新增五池＋total funds/basket及显示字段；国家累计与finalize | 每地点准备、原raw/solver地点遍历累计、国家末尾 | producer和values保留；动态PP UI移除 | A:5135,5422,5458,5498,5616；scripts/sol_engel_runtime.py:95–130；JTG C:217400,217464 |
| 地点支出／① | 仍复用原country/market价格缓存；新profile map遍历、分派及禁忌支出扣除；缺map兜底every_pop | 地点×pop-type×活跃profile；缺缓存另收集 | 生效 | scripts/sol_substitution.py:127–194；JTG zz_A:8387；diet cache JTG C:216789 |
| 国家solver core／② | B与beta相同；分类、排序、矩阵、exact/approx、size gate策略没有新增 | 原国家solve与既有分类维度 | 原样生效 | B_SOL_country_demand_solver.txt；A:5454–5499,5505；B self独立于前后准备 |
| 国家driver／按内容①②③ | savings pressure提前到替代前；PP reset/accumulate/finalize与Engel finalize新增；改变solver输入而非新增core算法 | 每经济refresh；原地点遍历 | 生效 | A:5454–5499；不把整个A self都称solver core |
| 替代初始化／③ | 原market缓存/七类聚合→profile导向pipeline，新增schema失效、E/B/T组件重置等 | 每country refresh，goods和market维度 | 生效 | scripts/sol_substitution.py:379–415；JTG C:1693起 |
| 身份收集／③ | beta无当前every_pop身份收集；新增culture/religion/profile getter及独立profile分派；位置map和market-keyed global bucket写 | 每实际pop×D，D stable117/JTG546；首次profile额外market初始化 | 生效 | source:273–311,421–441；scripts/sol_diet_profiles.py:261–289；JTG C:2525附近 |
| allocation／③ | 固定reference budget、profile factor、价格归一、Engel经济factor取代旧allocation | market×country活跃profile×goods/group，独立D条件分派 | 生效 | source:442–520；factor values/profile values与C分别计时；C不能全部归文化查询 |
| Engel经济曲线／③ | 新五资金池、三类、16段factor进入实际需求分配 | 每地点准备，之后market/cohort混合使用 | 生效 | scripts/sol_engel_runtime.py:304–347；JTG C:217620起 |
| E/B/T与six-slot／③ | combined T/B保持经济输出；新增E累加、E/B与T/E系数；后台six-slot筛选语义与beta不同 | 每cohort/good、每country good、筛选槽 | E仍计算；R9仅停专属display观察累加与total copy | source:514–555；R9并非全部Engel统计停止 |
| 临时map清理／③ | 新profile bucket按活跃profile×D×market清除；location缓存及legacy清理另外处理 | refresh尾部，disabled/migration冷路径 | 生效 | source:302–311；非永久每pop四份world map，也非零成本 |
| Engel显示统计／③ | beta无当前专属预算/排序模块；R8有预算、goods排序与显示aggregate | 正常refresh曾有cohort/good、goods排序、location finalize | R9停实际预算/排序；stub仍删marker，finalize仍每owned land location invalidate | scripts/sol_engel_runtime.py:199–213；JTG C:219679；停止非零成本 |
| Engel GUI | beta无新Engel专属tooltip；当前完整类型生成体被早返屏蔽 | GUI getter可达性 | R10全部移除 | scripts/sol_engel_ui.py:159–163；旧R8 UI闭包不能直接报告为现行 |
| 原商品GUI与PP GUI | beta本已有商品替代、完整PP及四区HUD；商品combined/status恢复；PP动态bindings移除 | GUI动态读取，实际频率由引擎决定 | 动态PP去掉，producer/values保留 | stable in_game/gfx/map/map_modes/SOL_map_modes.txt:55–66静态default颜色/diagnostic tooltip；未引用getter定义不等于运行 |
| 初始化/年度world market/ranking/monthly apply | 忽略EOL后stable经济on_action、situation、Resolution、settings callbacks无功能diff；原调度进入更重工作体 | startup/settings world refresh；年度markets/ranking；human正常月solve；减频AI年度solve但月apply | 原有入口生效 | A:273,5779,6593；JTG zz_A:4,7261；SOL_economy_on_actions.txt等；apply-only无新增diet链 |
| Resolution preview/通用action | beta已有Resolution→full refresh链；定义无功能diff，预览可能进入更重工作体 | native preview实例化/展开频率未知 | 场景可达性未知 | A:6593及原Resolution定义；不能声称新增每帧world refresh或零成本 |
| identity/native modifiers | 新target-resolved REPLACE将非零native偏好迁到SOL weight，保留零mask与无关字段；新weight types/source对象 | 原生modifier系统及profile getter/factor consumer | 生效；engine内部成本未测 | scripts/sol_diet_profiles.py:108–120,299–300；scripts/gen_sol_weight_modifiers.py:15–25,101–104 |
| target最终覆盖 | stable+JTG继承A driver/B core；JTG覆盖world maps、panel、unit spending、C与profile/factor；其余target不等于当前组合 | 活跃playset覆盖决定实际定义 | 当前重点stable+JTG | JTG zz_A:4,7261,8387；JTG C的REPLACE根；compiled alias行不能按固定偏移硬贴 |
| data预算与分组 | 忽略EOL后goods weights、quantity、JTG groups/pop baskets相对beta无内容变化；新增Engel config；algorithm字段A→market_price_budget | 生成后经济参数；Python文件本身不计游戏运行 | 当前生成产物生效 | git diff --ignore-space-at-eol beta -- data仅Engel config、substitute_groups及两个索引 |
| subsistence | subsistence 1→0.9，非循环结构新增 | native经济输入与后续经济反馈 | 生效；成本未测 | stable loading_screen/common/defines/SOL_food_defines.txt:1–5；不夸大为CPU主因 |
| migration | seen marker261116→261118，旧存档可再通知一次 | 旧存档一次通知/human月gate | 生效 | stable in_game/common/on_action/SOL_migration_on_actions.txt:16,31,42,45；非新增常态world solve |

A/B位于 src/stable/in_game/common/scripted_effects/；JTG C为 src/sol_jtg_compatibility_submod/in_game/common/scripted_effects/zz_SOL_JTG_substitution.txt；JTG zz_A为同目录zz_A_SOL_economy_effects.txt。source为scripts/sol_substitution.py。行号为审计时实际工作树锚点，不能直接代替native compiled alias映射。

## 排除项与证据边界

- 复用 docs/analysis/r5_beta_performance_comparison_20261118/changed_actual_source_inventory.json 与README；原始359项inventory含EOL、metadata、注释、README、图片、生成索引及离线脚本，不能当359项运行增量。此旧报告的R8活动状态需按本表R9/R10修正。
- source脚本只通过生成的最终游戏文件产生运行影响；诊断/测试脚本本身不进入游戏。未观测到native内部成本的项不能声称零成本。
- 忽略EOL后 sol_country_demand_solver_source.py、living-standard、ranking、HUD income、trade-income source均无差异。goods_weights、target_demand、pop_group_baskets、JTG quantity/group数据也不能仅凭原始字节差异称为功能新增。
- stable+JTG是真实优先组合；standalone、PP、M&T有各自target-resolved输出，不能把它们并算成多SOL同时运行。具体compiled覆盖应以实际部署及playset证据为准。
- 当前profile需分别统计C、profile values、factor values、A、B等。C含收集、allocation、E/B/T、clear、R9 stub等多项，不能全部贴为文化；不添加inclusive parent与child计时。
- compiled REPLACE alias尚未证实统一物理行映射。未知条目保留unknown，禁止把旧行号按常量偏移套到当前JTG。
- 静态条件/语句、map IO、算术与native timing是不同口径；117/546是分派结构维度，不是测得native次数。此表不复用历史存档数量作为当前世界成本，不给CPU百分比或唯一卡顿原因。
- 项目概览仅阅读；本次纯分析未改变系统、目录或工具用途，无需更新。
