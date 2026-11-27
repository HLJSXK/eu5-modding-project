# SOL 宗教与文化计算重构规划与最终交接文档

> **交接日期**：2026-11-19  
> **工作位置**：`C:/Users/Hades/.codex/worktrees/engel-curves/eu5-modding-project`（分支 `codex/engel-curves`）。**实机基线**为 tag `engel-no-profile-tooltips-smooth-20261118`（`cc0abf236f45`）；`a5760570` 只是此次清理前的分支提交指针，工作树含后续未提交内容。经济对照为本地 `beta 6e8897f3`。  
> **协作边界**：主检出 `C:/Users/Hades/Documents/code/eu5-modding-project` 仅作历史参考；本工作树含当前有效的未提交 Engel、UI 恢复与诊断工件，**严禁执行 `git reset`、`git clean`、切换分支或运行任何历史 `R1–R10` / 旧 profile 恢复脚本**。

> **新会话**：本页是最新交接入口。主代理 GPT-6.2 Astra，Worker GPT-6.2 Sol。恢复任务先读本页、基础和项目约定，再用 `scripts/ai_context.py --task "SOL 宗教文化与恩格尔交接"` 加载双根知识。

---

## 零、最终拍板决策摘要（Executive Summary）

经过对旧版“宗教与文化（Profile）”算法卡顿根因的排查、原版与兼容目标稀疏度全量审计、三种替代新算法（方案 A / B / C）的设计与全存档复杂度估算，以及误差与失真算例分析，**用户已最终拍板以下架构决策**：

1. **永久保留原版及兼容模组（`vanilla` / `PP` / `M&T` / `JTG`）的原生 C++ 宗教与文化需求修正**（`goods_demand_modifier` 与 `clergy_goods_demand_modifier`），**不再由 SOL 接管、不再构建 SOL 侧宗教/文化消费体系或身份 Profile 管线**。
2. **SOL 自身的权重与倍率层当前负责两件事**：
   - **恩格尔曲线预算倍率**：五资金池固定参考篮子 `y = F / B0`、16 段连续线性查表（必需 / 日用 / 奢侈三类）；
   - **替代组价格响应**：沿用本地 `beta`（`6e8897f3`）Algorithm A；
3. **保留已验流畅底座**：beta 替代链、16 段恩格尔预算和完整缓存化 UI（地点/国家恩格尔 tooltip、商品降序列表、购买力六行表、四区 HUD 与动态地图）。备选 A/B/C 均未实施。痴迷只保留为未来设计。清理结果和仍需实机验收的事项见第 7 节。

本文档完整记录本次规划会话中的**现状盘点、卡顿根因、数据稀疏度、替代方案（A/B/C）逐步设计、全存档计算量估算、A/B 失真反例、原生方案篮子成本模型算例、未来痴迷接口预留与 Worker 执行清单**，供下游 Worker 直接衔接使用。

---

## 一、`engel` Worktree 当前状态盘点

### 1.1 已激活的经济主链（无身份 Profile，实测流畅底座）

当前代码位于 [scripts/sol_substitution.py](../../scripts/sol_substitution.py)、[scripts/sol_engel_runtime.py](../../scripts/sol_engel_runtime.py) 与 [scripts/sol_economy_effects_source.py](../../scripts/sol_economy_effects_source.py)，与 [docs/knowledge/risk_cards/sol_demand_budgets.md](risk_cards/sol_demand_budgets.md) 保持一致：

1. **五资金池恩格尔查表**：在既有地点遍历内，按 `nobles`、`clergy`、`burghers`、`commoners`（`laborers`/`peasants`/`soldiers` 共用平民池）、`tribesmen` 五个资金池计算购买力轴 `y = F / B0`（`B0` 为固定参考篮子成本），查 16 段连续线性表（超出 10 沿末段外推）得到 `need` / `daily` / `luxury` 三类因子 `sol_engel_factor_<pop>_<class>`。
2. **市场人口聚合**：只按 `(market, pop_type)` 向以真实 `market` 作用域为键的 `global_variable_map` 累加普通人口 `sol_sub_market_population_<pop>` 与经恩格尔加权的调整人口 `sol_engel_adjusted_<pop>_<class>`（完全不包含文化/宗教维度）。
3. **单次组分配与 `beta` 价格替代**：在 `every_market_present_in_country` 中对每个活跃 `(market, pop_type)` **仅执行 1 次** 20 组分配（即本地 `beta 6e8897f3` 的 Algorithm A）：
   - `current` 贡献乘以对应类的市场平均恩格尔倍率 `sol_engel_average_<pop>_<class> = adjusted / population`；
   - `neutral` 贡献保持 `historical_size / active_count` 不变（避免分子分母同乘而抵消恩格尔效应）；
   - 保留原有 `1 + modifier:global_<good>_pop_demand - sol_substitute_<good>_scale` 外部需求读法、T/B、`(M - 1) * external`、`sol_good_effective_<good>`、HUD 六槽筛选及 `(country, market)` 缓存化的 `sol_compute_substitute_unit_spending`。

### 1.2 前端显示状态（已从 R9/R10 诊断恢复）

- `ENGEL_DISPLAY_STATS = True`（见 [scripts/sol_engel_runtime.py#L20](../../scripts/sol_engel_runtime.py#L20) 与 [docs/analysis/engel_tooltips_no_profile_restore_20261118/README.md](../analysis/engel_tooltips_no_profile_restore_20261118/README.md)）。
- 已恢复：地点/国家恩格尔三类预算 tooltip、国家降序目标商品明细（直接观测既有 `scope:sol_sub_target_amount`）、地点/国家购买力六行表、四区 HUD 与动态购买力地图；保留 R5 的旧商品 combined `T/B` 箭头简化显示。
- 所有 GUI 仅做受 schema 版本保护的只读 getter 读取，不包含任何 GUI `Execute` 或每帧经济重算。

### 1.3 宗教与文化状态

- 运行链无文化/宗教 getter、profile 分派、profile map/list/global bucket、逐商品 diet factor 或地点禁忌支出扣减。vanilla、PP、M&T、JTG 各自原生定义保留。
- 已验 tag 含 108 份注释墓碑，作为历史增量部署时覆盖旧 SOL 定义的过渡手段（stable 21、standalone 21、PP 21、M&T 21、JTG 24）。本轮源码退役结果见第 7 节。历史部署目录是否存在残留，需要在获准部署时另行核对。

---

## 二、旧版“宗教与文化（Profile）”算法为什么卡顿？

### 2.1 四组原生 `Script.Profiling` 实测对账

以下原始计时单位统一记为 `U`（引擎导出未声明秒数；`Self` 为节点自身独占耗时，`Total` 为含子调用的包容耗时，二者及父子节点不可相加；详细口径见 [SOL_恩格尔性能排查完整会话报告_20261118.md](../analysis/SOL_恩格尔性能排查完整会话报告_20261118.md#L180-L318)）：

| 采集编号与背景 | 样本规模与人口/身份访问 | 全脚本 `Self` / SOL 文件 `Self` | 完整国家链 `Total` | 替代刷新 `Total` *(含于国家链)* | 地点单位支出 `Total` *(国家链另一支路)* |
|---|---|---|---|---|---|
| **H（历史 beta 参照）**<br>2026-10-27；EU5 `1.4.4` `stable`；`HUN` 累计约 20 游戏月（按 `/20` 折算月均） | 月均 `120.95` 次国家求解<br>月均 `1,114.65` 次地点访问<br>无新增身份体系 | 20 月累计 `199.481 U`（月均 **`9.974 U`**）<br>SOL 占 `44.824 U`（月均 **`2.241 U`**，**`22.47%`**） | 20 月累计 `31.837 U`<br>月均 **`1.592 U`**<br>*(均次 `0.01316 U`)* | 20 月累计 `14.578 U`<br>月均 **`0.729 U`** | 20 月累计 `3.047 U`<br>月均 **`0.152 U`**<br>*(均地点 **`0.000137 U`**)* |
| **P（旧版逐 POP Profile 版）**<br>2026-11-18 02:33；EU5 `1.4.7` `stable+JTG`；`1338.1.9` `HAB` 退出档，1 个月采样 | `157` 次国家求解（1 人类 + 154 AI 年度 + 2 兜底）<br>`2,830` 次地点访问<br>身份 getter 各 **`30,009`** 次 | 全脚本 **`42.799 U`**<br>SOL 占 **`34.795 U`**（**`81.30%`**） | **`38.825 U`**<br>*(单国峰值 `Max = 20.120 U`)* | **`24.537 U`**<br>*(内含 `SOL_diet_profile_values` 文化 getter `9.486 U`)* | **`13.259 U`**<br>*(均地点 `0.004685 U`)* |
| **L（仅改地点主导身份近似，保留 Profile 架构，停 R9/R10 显示）**<br>2026-11-18 11:11；同 playset `1.4.7` `stable+JTG`；`1337.12.16` 退出档，1 个月采样 | `131` 次国家求解（1 人类 + 127 AI 年度 + 3 兜底）<br>`996` 次地点访问<br>身份 getter 各 **`1,992 = 996 × 2`** 次 | 全脚本 **`13.724 U`**<br>SOL 占 **`5.408 U`**（**`39.41%`**） | **`12.690 U`**<br>*(单国峰值 `Max = 1.849 U`)* | **`8.874 U`**<br>*(内含地点身份缓存 `3.306 U`，再内含文化 getter `1.209 U`)* | **`3.261 U`**<br>*(均地点 **`0.003274 U`**，约为 H 的 **24 倍**)* |

| **S（最后流畅基线，完整 tooltip、无 Profile）**<br>2026-11-18 23:42；EU5 `1.4.9`；已验 tag `engel-no-profile-tooltips-smooth-20261118` | **133** 次国家求解、**1,018** 次地点访问；采集无 profile 行 | 全脚本 **8.654 U**；SOL **1.487 U** | **2.253 U** | **1.319 U** | **0.183 U** |

S 捕捉到 348 帧、8.075 秒墙钟窗口，退出档为 HAB 1338.5.26，用户确认完整 tooltip 版流畅。这个窗口不能当作与 H、P、L 严格同口径的受控基准。[23:42 采集快照](../analysis/beta_current_profile_complete_20261118/native_20261118_2342_full_tooltips_no_identity/snapshot.json)

*说明：`H` 与 `P` / `L` 的游戏版本、商品数（`stable` 56 vs `JTG` 86）、存档国家和访问地点数不同，不能把跨采样绝对值简单当作纯代码受控倍率；但同一采样内部的文件独占 `Self` 与函数 `Total` 足以精确锁定瓶颈结构。*

---

### 2.2 按项目强制三类性能口径拆解结构性瓶颈

对照旧实现备份 [before/sol_substitution.py](../analysis/beta_engel_no_identity_20261118/before/sol_substitution.py) 与 `sol_diet_profiles.py`（退役的历史生成器），旧版把性能拖垮是因为在 **①** 和 **③** 中叠加了以下反模式：

#### ① 地点级基础计算（`sol_compute_substitute_unit_spending`）—— 彻底击穿 `(country, market)` 单位支出缓存

- **正常缓存机制（`beta` 及当前流畅版如何省算力）**：
  - 参见 [scripts/sol_substitution.py#L119-L165](../../scripts/sol_substitution.py#L119-L165) 与 [#L376-L378](../../scripts/sol_substitution.py#L376-L378)。决定一地各阶层“买齐 1 份基础商品篮子成本（`sol_unit_spending_<pop>`）”的只有**所在市场价格**和**所属国家商品有效倍率 `sol_good_effective_<good>`**。同一个国家在同一个市场内的几十上百个地点，这组单价原本完全相等。
  - 因此每次国家刷新末尾先清除本国涉足市场的全局登记键 `sol_country_market_spending_owner[market]`。随后遍历全国地点时：
    - **缓存未命中（Cache Miss）**：进入该国在该市场下的**第 1 个地点**时，检查 `"global_variable_map(sol_country_market_spending_owner|scope:sol_location_market)" = scope:sol_spending_country` 不成立（旧记录是空的或是邻国算的），于是进入 `if` 分支内部跑一遍 56/86 商品 × 7 人口循环，算出 7 个总单价写入 `sol_country_market_spending_<pop>[market]`，并把 `owner` 记为本国。
    - **缓存命中（Cache Hit）**：遍历到同一市场下的第 2 ～ 第 $k$ 个地点时，登记表已等于本国，**直接跳过整个商品循环**，仅用 7 行全局 map 读取完成赋值。
  - **实际效益**：以匈牙利（`165` 地点、`4` 市场）为例，每次刷新仅 **4 次未命中、161 次命中**；以大明（`1,668` 地点、`20` 市场）为例，仅 **20 次未命中、1,648 次命中**。复杂度为 $O(M \cdot G \cdot P + L \cdot P)$。
- **旧版为何退化 24 倍**：
  - 旧版（[before/sol_substitution.py#L174-L198](../analysis/beta_engel_no_identity_20261118/before/sol_substitution.py#L174-L198)）在缓存读取完成后的 **`if` 块外面**，对**每一个地点（无论命中与否）**无条件追加了禁忌商品支出扣减循环：
    1. 遍历 7 类人口的地点映射表 `sol_diet_loc_<pop>`；由于 Jomini `every_key_in_variable_map` 暴露的 key 是 `flag:sol_diet_<i>`，代码对每类人口都执行一遍 **线性 $D$ 分支 `if` 墙** 把 flag 转回整数 `profile_id`（`stable` $D=117$，`JTG` **$D=546$** $\implies$ **每个地点仅 flag 解码就执行 $7 \times 546 = 3,822$ 次条件比较**）；
    2. 接着对 11～12 个含零禁忌商品逐一调用 `sol_diet_factor_<good> = 0`，而该 ScriptValue 内部又是一条最多 **381 项 `local_var:sol_diet_profile_id = <id>` 的大 `OR`**。
  - **后果**：地点支出退化为 $O(L \cdot P \cdot (D + |Z|\cdot D_Z))$。即使 `L` 版把逐 POP 改成了地点主导近似，996 次地点访问仍耗掉 `3.261 U Total`（单地点 `0.003274 U`，约 `H` 的 24 倍）。

#### ② 国家求解器（`B_SOL_country_demand_solver.txt`）—— 核心算法未变，纯属被上游与下游拖高 `Total`

- 4 阶层分类、精确 `4×4` 求解与 209 顶点枚举核心代码在 `H`、`P`、`L` 之间完全未改：文件独占 `Self` 在 `H` 月均 `0.387 U`、`P` 为 `0.333 U`、`L` 为 `0.243 U`，单次 `sol_country_demand_run_vertex_selector` 稳定在 `0.0120 U`。完整国家链的高 `Total` 完全源于其内部调用的 ① 和 ③。

#### ③ 替代组计算（`C_SOL_substitution.txt` + `SOL_diet_profile_values.txt` + `SOL_diet_factor_values.txt`）—— 四重放大叠加

这三份文件在 `P` 合计独占 **`32.039 U Self`**（占全游戏全部脚本 `74.9%`），在 `L` 仍占 `3.943 U Self` / `8.874 U Total`：

1. **文化 × 宗教笛卡尔积编号爆炸（$D = 117 \to 546$）**：把正交的文化向量（`11`/`50` 种）与宗教向量（`11` 种）做笛卡尔积编号；又因为 Jomini 引号内 map 表达式不支持 `$macro$` 参数替换（详见 [sol_market_cache_scope.md](risk_cards/sol_market_cache_scope.md)），被迫生成 $7 \times 546 \times 3 = \mathbf{11,466}$ 个字面量 IO 包装 effect，并在地点缓存、地点收集、市场分配、首尾两次桶清理共 5 处各铺一条 546 分支线性 `if` 墙。
2. **ScriptValue 无记忆化 + 946 项文化组对组合树**：`sol_diet_profiles.py`（退役的历史生成器） 为支持动态多文化组文化，生成了 $\binom{44}{2} = \mathbf{946}$ 个 `AND = { has_culture_group = A has_culture_group = B }` 的巨型 `OR`，并对 187 个多组文化逐一检验全部 44 个相关文化组的正负归属。由于 Jomini `script_value` 每次求值都重跑整棵 AST（无缓存）：`P` 采样 30,009 次调用耗 `9.486 U`；`L` 采样降为 1,992 次仍耗 **`1.209 U Total`**，且每月对同一地点反复重算其实并未变化的 `dominant_culture`。
3. **市场组分配循环按活跃 Profile 数倍增 + 逐商品重算 381 项 `OR`**：原本每个 `(market, pop_type)` 只跑 **1 次** 20 组分配；旧版变成按活跃 `(market, pop_type, profile)` 逐个完整重跑（如 `1352.4.1` 存档 `HUN` 4 市场膨胀为 43 个活跃 cohort，全世界年刷新合计膨胀至近 10 万个 cohort 维度），且每个 cohort 内部对最多 86 个商品再求一次 `sol_diet_factor_<good>`（`L` 采样中仅 `SOL_diet_factor_values.txt` 即独占 `1.163 U Self`）。
4. **高频 `global_variable_map` 读写抖动**：受限于 `market` scope `Stores Variables: no`，每个活跃 `(pop, profile)` 建了 `population/need/daily/luxury` 四张全局 map，每次地点收集与刷新首尾都执行批量 `remove + add` 与逐列表清除。

---

## 三、全量数据稀疏度审计与简化 / 近似空间（归档参考）

利用 `sol_diet_profiles.py`（退役的历史生成器） 直接解析原版与所有兼容 target 的实际定义，真实数据呈现极强稀疏性：

### 3.1 五目标真实文化/宗教数据盘点

| 维度 | `stable` / `standalone` / `PP` / `M&T` | `sol_jtg_compatibility_submod` (JTG) | 关键结构特征 |
|---|---|---|---|
| **宗教组 (`religion_groups`)** | **4 / 29** 有修正 | **4 / 29** 有修正 | `christian`(clergy `wine=10`), `muslim`(`wine/beer/liquor=0`), `israelite_group`(clergy `wine=10`), `folk_peruvian_group`(clergy `medicaments=2, livestock=1.5`) |
| **具体宗教 (`religions`)** | **7 / 293** 有修正（11 签名） | **7 / 293** 有修正（11 签名） | `shinto`(clergy `wine=10`), `catholic`(`fish=1.25`, clergy `incense=2`), `miaphysite`(`livestock=0.5`, clergy `incense=2`), `orthodox`(clergy `incense=2`), `hindu`(`livestock=0.25`), `jain`(11 项全 0), `sikhism`(`wine/beer/liquor=0`) |
| **文化组 (`culture_groups`)** | **7 / 213** 有修正（11 签名） | **44 / 213** 有修正（50 签名） | 原版 7 组：`andean`, `baltic`, `greek`, `iberian`, `italian`, `japanese`(`beer=0`), `maghrebi`；JTG 额外 37 组全部集中于 `cheese`, `meat`, `jade`, `obsidian`, `plaster` 5 种商品 |
| **具体文化 (`cultures`)** | **7 / 2,087** 有修正 | **7 / 2,087** 有修正 | `lower_egyptian`, `upper_egyptian`, `languedocien`, `provencal`, `albanian`, `turkish`, `turkoman` |
| **神职专属修正 (`clergy`)** | **仅宗教有**（`wine, incense, medicaments, livestock` 4 商品）；**文化侧严格为 0（0/213 组、0/2,087 文化）** | 同左 | 文化与宗教对神职的正交性可彻底简化神职路径 |
| **多组叠乘文化** | 极少 | **187 个多组文化** | 例如同时属 `british + scottish + celtic` 的 `highland` 连乘出 `cheese = 1.25^3 = 1.953125`，`khas` 连乘出 `meat = 0.125` |
| **受影响商品集合** | 硬禁忌 **`11`** 项；非 1 偏好 **`19`** 项（合集更小，约 37 项恒为 `1.0`） | 硬禁忌 **`12`** 项（新增 `cheese`）；非 1 偏好 **`24`** 项（并集 **`28`** 项，其余 **58 项**全人类恒为 `1.0`） | 除去极小众的 `jain`（11 项禁忌），其余盘点到的主要硬禁忌可归纳为 3 条规则：① 穆斯林/锡克禁酒；② 日本禁啤；③ JTG 乳糖不耐禁奶酪 |

### 3.2 简化空间与近似空间总结

- **简化空间（不改经济语义或极微差异）**：
  1. 利用官方 `.eu5-base/reference_official_defines/docs/event_scopes.log:129-142` 声明 `culture` 与 `religion` 均支持 **`Stores Variables: yes`**，以及 `effects.log:2218,3340` 原生迭代器 `every_culture_in_culture_group` / `every_religion_in_religion_group`：开局一次性把稀疏差量 $\Delta w = w - 1$ 写挂到 `culture` / `religion` 对象自身，运行时直读变为 $O(1)$，彻底废除 `SOL_diet_profile_values.txt` 与 `SOL_diet_factor_values.txt`；
  2. **文化与宗教完全解耦**，且只处理受影响的 `28`（Stable `19`）种商品，跳过恒为 `1.0` 的 `58`（Stable `37`）种商品；
  3. 整组禁忌（如穆斯林整组 `alcohol = 0`）无需额外预算转移逻辑，只要 `sol_unit_spending_<pop>` 扣掉禁品成本，SOL 的 `F / base_spending` 闭环会自动把省下的钱等比放大到其余合法商品。
- **近似空间（用空间聚合粒度换取数量级加速）**：
  - **L3 国家级原生占比直读（方案 A）**：调用引擎自带的 `"culture_percentage_in_country(...)"` / `"religion_percentage_in_country(...)"`（全档实测每次刷新仅遍历 `5.53` 个现存文化与 `2.87` 个现存宗教），**0 新增全局 Map**；
  - **L2 市场级平均场 / Jensen 近似（方案 B）**：按市场汇总偏好均值，每个 `(market, pop_type)` 依然**只跑 1 次**组分配，不再乘以活跃 profile 数 $K_{\text{active}}$；
  - **地点支出禁忌**：可选“按国/市场有效人口比例均摊（A0，0 每地点开销）”或“缓存 4 大禁忌簇子篮子 + 地点指针脏检查快减（A1）”；
  - **机制剪枝（方案 C）**：不动原版非零软偏好文件，仅修 4 大硬禁忌分母与神职礼拜酒（`wine = 10`）。

---

## 四、备选新算法详解（方案 A / B / C）与全存档算力估算

*注：本节记录设计好的候选方案细节与全存档成本对账，供未来若重启类似设计时作完全对照；按第零节最终决策，当前 `engel` 分支**不实施**以下接管方案。*

### 4.1 共用前置底座（Step 0：编译期提取 + 开局一次性初始化）

#### Step 0.1：Python 编译期解耦并提取“稀疏差量表 $\Delta w = w - 1$”
1. **怎么操作**：生成器扫描原版与 compat target 的 4 个目录，剔除相同 `1.0` 项，只保留偏离 `1.0` 的受影响商品（JTG 为 `28` 个：含零禁忌商品 `12` 个、神职专属仅 `wine, incense, medicaments, livestock` `4` 个），在生成期把同层连乘合并完毕后输出差量 $\Delta w = w - 1$（如 `olives=1.2` 记 `+0.2`，`wine=0` 记 `-1.0`，神职 `wine=10` 记 `+9.0`）。
2. **主要表达式**：$\Delta w_{\text{cult}}(c, g) = w_{\text{cult}}(c, g) - 1$，$\Delta w_{\text{rel}, p}(r, g) = w_{\text{rel}, p}(r, g) - 1$。
3. **目的**：消除笛卡尔积与恒为 `1.0` 的商品；采用 $\Delta w = w - 1$ 使中性文化/宗教的加权贡献恒等于 `0`（依据恒等式 $\sum_{\text{all}} p_i w_i = 1 + \sum_{\text{diet}} p_i (w_i - 1)$），从而完全跳过对世界中立身份的读取。

#### Step 0.2：开局一次性把差量写入 `culture` 与 `religion` 对象本身
1. **怎么操作**：在 `on_game_started_after_lobby`（及旧档缺 `global_var:sol_diet_obj_schema` 时）对有修正的 7/44 个文化组、7 个文化、4 个宗教组、7 个宗教执行一次写入（约 1,500 条语句，几毫秒）。先按组用迭代器铺底（同时兜底动态文化），再对多组叠乘/特例文化直接按 `culture:<name>` 覆盖精确值，挂上 `sol_has_diet = 1`、差量变量 `sol_dw_<good>` 与禁忌位 `sol_taboo_<cluster>`。
2. **主要表达式**（已核对原生语法：`swiss_confederation.txt`、`jihad.txt`、`_hardcoded.txt`、`effects.log:2218,3340`、`event_scopes.log:129-142`）：
   ```pdx
   culture_group:british_group = {
       every_culture_in_culture_group = {
           set_variable = { name = sol_has_diet value = 1 }
           set_variable = { name = sol_dw_cheese value = 0.25 }
       }
   }
   religion_group:muslim = {
       every_religion_in_religion_group = {
           set_variable = { name = sol_has_diet value = 1 }
           set_variable = { name = sol_taboo_alcohol value = 1 }
           set_variable = { name = sol_dw_wine value = -1 }
           set_variable = { name = sol_dw_beer value = -1 }
           set_variable = { name = sol_dw_liquor value = -1 }
       }
   }
   religion_group:christian = {
       every_religion_in_religion_group = {
           set_variable = { name = sol_has_diet value = 1 }
           set_variable = { name = sol_clergy_dw_wine value = 9 }
       }
   }
   ```
3. **目的**：把运行时的巨型条件树查表变成 $O(1)$ 对象变量直读，彻底消灭 `SOL_diet_profile_values.txt` 与 `SOL_diet_factor_values.txt`。

---

### 4.2 方案 A：国家级原生占比直读（A0 均摊支出 / A1 地点禁忌快减）

#### Step A-1：国家头部直读现存有修正文化/宗教占比，合成全国权重与有效人口比例
1. **怎么操作**：在 `sol_refresh_country_substitution` 开头初始化 28 个文化/宗教权重局部量为 `1`、4 个神职权重局部量为 `1`、12 个含禁忌商品有效比例为 `1`。调用 `every_present_culture_in_country`（`effects.log:3190`）与 `every_present_religion_in_country`（`effects.log:3208`），`limit = { has_variable = sol_has_diet }` 放行少数命中者，读取原生 `"culture_percentage_in_country(...)"`（`triggers.log:3685`，取值 `0..1`）和 `"religion_percentage_in_country(...)"`（`triggers.log:10867`）分别累加差量并扣减禁忌占比，最后相乘得到普通/神职平均权重 $\bar{D}_{p,g}$ 与合法人口占比 $\eta_g$。
2. **主要表达式**（已核对原生 `attribute_columns/16_culture.txt:30-32`、`17_religion.txt:30-32`）：
   ```pdx
   every_present_culture_in_country = {
       limit = { has_variable = sol_has_diet }
       save_scope_as = sol_cult
       scope:sol_sub_country = {
           set_local_variable = {
               name = sol_cult_pct
               value = { value = "culture_percentage_in_country(scope:sol_cult)" }
           }
           if = {
               limit = { scope:sol_cult = { has_variable = sol_dw_cheese } }
               change_local_variable = {
                   name = sol_c_cult_w_cheese
                   add = { value = local_var:sol_cult_pct multiply = scope:sol_cult.var:sol_dw_cheese }
               }
           }
           if = {
               limit = { scope:sol_cult = { has_variable = sol_taboo_cheese } }
               change_local_variable = { name = sol_c_elig_cult_cheese subtract = local_var:sol_cult_pct }
           }
       }
   }
   ```
   $$\bar{F}^{\text{cult}}_g = 1 + \sum_{c \in C_{\text{present}} \cap C_{\text{diet}}} \text{pct}(c)\,\Delta w_{\text{cult}}(c, g), \qquad \bar{D}_{p, g} = \bar{F}^{\text{cult}}_g \cdot \bar{F}^{\text{rel}}_{p, g}$$
3. **目的**：借用 C++ 引擎已实时维护的国家级 POP 比例统计，以 **0 地点遍历、0 新增全局 Map** 的代价获取涵盖少数族裔与少数教派的全国饮食均值。

#### Step A-2：市场循环保持每 `(market, pop_type)` 仅跑 1 次组分配，仅在 28 项商品乘权重并去稀释
1. **怎么操作**：地点恩格尔遍历保持与无 profile 流畅版 100% 一致。在市场循环中，仅对 28 项受影响商品乘以 `local_var:sol_c_ord_w_<g>`（轮到 `clergy` 时仅对 4 项神职商品切换 `sol_c_clergy_w_<g>`），照常跑 1 次 20 组归一化与恩格尔缩放；随后在累加 `sol_sub_base_<g>` 与 `sol_sub_target_<g>` 时，对 12 项可归零商品乘以有效人口比例 $\eta_g$（`local_var:sol_c_elig_<g>`）。
2. **主要表达式**：
   ```pdx
   # 仅对 28 个受影响商品叠加国家偏好权重（每市场×pop_type仍只跑1次组分配）
   set_local_variable = {
       name = sol_sub_weight_wine
       value = { value = local_var:sol_sub_market_weight_wine multiply = local_var:sol_c_ord_w_wine }
   }
   # 12个含禁忌商品的基准与目标统一乘有效人口占比 eta_g，避免禁忌人口稀释国家乘数
   set_local_variable = {
       name = sol_sub_amount
       value = {
           value = local_var:sol_sub_population_peasants
           multiply = sol_unit_consumption_peasants_wine
           multiply = "default_price(goods:wine)"
           multiply = local_var:sol_c_elig_wine
       }
   }
   ```
3. **目的**：在完全不乘倍增循环的前提下，使组内权重反映偏好转移，同时使 $T / B$ 分子分母同口径对齐在合法消费人口上，防止禁酒人口拉低国内合法喝酒者的乘数。

#### Step A-3：地点基础支出修正（A0 均摊 vs A1 本地主导四大禁忌簇快减）
- **子选项 A0（全档 0 额外地点开销）**：
  1. **操作**：在 `sol_compute_substitute_unit_spending` 缓存未命中分支内部（每国仅跑 $M$ 次），把 12 项含禁忌商品的 `local_var:sol_sub_effective` 顺手乘上 `scope:sol_spending_country.var:sol_c_elig_<g>`。后面全部命中缓存的地点 0 修改。
  2. **表达式**：`change_local_variable = { name = sol_sub_effective multiply = scope:sol_spending_country.var:sol_c_elig_wine }`
  3. **目的**：在完全保住 `(country, market)` 缓存零地点开销的同时，按全国比例扣除禁忌商品对基础支出分母的虚增。
- **子选项 A1（按地点主导身份精确扣减四大禁忌簇）**：
  1. **操作**：在缓存未命中时顺手把 `alcohol`（3 酒合计）、`cheese`、`beer`、`jain` 四个禁忌子篮子单位成本存进 `sol_cm_taboo_<cluster>_<pop>[market]`；地点用 `dominant_culture ?= var:sol_dom_cult` 与 `dominant_religion ?= var:sol_dom_rel` 做指针脏检查（仅改宗/同化/首次时同步本地布尔标记 `sol_loc_no_<cluster>`）；命中禁忌标记的地点读出总支出后做 1 次标量减法。
  2. **表达式**：
     ```pdx
     if = {
         limit = {
             NOT = {
                 AND = {
                     has_variable = sol_dom_cult
                     dominant_culture ?= var:sol_dom_cult
                     has_variable = sol_dom_rel
                     dominant_religion ?= var:sol_dom_rel
                 }
             }
         }
         sol_sync_location_taboo_flags = yes
     }
     if = {
         limit = { has_variable = sol_loc_no_alcohol }
         change_variable = {
             name = sol_unit_spending_peasants
             subtract = "global_variable_map(sol_cm_taboo_alcohol_peasants|scope:sol_location_market)"
         }
     }
     ```
  3. **目的**：彻底取代旧版每地点 3,822 次 flag 解码与逐商品循环，同时在混居大帝国内区分穆斯林省与基督教省的真实本地支出分母。

---

### 4.3 方案 B：市场级平均场（Jensen 近似，先均值后单次组分配）

#### Step B-1：地点主导身份指针脏检查，维护地点稀疏差量缓存
1. **怎么操作**：在现有 `every_owned_location` 循环开头做与 A1 相同的 `dominant_culture ?= var:sol_dom_cult` 与 `dominant_religion ?= var:sol_dom_rel` 脏检查；仅未命中时从 `dominant_culture`/`dominant_religion` 读出非零差量合成地点级持久变量 `var:sol_loc_dw_<g>` 并标记 `var:sol_loc_has_diet = 1`。
2. **主要表达式**：$w_{\text{loc}, g} - 1 = (1 + \Delta w_{\text{cult}})(1 + \Delta w_{\text{rel}}) - 1$。
3. **目的**：稳定月份进入地点后连文化/宗教对象本身都无需再查，平均每地点只需处理真实偏离 1 的 ~2.5 个商品。

#### Step B-2：搭便车把人口加权偏好差量累加到以真实 `market` 为键的临时全局 Map
1. **怎么操作**：在同一趟 `every_owned_location` 循环中紧接恩格尔准备之后，累加市场总普通人口与神职人口；对带 `has_variable = sol_loc_has_diet` 的地点，仅就该地实际存在的 `sol_loc_dw_<g>` 把 $n_{\text{ord}} \cdot \Delta w_{\text{loc}, g}$ 用“先删后加”累加进 `global_variable_map(sol_mkt_dw_<g>|scope:sol_sub_population_market)`（遵循 [sol_market_cache_scope.md](risk_cards/sol_market_cache_scope.md) 字面量表名与真实市场 key）。
2. **主要表达式**：
   ```pdx
   if = {
       limit = { has_variable = sol_loc_dw_cheese }
       set_local_variable = {
           name = sol_tmp_acc
           value = {
               value = "global_variable_map(sol_mkt_dw_cheese|scope:sol_sub_population_market)"
               add = { value = local_var:sol_loc_ord_pop multiply = var:sol_loc_dw_cheese }
           }
       }
       remove_from_global_variable_map = { name = sol_mkt_dw_cheese key = scope:sol_sub_population_market }
       add_to_global_variable_map = { name = sol_mkt_dw_cheese key = scope:sol_sub_population_market value = local_var:sol_tmp_acc }
   }
   ```
3. **目的**：不新增任何地点遍历，即可按国家内部的不同经济市场分别汇总真实本地偏好与禁忌人口。

#### Step B-3：每市场做 1 次除法还原市场专属平均权重 $\bar{D}_{m,p,g}$，接回单次组分配并清理市场键
1. **怎么操作**：进入 `every_market_present_in_country` 开头，对 28 项饮食商品计算 `1 + sol_mkt_dw_<g>[m] / N_{m,ord}` 得市场专属平均权重 $\bar{D}_{m, \text{ord}, g}$（同理计算 4 项神职权重与市场有效比例 $\eta_{m,g}$）；随后接回与 A-2 完全一样的**每 `(market, pop_type)` 单次组分配**，末尾清理该国在该市场的临时键值以保证邻国隔离。
2. **主要表达式**：
   $$\bar{D}_{m, \text{ord}, g} = 1 + \frac{\text{global\_variable\_map}(\text{sol\_mkt\_dw\_}g \mid m)}{N_{m, \text{ord}}}, \qquad \eta_{m, g} = 1 - \frac{\text{global\_variable\_map}(\text{sol\_mkt\_zpop\_}g \mid m)}{N_{m, \text{ord}}}$$
   $$\text{current}_{m, p, g} = \sum_{G \ni g} \text{size}_G \cdot \frac{w^{\text{price}}_{m, g} \cdot \bar{D}_{m, p, g}}{\sum_{h \in G} w^{\text{price}}_{m, h} \cdot \bar{D}_{m, p, h}} \cdot \bar{f}^{\text{Engel}}_{m, p, c(G)}$$
3. **目的**：在单文化/宗教市场实现与逐队列完全相等的精度，同时彻底隔离跨洲帝国的不同市场（如伦敦市场 vs 孟加拉市场），只跑 1 次组循环而非 $K_{\text{active}}$ 次。

#### 方案 A 与方案 B 对比表

| 对比维度 | 方案 A（国家级原生占比直读） | 方案 B（市场级平均场 Jensen 近似） |
|---|---|---|
| 人口统计来源 | 引擎 C++ 原生 `culture/religion_percentage_in_country` | 现有地点循环按 `dominant` 身份写入市场临时全局 Map |
| 替代组循环次数 | 每 `(market, pop_type)` **1 次** | 每 `(market, pop_type)` **1 次** |
| 新增 `global_variable_map` 写入 | **0 次**（A0）或 `9.5万次/年`（A1） | 约 **`40.7万次/年`**（因 `market` 无持久变量存储） |
| 单文化圈国家精度 | **极高**（原生全国占比连同地点内少数派 POP 也统计在内） | **高**（同地少数派被归入主导身份） |
| 跨洲多市场帝国精度 | 不同市场共用全国平均偏好 | **更高**（各市场独立反映本地人口与供给） |

---

### 4.4 全存档复杂度与计算量对账（`1352.4.1` 完整世界档）

严格遵循 [sol_performance_analysis.md](risk_cards/sol_performance_analysis.md) 规范，基于 `1352.4.1` 完整文本存档（EU5 `1.4.7`，局 ID `0a250016-0a10-43fa-a979-a9b6e3c8e744`，SHA-256 `f37e2c59...`，实际目标为压力最大的 **`sol_jtg_compatibility_submod` 86 商品**；见 [summary.json](file:///C:/Users/Hades/Documents/code/eu5-modding-project/tmp/tooltip-world-cost-audit-20261116/summary.json)）：
- **全档真实频率与规模**：`1,395` 个活跃有地正人口国家（`5` 人类月更 = `60` 次/年，`1,390` 减频 AI 周年更 = `1,390` 次/年 $\implies$ **`1,450` 次/年经济刷新**），`18,130` 次/年修正写回（包含人类 12 次与 AI 12+1 次 apply），`133` 个世界市场（年更 1 次），`1` 次/年世界排名，`1,395` 国年度维护扫描（`41,880` 建筑）。
- **`1,450` 次刷新实际访问拓扑**：`21,033` 次有市场地点访问（其中主导身份触发硬禁忌访问在 JTG 为 `6,524` 次 = `31.0%`，在 Stable 为 `2,715` 次 = `12.9%`），`1,979` 个 `(国家, 市场)` 对，`10,580` 个活跃 `(市场, 收入人口类型)` 队列；全档 `1,450` 次刷新遍历现存文化 **`8,025` 国次**（均值 `5.53`/国，JTG 有修正 `6,431` = `4.44`/国，Stable 仅 `1,217` = `0.84`/国），现存宗教 **`4,164` 国次**（均值 `2.87`/国，有修正 `2,014` = `1.39`/国）。

> 表 4.1–4.2 保留原规划期的静态模型推算。计数器、生成源码与输入假设未在最终实机 tag 上完整复跑，以下范围和百分比均为历史未验估算。最终实机样本见 §2.1 的 S 行。A、B、C 以及各混合变体均未实现。

#### 表 4.1：历史三类基线估算，纯 `beta` (`6e8897f3`) 与当时无 Profile Engel 模型（全年 / 月均 = 年总÷12）

| 性能大类 | 纯 `beta` (`6e8897f3`) 全年显式算术（月均） | 历史 `engel` 无 Profile 模型全年显式算术（月均） | 纯 `beta` 全年效果语句 / 条件原子 | 纯 `beta` 全年 Map 写 |
|---|---:|---:|---:|---:|
| **① 地点级基础计算** | `10,222,298 ～ 11,089,260`<br>(`85.2万 ～ 92.4万/月`) | `10,979,486 ～ 13,195,428`<br>(`91.5万 ～ 110.0万/月`) | 效果 `5,786,388 ～ 7,385,756`<br>条件 `3,725,859 ～ 5,578,943` | `31,664` |
| **② 国家求解器** | `950,974 ～ 11,133,971`<br>(`7.9万 ～ 92.8万/月`) | `950,974 ～ 11,133,971`（**完全不变**） | 合并节点 `2,476,926 ～ 28,599,868`<br>*(来自 [solver_world.json](file:///C:/Users/Hades/Documents/code/eu5-modding-project/tmp/tooltip-world-cost-audit-20261116/solver_world.json))* | `0` |
| **③ 替代组计算** | `6,624,400 ～ 6,644,380`<br>(`55.2万 ～ 55.4万/月`) | 仅经济曲线：`8,720,881 ～ 8,740,861`<br>含 Tooltip+排序：`12,343,271 ～ 12,363,251` | 效果 `12,911,325 ～ 12,923,305`<br>条件 `4,085,645 ～ 4,097,625` | `521,274` |
| **三类全流程合计** | **`17,797,672 ～ 28,867,611`**<br>(`148.3万 ～ 240.6万/月`) | 仅经济+PP：`20,651,341 ～ 33,070,260` (`+14.56%～+16.03%`)<br>含完整 UI+排序：**`24,273,731 ～ 36,692,650` (`+27.11%～+36.39%`)** | ①+③ 效果 `18,697,713 ～ 20,309,061`<br>①+③ 条件 `7,811,504 ～ 9,676,568` | **`552,938`** |

#### 表 4.2：各候选宗教文化新算法净增量 vs 已退役旧 Profile 算法（单列三类归属）

| 方案 | ① 地点级基础计算增量（年） | ② 国家求解器增量 | ③ 替代组计算增量（年） | 全年总算术增量（月均） | **相对纯 `beta` 总算术增幅** *(相对历史 `engel` 模型增幅)* | 相对 `beta` ①+③ **效果 / 条件**增幅 | 全年新增 Map 写 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **C + A0**<br>*(极简：4 禁忌 + 神职酒，均摊)* | 算术 `+23,748`<br>效果 `+23,748`<br>条件 `+0` | `0` | 算术 `+101,237`<br>效果 `+121,674`<br>条件 `+17,400` | **`+124,985`**<br>(`+10,415/月`) | **`+0.43% ～ +0.70%`**<br>*(`+0.34% ～ +0.51%`)* | 效果 `+0.72% ～ +0.78%`<br>条件 **`+0.18% ～ +0.22%`** | **`+0`** |
| **A0**<br>*(国家级原生占比 + 支出均摊)* | 算术 `+23,748`<br>效果 `+23,748`<br>条件 `+0` | `0` | 算术 `+176,049`<br>效果 `+299,975`<br>条件 `+12,189` | **`+199,797`**<br>(`+16,650/月`) | **`+0.69% ～ +1.12%`**<br>*(`+0.54% ～ +0.82%`)* | 效果 `+1.59% ～ +1.73%`<br>条件 **`+0.13% ～ +0.16%`** | **`+0`** |
| **A0 + 国家修正迁移**<br>*(A0 + 读 86 项 `sol_<good>_weight`)* | 同上 | `0` | 算术 `+300,749`<br>效果 `+424,675`<br>条件 `+12,189` | **`+324,497`**<br>(`+27,041/月`) | **`+1.12% ～ +1.82%`**<br>*(`+0.88% ～ +1.34%`)* | 效果 `+2.21% ～ +2.40%`<br>条件 **`+0.13% ～ +0.16%`** | **`+0`** |
| **A1 + 国家修正迁移**<br>*(国家级权重 + 地点 4 禁忌快减)* | 算术 `+216,470`<br>效果 `+379,624`<br>条件 `+131,261` | `0` | 算术 `+300,749`<br>效果 `+424,675`<br>条件 `+12,189` | **`+517,219`**<br>(`+43,102/月`) | **`+1.79% ～ +2.91%`**<br>*(`+1.41% ～ +2.13%`)* | 效果 `+3.96% ～ +4.30%`<br>条件 **`+1.48% ～ +1.84%`** | `+94,992`<br>*(`+17.2%`)* |
| **B + A1 + 国家修正迁移**<br>*(市场级 Jensen + 地点禁忌快减)* | 算术 `+216,470`<br>效果 `+379,624`<br>条件 `+131,261` | `0` | 算术 `+555,900`<br>效果 `+831,800`<br>条件 `+160,577` | **`+772,370`**<br>(`+64,364/月`) | **`+2.68% ～ +4.34%`**<br>*(`+2.10% ～ +3.18%`)* | 效果 `+5.96% ～ +6.48%`<br>条件 **`+3.02% ～ +3.74%`** | `+407,284`<br>*(`+73.7%`)* |
| *对照：已退役旧版 Profile (`JTG 546`)* | *算术 `+610,108`*<br>*条件 **`+5,276万+`*** | *`0`* | *算术 `+1,130万 ～ +1,742万`*<br>*条件 **`+1亿+`*** | ***`+1,191万 ～ +1,803万`*** | ***`+62% ～ +67%` 算术*** | *条件原子暴增 **`+1,500% ～ +2,500%+`*** | *`+200万+`* |

- **微观 `HUN` 单国交叉核对**（同 `1352.4.1` 存档：`165` 地点、`4` 市场、`17` 现存文化中 `5` 个有修正、`4` 现存宗教中 `4` 个有修正；仅作单国结构核对，上表全档数直接来自 1,395 国全量求和）：单次刷新 `beta` 替代算术 `15,379`、纯经济 Engel 增量 `13,659`；`A0` 在 ①+③ 增加 `48 + 334 = +382` 算术，`A1` 增加 `352 + 334 = +686` 算术，`B` 的 ③ 增加 `+1,814` 算术，`C` 的 ③ 增加 `+226` 算术。
- **单位边界**：上述算术、效果节点、条件原子、Map 写入为独立静态/保存输入投影单位，不可相加，亦不等同 C++ 原生 CPU 耗时占比；开局一次性写入 `culture`/`religion` 约 `~1,500` 效果不计入稳态。

---

## 五、方案 A 与方案 B 的失真算例分析 —— 及为什么保留原生更优

### 5.1 方案 A 的三个明显失真场景（均由“先按全国人头平均，再套异质市场”引起）

#### 算例 A-1：人头在穷殖民地、钱在富本土 —— 大英（伦敦市场 + 孟加拉市场）
*（JTG 乳肉蛋白组简化为 `{cheese, fish}`，历史组大小 `size = 2`，默认价均为 `1`）*
- **设定**：总人口 1 亿。伦敦市场 `2,000万` 英国人（人头占比 **20%**），富裕，恩格尔倍率 **$f_1 = 4.0$**，`cheese = 1.25, fish = 1.0`；孟加拉市场 `8,000万` 孟加拉人（人头占比 **80%**），贫穷，恩格尔倍率 **$f_2 = 0.25$**，`cheese = 0`（禁食），`fish = 1.0`。购买力实际上 **80% 在伦敦**（$2000\text{万}\times 4=8000$ vs $8000\text{万}\times 0.25=2000$）。
- **精确解（与方案 B）**：
  - 伦敦纯英国人：`cheese` 组内占比 $1.25 / (1.25 + 1.0) = 55.6\%$，响应 $2 \times 55.6\% \times 4.0 = \mathbf{4.44\times}$，目标需求 $2000\text{万} \times 4.44 = \mathbf{8,889\text{ 万}}$；
  - 孟加拉纯孟加拉人：`cheese = 0`，100% 蛋白预算买鱼，奶酪目标 `0`；
  - 合法消费基线仅伦敦 $2,000\text{ 万}$ $\implies$ 国家奶酪倍率 $M_{\text{精确}} = 8,889\text{万} / 2,000\text{万} = \mathbf{4.44\times}$。
- **方案 A 失真**：
  - 先按全国人头平均出 $\bar{D}_{\text{cheese}} = 0.20 \times 1.25 + 0.80 \times 0 = \mathbf{0.25}$；
  - **在富伦敦**：英国人被当成厌食奶酪，组内份额从 `55.6%` 暴跌至 $0.25 / (0.25+1) = \mathbf{20\%}$，目标跌成 $2000\text{万}\times 2\times 20\% \times 4.0 = \mathbf{3,200\text{ 万}}$；
  - **在穷孟加拉**：`0.25 > 0` 硬分走 20% 蛋白预算给奶酪（算得 `800 万`），挤掉买鱼预算且在原生引擎侧因禁食 `0` 蒸发；
  - 方案 A 的 $\eta = 0.2$ 同时作用于 T 和 B。按本例原始基线 100M，$T=(32M+8M)\times0.2=6.4M+1.6M$，$B=100M\times0.2=20M$。因此 $M_A=(6.4M+1.6M)/20M=0.40$，比精确模型的 $4.444$ 低约 **91%**。只缩放 B 得到的 $2.00$ 属于另一计算口径。

#### 算例 A-2：没货市场白占人头、冲淡原产地偏好 —— 西班牙（马德里市场 + 库斯科市场）
*（原版数据：安第斯 `potato = 4.0, maize = 0.25`；伊比利亚 `potato = 1.0`）*
- **设定**：1520 年马德里市场 `800万` 西班牙人（**80%**），当地土豆未引种（供给 `= 0`）；库斯科市场 `200万` 安第斯原住民（**20%**），盛产土豆。
- **方案 A 失真**：全国人头算出 $\bar{D}_{\text{potato}} = 0.8\times 1.0 + 0.2\times 4.0 = \mathbf{1.6}$；结果马德里市场因无供给直接跳过，真正吃土豆的库斯科印第安人偏好被大洋彼岸没见过土豆的马德里人**从 `4.0` 冲淡到 `1.6`（砍掉 60%）**。

#### 算例 A-3：同富同价全有货下的非线性饱和偏差 —— 神职礼拜红酒
*（原版数据：基督教神职 `wine = 10`，非禁酒异教神职 `wine = 1`；设同组其他饮品权重和 `= 2`）*
- **精确解（与方案 B）**：基督教区份额 $10/(10+2) = 83.3\%$，异教区份额 $1/(1+2) = 33.3\%$，全国真实平均 **58.3%**。
- **方案 A 失真**：先平均权重 $\bar{D}_{\text{wine}} = 0.5\times 10 + 0.5\times 1 = 5.5$，两边同时套用得 $5.5/(5.5+2) = \mathbf{73.3\%}$——把近饱和区域的溢出权重匀给了原本只喝 `1.0` 的异教祭司，导致全国红酒需求虚高 **+26%**。

---

### 5.2 即使采用方案 B（甚至旧版逐 POP 方案），依然存在的三大明显失真

#### 失真 B-1（结构性死角）：“算账分市场/分阶层，输出却是全国一刀切 `global_<good>_pop_demand`”
由于 Step 0 把原版（及兼容 mod）文件里的非零偏好删掉，全部汇入唯一一个国家级 `global_<good>_pop_demand`：
1. **跨市场反向串味（算例：伦敦 + 孟加拉吃牛肉）**：
   - 原版英国人 `livestock = 1.0`，印度教徒 `livestock = 0.25`（非 `0` 禁忌，已被从原版文件删掉）。
   - 设伦敦 `500万` 人需 `1.0× = 500` 份，孟加拉 `500万` 印度教徒组内降为 `0.40× = 200` 份。方案 B 汇总出国家修正 **`0.70×`（`-30%`）**。
   - **游戏内实效**：伦敦英国人被迫少吃 30% 牛羊肉（本地牧场跌价），孟加拉印度教徒因原生 `0.25` 已被删光，反而吃到 `0.70×`（比应有的 `0.40×` **多吃 75% 的牛肉**）。
2. **神职专属偏好反向传染给 98% 平民（算例：天主教 `clergy` 的 `wine = 10`）**：
   - 设某纯天主教国家神职占总人口 2%（因单人红酒基线高，占全国红酒基线的 **10%**）。
   - 把原版 `clergy_goods_demand_modifier = { wine = 10 }` 移入方案 B 后：神职组内算得 `5.0×`，98% 平民为 `1.0×`，加权得全国唯一修正 $0.10\times 5.0 + 0.90\times 1.0 = \mathbf{1.40\times}$。
   - **游戏内实效**：神父购买的祭祀红酒**从 `10×` 暴跌 86% 变成 `1.4×`**，而全国 98% 的农民、劳工和士兵平白无故**多喝 40% 红酒**，还要在 `sol_unit_spending_peasants` 里为这多出的红酒买单。

#### 失真 B-2：同一市场内部的“异族混居 + 城乡贫富分化”
- 在殖民港市场（如巴达维亚、广州、加勒比）内同时存在富有的欧洲殖民者（$f=4.0$，JTG `cheese=1.25`）与贫穷的原住民（$f=0.25$，`cheese=0`），方案 B 在该市场内仍会重演 A-1 的误杀；在东亚跨海混合市场（日本 `beer=0, liquor=2` 与朝鲜/汉地混处）也会让部分禁忌预算流失。

#### 失真 B-3：地点 `dominant` 的“50% 赢家通吃”与“少数精英 vs 多数平民宗教倒挂”
- **算例（德里苏丹国 / 莫卧儿 / 早期奥斯曼巴尔干大城）**：城内 85% 人口是印度教农民（不禁酒，`livestock=0.25`），15% 是穆斯林苏丹贵族与乌理玛神职（严格禁酒 `=0`，却掌握当地 65% 资金）。
- `dominant_religion` 直接把整座城判成 100% 印度教，结果引擎里穆斯林贵族 0 消费酒水，而 `sol_unit_spending_nobles` 却按全额酒水算高了分母，压低了当地穆斯林精英的真实购买力 `F / base_spending`；且改宗跨过 `49.9% → 50.1%` 时整城支出发生 100% 阶跃突变。

---

### 5.3 保留原生文化与宗教后的篮子模型算例

以下为 Stable（56 商品）和 JTG（86 商品）的选定文化／宗教与阶层组合。在固定校准篮子上，按设定文化与宗教乘数逐商品求和，再与 SOL 默认篮子比较。未进行全球人口加权或实机篮子误差测量。

| 代表人群（示例文化 / 宗教） | Stable（56 商品）各阶层原生/SOL 成本偏差 | JTG（86 商品）各阶层原生/SOL 成本偏差 |
|---|---|---|
| **欧洲天主教**（`french` / `catholic`） | 贵族 `0.0%`｜市民 `+0.1%`｜农民 `+1.1%`｜神职 `+16.8%` | 贵族 `+0.1%`｜市民 `+0.6%`｜农民 `+1.7%`｜神职 `+10.5%` |
| **逊尼派突厥**（`turkish_culture` / `sunni`） | 贵族 `+6.6%`｜市民 `+1.3%`｜农民 `-3.8%`｜神职 `+2.6%` | 贵族 `+4.3%`｜市民 `+2.0%`｜农民 `-1.2%`｜神职 `+3.2%` |
| **逊尼派埃及**（`lower_egyptian_culture` / `sunni`） | 贵族 `+2.0%`｜市民 `-3.9%`｜农民 `-11.9%`｜神职 `-3.8%` | 贵族 `+1.4%`｜市民 `-2.0%`｜农民 `-8.9%`｜神职 `-1.9%` |
| **东亚汉地**（`chinese_group` / `mahayana`） | 全阶层 **`0.0%`** | 贵族 `-0.4%`｜市民 `-3.9%`｜农民 `-6.4%`｜神职 `-6.7%` |
| **神道教日本**（`japanese_group` / `shinto`） | 贵族 `-0.2%`｜市民 `-1.4%`｜农民 `-2.2%`｜神职 `+4.0%` | 贵族 `-1.1%`｜市民 `-5.4%`｜农民 `-8.8%`｜神职 `-5.2%` |
| **印度教印度**（`indian_group` / `hindu`） | 贵族 `-0.4%`｜市民 `-1.6%`｜农民 `-3.7%`｜神职 `-1.7%` | 贵族 `-1.2%`｜市民 `-4.9%`｜农民 `-8.8%`｜神职 `-7.2%` |
| **安第斯印加**（`andean_group` / `inti`） | 贵族 `+1.7%`｜市民 `+2.4%`｜农民 `+0.9%`｜神职 `+1.1%` | 贵族 `+0.7%`｜市民 `0.0%`｜农民 `-1.5%`｜神职 `-1.6%` |
| *极小众特例：印度耆那教*（`gujarati` / `jain`） | 贵族 `-16.1%`｜市民 `-11.9%`｜农民 `-25.3%`｜神职 `-9.9%` | 贵族 `-10.6%`｜市民 `-11.7%`｜农民 `-26.0%`｜神职 `-12.8%` |

选定组合中既有正偏差也有负偏差，结果随文化、宗教、阶层和兼容目标变化。现有证据未覆盖全球 99% 人口。储蓄压力会反馈到下月可消费资金 F，实际响应及是否收敛仍待验证。保留原生逐 POP 处理避免 SOL 侧重新聚合和覆盖这些定义，兼容结果仍取决于实际 playset、加载顺序和部署状态。

---

## 六、未来“痴迷（Obsession）”机制与当前底座的衔接架构

以下是未来设计草案。当前运行链未接入痴迷，可参考[痴迷技术设计](../design/obsession/08_Technical_Implementation.md#L115-L128)。

1. **单商品组内权重暴涨（如“茶痴迷导致茶权重 `+500%`”）**：
   - **挂载位置**：[scripts/sol_substitution.py#L304](../../scripts/sol_substitution.py#L304) 写入 `local_var:sol_sub_weight_<good>` 处（或随市场/国家痴迷汇总因子相乘）。
   - **效果**：将价格权重乘上 `(1 + obs_good_weight)`（例如 `×6.0`），归一后提高茶的组内权重份额。Algorithm A 的权重归一只约束相对份额；价格差异、重叠组和最终系数应用使金额守恒没有保证。
2. **整组目标消费扩张（如“奢侈饮品组目标消费 `+100%`”）**：
   - **挂载位置**：[scripts/sol_substitution.py#L325](../../scripts/sol_substitution.py#L325) 累加 `sol_sub_current_<good>` 时，在现有的 `multiply = local_var:sol_engel_average_{pop}_{GROUP_CLASS[group]}` 旁再乘一组级痴迷倍率 `(1 + obs_group_mult)`（例如 `×2.0`）。
   - **支出反馈**：组目标会经过 T/B 和有效需求系数进入单位支出，再影响地点与国家求解。实际重新分配、总支出和储蓄反馈需要在实现后测量。
3. **原生禁忌叠加假设**：若某国爆发酒类痴迷（国家乘数 `4.0×`），国内 30% 的穆斯林 POP 在 C++ 引擎底层自动计算 $0 \times 4.0 = 0$，模型中该禁忌保持为零。未来实现要用实际引擎验证乘数叠加顺序与零值行为。

---

## 七、本轮收尾与新会话待验事项

### 已完成的源码清理

1. 先解除生成链和现用回归测试对旧生成器、墓碑清单及已退役的身份语义的依赖。
2. 退役 `gen_sol_weight_modifiers.py`、`sol_diet_profiles.py` 和 3 个仅覆盖旧架构的测试（`test_sol_diet_profiles.py`、`test_sol_location_identity.py`、`test_sol_weight_modifiers.py`），从五目标源码删除 108 份纯注释墓碑。另有 8 份正常本地化文件含未使用的拆分分量文案，本轮保留这些文件。
3. 更新项目概览、风险卡、上下文路由及生成的 BRIEF/源码符号索引。11/17 的重复入口缩为归档索引；冻结 beta 对照、原始 profiling 样本、审计报告、完整会话报告和恢复前备份均保留。

### 离线检查

- `scripts/gen_sol_chain.py --target all --check` 通过。
- `scripts/validate.py` 检查 206 个文件通过。无 Profile 经济基线与 tooltip 恢复两份回归（`test_sol_beta_engel_diagnostic.py`、`test_sol_tooltip_no_profile_restore.py`）共 9 项通过。
- 本地需求/交接路由 9 项、共享上下文 5 项通过，覆盖自然语言、文件路径、无关请求和双根载入。
- 删除 108 份墓碑后，`src/` 保留的 288 个文件与已实测 tag 的 Git blob 逐一比对一致。
- 30 项聚焦回归通过，覆盖真曲线、市场隔离、地点市场篮子与 HUD 六槽。另有 19 项 Engel UI、购买力和奴隶需求回归通过。
- 扩展旧套件清理前运行 83 项，20 项失败、26 项报错；清理后复跑 80 项，14 项失败、23 项报错。逐名核对无新增失败或错误。其中一条参考价期望随后在 30 项聚焦回归中通过；扩展旧套件在该更正后未再次整套复跑。

### 待实机验收

实机已确认 §2.1 的 S 样本流畅，完整 tooltip 恢复；本轮清理后的新构建尚未部署。后续获准部署时，核对 `build.bat` 的 `robocopy /MIR` 镜像确实清除了部署目标中的旧覆盖，完整退出并重启 EU5，再检查原生宗教文化行为（如穆斯林禁酒、基督教神职酒需求）、完整 UI、旧档首次刷新与后续稳态。原生固定点、实际消费及联机兼容仍需各自验证。
