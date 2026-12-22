# SOL 新版界面双语宣传图审计，2026-12-22

[中文成图](../../assets/sol_ui_20261222_16x9.png) / [English](../../assets/sol_ui_20261222_16x9_en.png) / [生成脚本](../../scripts/gen_sol_ui_infographic.py) / [前三套审计](SOL_poster_audit_20261219.md)

## 复现

在仓库根目录运行。需要挂载共享库、安装 EU5，并使用项目的 Python 环境。非默认 Steam 路径可设 `EU5_RENDER_GAME_ROOT` 指向游戏的 `game` 目录。

```powershell
$env:PYTHONUTF8='1'
$env:EU5_PYTHON='C:/Users/Hades/anaconda3/envs/eu5/python.exe'
& $env:EU5_PYTHON scripts/gen_sol_ui_infographic.py --lang all --audit
```

默认生成中文，`--lang en` 仅生成英文。两版分进程设置 `EU5_RENDER_LANGUAGE`，使用 `simp_chinese` 与 `english` 分别读取游戏和当前 `src/stable` 的本地化。每次通过 [工作区入口](../../ai_gui_assessment/renderer/run.py) 和共享引擎重新展开 GUI，在内存中以 2 倍尺寸绘制，再用 Lanczos 等比缩小。基础检查始终运行，`--audit` 额外列出界面文字、编排边界及 SHA-256。使用 12 月 22 日工作区文件，复现时需保留本轮尚未提交的 GUI、翻译和场景改动。

## 与 main 的差异

基线为本地 `main` 的 `5074209b`。比较对象包含工作区尚未提交的文件。第一条命令列出 15 个稳定版 GUI 文件和 2 个渲染器文件，第二条补足 5 个未跟踪的稳定版 GUI 文件。

```powershell
git diff main --name-status -- src/stable/in_game/gui/ ai_gui_assessment/renderer/
git ls-files -o --exclude-standard -- src/stable/in_game/gui/ ai_gui_assessment/renderer/
git diff main --name-status -- 'src/**/gui/**' '*.gui'
git ls-files -o --exclude-standard -- 'src/**/gui/**' '*.gui'
```

| 范围 | 核对结果 |
| --- | --- |
| 恩格尔预算 | 新增 [SOL_engel_tooltips.gui](../../src/stable/in_game/gui/SOL_engel_tooltips.gui)。地点和全国各有总计及五个阶层，共 12 种预算提示。全国提示还能列出按金额排序的商品目标。 |
| 地点入口与详情 | `location_window.gui` 和 `SOL_location_widgets.gui` 接入紧凑悬停说明及可打开的侧栏。新文件 `SOL_location_detail.gui` 与 `SOL_location_detail_goods.gui` 提供生活水平、购买力和分组商品三页。 |
| 公式与二级提示 | 新增 `SOL_formula_tooltips.gui`、`SOL_substitution_tooltips.gui`、`SOL_l2_headers.gui`。分解全国与地点生活水平、阶层及排名，展示商品的分组、价格与需求信息。 |
| 原有界面细化 | `SOL_lshud.gui` 原有四段结构，`SOL_map_tooltips.gui` 原有地图提示。本轮更新购买力刻度、阶层比较、排名和悬停入口。`SOL_economy_local.gui`、`SOL_living_standard_kit.gui` 更新本地提示及分组卡片。**主分支已有分组和倍率**，可查 `main:src/stable/in_game/gui/SOL_economy_local.gui` 第 187、198 行。 |
| 局势 | 新增 `panels/situation/sol_obs_{coffee,tea,tobacco}.gui`，移除旧的 `global_living_standard.gui` 及 `common.gui` 覆盖，沿用游戏局势框架。 |
| 基础界面与兼容 | `Glorp_location_window_types.gui` 与新增的 `vanilla/cmfg_location_window_vanilla_types.gui` 拆分窗口类型。`shared/market_tooltips.gui` 调整贸易容量收入、维护费及警告。 |
| 渲染器 | `run.py`、`scenarios.py` 将国家经济示例独立为 `country_economy()`，局势改为咖啡、茶、烟草三选一。 |

跨包检查覆盖 `src/**/gui/**` 下 45 个已跟踪变动及 19 个未跟踪文件，包括独立版、PP、JTG、M&T 的对应改动，以及主菜单文字配色与风尚消息。四段 HUD 和恩格尔设计原型未用作图片来源。

## 选图与构图

核对了 [run.py](../../ai_gui_assessment/renderer/run.py) 与 [scenarios.py](../../ai_gui_assessment/renderer/scenarios.py) 的局势、地点窗口、地点提示、商品提示、国家经济、UI 组件库、事件、市场、政府、战斗及通用 `proto` 入口。左右两栏由生成脚本调用渲染器展开稳定版控件，局势直接采用预设。

| 左至右 | GUI 单位 | 2 倍渲染像素 | 海报像素 | 左上坐标 | 图注中心 |
| --- | --- | --- | --- | --- | --- |
| 左上角四段 HUD | 570×36 | 1140×72 | 840×53 | 50, 210 | 与二级提示共用 |
| 购买力一级提示的全国汇总行 | 500×64 | 1000×128 | 740×95 | 100, 313 | 与二级提示共用 |
| 全部阶层恩格尔预算 | 500×571 | 1000×1142 | 740×845 | 100, 458 | 470, 1365 |
| 咖啡馆时代 | 570×880 | 1140×1760 | 708×1093 | 926, 210 | 1280, 1365 |
| 维也纳地点框上部 | 570×160 | 1140×320 | 840×236 | 1670, 210 | 与详情共用 |
| 地点生活水平详情 | 520×459 | 1040×918 | 840×741 | 1670, 562 | 2090, 1365 |

三栏统一从 y=210 到 y=1303（右、下边界不含），垂直中心 y=756.5。左右两侧各留 50 px，入口与中栏相距 36 px。三栏图注中心对齐 y=1365，两侧共六段 2 px 粗的连续金线。背景沿用港口画作 `sol_obs_tobacco.dds`，淡入深蓝织物，保留 EU5 卷轴、版本牌和柔和投影。

- **左栏**从 [HUD](../../src/stable/in_game/gui/SOL_lshud.gui) 的 `sol_lshud4_section_2` 展开购买力提示，再从 `sol_balance_total_row` 展开 `sol_engel_country_total_tooltip`。采用 `demo_snapshot("country", "total")` 的全国合计，先加总金额，再计算三档预算份额。全国汇总没有唯一的曲线段，保留原生环图、公式和明细。八项商品示例合计 62470，份额按已分配金额计算，条长按最大一项 15240 归一化。商品目标与实际成交量分开理解。
- **中栏**使用 [sol_obs_coffee.gui](../../src/stable/in_game/gui/panels/situation/sol_obs_coffee.gui) 及 `scenarios.situation("coffee")`，结果栏收起。遵循 `run.situation` 的 130 单位侧栏布局补偿。示例中 27 国处于热潮，9 国定型。本国 20 个地点中 8 个达到普及阈值，其中 3 个深入流行。保留插画、双环图、立场与三项政策。
- **右栏**展示同一座维也纳的两个状态。上方是[地点窗口](../../src/stable/in_game/gui/location_window.gui)内的生活水平按钮，下方是该窗口的[地点详情](../../src/stable/in_game/gui/SOL_location_detail.gui) `sol_location_detail_panel`。对比购买力页（520×396，26 条文字）与生活水平页（520×459，41 条文字）后选用后者，展示全国与世界对照、各阶层差异、迁徙和人口增长。保留另外两个原生页签。

### HUD 与两层悬停提示

1. [SOL_lshud.gui](../../src/stable/in_game/gui/SOL_lshud.gui#L57) 的 `sol_lshud4_row` 在游戏坐标 (0, 130)。第二格 `sol_lshud4_section_2` 悬停展开 `SOL_LSHUD4_tooltip_2`，左键单击会切换购买力地图模式。一级提示的[全国汇总行](../../src/stable/in_game/gui/SOL_lshud.gui#L249) 整行响应悬停，沿其 `tooltipwidget` 展开 [sol_engel_country_total_tooltip](../../src/stable/in_game/gui/SOL_engel_tooltips.gui#L676)。[sol_budget_header_country_total](../../src/stable/in_game/gui/SOL_engel_tooltips.gui#L37) 使用 [sol_l2_nested](../../src/stable/in_game/gui/SOL_l2_headers.gui#L1)。
2. 两种语言都先完整渲染一级提示 520×357（1040×714 px）。保留标题、副标题、汇总行及下方 2 单位空隙时，顶部区域为 1040×262 px。按约 50 px 的引导间距试排，二级面板宽度仅约 672 px，且两次显示购买力标题。定稿取整行 (10, 65) 至 (510, 129)，保留刻度、金额、标签和数值。两层提示均以每 GUI 单位 1.48 px 等比排版，HUD 为 1.474 px，右栏详情为 1.615 px。实际高度四舍五入至整数像素。
3. HUD 第二格从 (177, 0) 到 (289, 36)，对应金框 (311, 210) 至 (476, 263)。第一条引线沿 x=393 从 y=263 到 304。汇总行金框从 (100, 313) 到 (840, 408)，第二条引线沿 x=470 从 y=408 到 449。两个间距均为 50 px。三个入口共用 3 px 金框、3 px 连续箭杆和开放式箭头，箭尖定位在下方面板上沿前 9 px。
4. 全国统一使用各阶层的 `demo_snapshot`。37376.30 + 20305.50 + 11904.10 = 69585.90，固定篮子为 46230.00，相差 23355.90。比值按二级原生精度显示 1.505×，HUD、一级汇总行和二级公式均显示 +50.5%。正轴上限为 +200%，负轴下限为 −100%，游标与绿色条使用未舍入的相同比值。核对[购买力脚本值](../../src/stable/in_game/common/script_values/SOL_country_substitute_values.txt#L636)。
5. 左右栏共用本国 9.30、世界 7.6 和商品替代倍率。按[分档阈值](../../src/stable/in_game/common/script_values/SOL_lshud_ranking_values.txt#L7)，本国为中档，HUD 使用 `tier_mid.dds`。右栏维也纳为高档。HUD 同比 +6.2%，排名 24 / 187。六种商品图标按原生顺序筛选倍率大于 1 的前六项。

### 地点框与详情联动

1. 使用 stable 的 `location_window` 展开完整窗口。上方只取顶部 160 个 GUI 单位，保留 `location_card` 下边框，在 3D 视口前结束。检查切线没有穿过控件或文字。仅载入 SOL 时，如果没有 Great Projects 面板，离线展开器为空的队列关闭动作 `tv_location_wonders_close_on_queue` 提供占位，不增删可见控件。
2. 核对 `sol_location_living_standard_button` 的左键单击动作切换 `sol_detail_open`，关闭时详情隐藏，打开时仅 `sol_page_living_standard` 活动。两次使用相同的城市、省份、市场及人口数据。四阶层人口按人传入，总量按千人传入。2、3、15、44 千人合计 64.0K，人口加权均值 11.825 显示为 11.8，档次为高，较本国均值高 2.5。
3. 原生按钮从 (281, 122) 到 (363, 152)，映射到成图 (2084, 390) 至 (2205, 434)。3 px 金框只描按钮边缘。圆角半径为 4 px，保留图标和数值。相邻的 64.0K 在框外。
4. 3 px 细金线沿 x=2144 从 y=434 连至 y=553，穿过两块界面之间的 116 px 间距。开放式箭头朝向 y=562 的详情标题栏，未覆盖面板。全程无圆点、菱形点或端点装饰。

全部数值来自离线示例，中栏使用独立局势预设。此审计验证源码挂接及静态输出，未启动游戏。

## 海报文案和检查

| 位置 | 中文 | English |
| --- | --- | --- |
| 卷轴 | SOL 界面更新一览 | SOL UI Highlights |
| 版本牌 | EU5 1.4 \| 离线渲染实景 | EU5 1.4 \| Offline GUI Renders |
| 左 | HUD 二级恩格尔提示 | HUD to Engel Tooltip |
| 中 | 咖啡馆时代 | Age of Coffeehouses |
| 右 | 地点框直达生活水平 | In-Window Detail Toggle |

| 语言 | PNG | 外部标签 | 外部边界 | 外部字体与字符组合 | UI 文字 | UI 内嵌图标 | UI 墨迹边界 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 简中 | RGB 2560×1440 | 5 | 25 | 45 | 137 | 40 | 146 |
| 英文 | RGB 2560×1440 | 5 | 25 | 50 | 137 | 40 | 146 |

按上方尺寸表顺序，每版文字数为 4、3、45、33、11、41，内嵌图标为 8、0、21、0、1、10。审计检查最终字体与墨迹边界、纹理、绑定、本地化、预算三色条与八行明细、局势标题和地点活动页。沿用 `FORBIDDEN_MARKS`、`Poster.reserve` 和 PNG 回读像素比对，另查六段纯色金线、入口保护区和箭头连续性。逐张目检两版成图。未发现点状装饰、重叠、内容裁切、越界、缺字、缺图或未解析绑定。下表仅列控件文字，纯图标不计入文字数。

### HUD 和一级汇总行，每版共 7 条

| 位置 | 中文 | English |
| --- | --- | --- |
| HUD | 9.30<br>+6.2%<br>+50.5%<br>24 / 187 | 9.30<br>+6.2%<br>+50.5%<br>24 / 187 |
| 一级汇总 | 购买力<br>+50.5%<br>69585.90 / 46230.00 | Purchasing power<br>+50.5%<br>69585.90 / 46230.00 |

### 恩格尔曲线工具提示，每版 45 条

| 位置 | 中文 | English |
| --- | --- | --- |
| 标题 | 全部阶层恩格尔预算<br>全国预算 | All Estates Engel Budget<br>National Budget |
| 必需 | 必需<br>53.7%<br>37376.30 | Required<br>53.7%<br>37376.30 |
| 日用 | 日用<br>29.2%<br>20305.50 | Daily<br>29.2%<br>20305.50 |
| 奢侈 | 奢侈<br>17.1%<br>11904.10 | Luxury<br>17.1%<br>11904.10 |
| 总计 | 可支配资金预算<br>69585.90 | Disposable funds budget<br>69585.90 |
| 计算 | 计算依据<br>可支配资金 / 固定篮子<br>69585.90 / 46230.00  (+23355.90 ) | Calculation<br>Funds / fixed basket<br>69585.90 / 46230.00  (+23355.90 ) |
| 购买力 | 购买力倍数 (y)<br>F / B = 1.505×   (y − 1 = +50.5%) | Purchasing power (y)<br>F / B = 1.505×   (y − 1 = +50.5%) |
| 表头 | 商品目标<br>占比<br>参考价金额 | Goods targets<br>Share<br>At reference prices |
| 小麦 | 小麦<br>24.4%<br>15240.00 | Wheat<br>24.4%<br>15240.00 |
| 布匹 | 布匹<br>16.8%<br>10480.00 | Cloth<br>16.8%<br>10480.00 |
| 葡萄酒 | 葡萄酒<br>13.5%<br>8420.00 | Wine<br>13.5%<br>8420.00 |
| 木材 | 木材<br>12.6%<br>7840.00 | Lumber<br>12.6%<br>7840.00 |
| 咖啡 | 咖啡<br>10.3%<br>6440.00 | Coffee<br>10.3%<br>6440.00 |
| 家具 | 家具<br>9.3%<br>5780.00 | Furniture<br>9.3%<br>5780.00 |
| 盐 | 盐<br>7.0%<br>4360.00 | Salt<br>7.0%<br>4360.00 |
| 胡椒 | 胡椒<br>6.3%<br>3910.00 | Pepper<br>6.3%<br>3910.00 |

### 咖啡馆时代，每版 33 条

| 位置 | 中文 | English |
| --- | --- | --- |
| 标题 | 咖啡馆时代 | Age of Coffeehouses |
| 全球概况 | 全球热潮<br>27<br>已定型国家<br>9 | Global Reach<br>27<br>Resolved<br>9 |
| 开始日期 | 开始日期<br>1450.1.1 | Start Date<br>1450.1.1 |
| 明细 | 明细<br>咖啡馆时代 结果 | Breakdown<br>Age of Coffeehouses Outcomes |
| 本国概况 | 本国概况<br>热潮普及<br>40%<br>深入流行<br>15% | Domestic Overview<br>Hot Spread<br>40%<br>Established<br>15% |
| 供需和倍率 | 市场供应<br>24.0<br>市场需求<br>18.0<br>风尚倍率<br>1.20x | Supply<br>24.0<br>Demand<br>18.0<br>Fashion Mult.<br>1.20x |
| 立场 | 本国立场<br>+42 / 100 | National Stance<br>+42 / 100 |
| 三种结局与变化 | 排斥 (0.5x)<br>传统 (1.0x)<br>痴迷 (2.0x)<br>+2.00 | Rejection (0.5x)<br>Tradition (1.0x)<br>Obsession (2.0x)<br>+2.00 |
| 政策 | 国家政策 | National Policy |
| 严管 | 严管<br>传播 −35% | Restrict<br>−35% Spread |
| 忽视 | 忽视<br>保持现状 | Ignore<br>Laissez-faire |
| 促进 | 促进<br>传播 +35% | Promote<br>+35% Spread |

### 维也纳地点框，每版 11 条

| 位置 | 中文 | English |
| --- | --- | --- |
| 窗口标题 | 维也纳城市 | City of Vienna |
| 省份 | 省份<br>下奥地利 | Province<br>Lower Austria |
| 食物 | 省份食物<br>+12.50 | Provincial Food<br>+12.50 |
| 地点卡 | 0/2<br>维也纳<br>II级要塞<br>维也纳 (92%) | 0/2<br>Vienna<br>Level II<br>Vienna (92%) |
| 生活水平按钮与人口 | 11.8<br>64.0K | 11.8<br>64.0K |

### 地点生活水平详情，每版 41 条

| 位置 | 中文 | English |
| --- | --- | --- |
| 窗口标题 | 维也纳的生活水平<br>按世界均值划分高、中、低三档。 | Living standard in Vienna<br>Tiers are based on the world average. |
| 标签页 | 生活水平<br>购买力<br>商品替代 | Living standard<br>Purchasing power<br>Substitution |
| 档次与本地值 | 生活水平 高<br>11.8 | Living Standard High<br>11.8 |
| 均值比较 | 高于本国均值<br>+2.5<br>本国 9.3    世界 7.6 | Above national average<br>+2.5<br>Nation 9.3    World 7.6 |
| 阶层表头 | 本地与各阶层<br>阶层<br>人口(千)<br>生活水平<br>较本国均值 | Local total and estates<br>Estate<br>Population (k)<br>Living std.<br>vs. national mean |
| 本地 | 本地<br>64.0<br>11.8<br>+2.5 | Local total<br>64.0<br>11.8<br>+2.5 |
| 贵族 | 贵族<br>2.0<br>39.4<br>+5.2 | Nobles<br>2.0<br>39.4<br>+5.2 |
| 教士 | 教士<br>3.0<br>19.8<br>-1.3 | Clergy<br>3.0<br>19.8<br>-1.3 |
| 市民 | 市民<br>15.0<br>16.6<br>+3.4 | Burghers<br>15.0<br>16.6<br>+3.4 |
| 平民 | 平民<br>44.0<br>8.4<br>+1.7 | Commoners<br>44.0<br>8.4<br>+1.7 |
| 影响 | 本地影响<br>迁徙吸引力<br>+0.237<br>人口增长<br>高水平增益 | Local effects<br>Migration attraction<br>+0.237<br>Population growth<br>High standard bonus |
| 增长说明 | 生活水平低于 0.1 时，人口增长率降低 0.1 个百分点，高于 10 时提高 0.1 个百分点。 | Below 0.1, growth falls by 0.1 percentage points. Above 10, it rises by 0.1 points. |

## PNG 校验值

| 文件 | SHA-256 |
| --- | --- |
| sol_ui_20261222_16x9.png | eede28e6e25c64353509b8ebcb51d0ad7fc6a61a4b2878b04508bf5c75bbcec4 |
| sol_ui_20261222_16x9_en.png | b0762f1b7f85aa4d0f9589db6338acac11b683406fae841f59d89ba42d75eb1c |

## 复核与回归

先合成六块界面的投影，再逐块贴图。独立合成每块界面与其背景，核对金框只占外缘 3 px，框内无标注，箭杆连续。加入允许的边框、引线后，与最终画面逐像素对照，每版六块全部一致。PNG 回读后再与整幅 RGB 画面比对。恩格尔明细滚动区高 224 单位，八行各 28 单位，溢出为零。

`--lang all --audit` 为每种语言连续启动两个独立渲染进程。每个 PNG 的两次 SHA-256 均与上表一致。另从两版最终 PNG 独立抽查三个入口金框及引线的实际像素，验证 3 px 宽度和连续性。每种语言都拒绝了 17 个禁用字符及独立句点。中文、英文、脚本路径、成图路径、组合去重和无关任务共 6 项知识路由检查通过。

```powershell
& $env:EU5_PYTHON scripts/gen_brief.py
& $env:EU5_PYTHON scripts/validate.py --changed
& $env:EU5_PYTHON -B -m pytest -q -p no:cacheprovider --tb=short .eu5-base/scripts/test_ai_context_tasks.py
& $env:EU5_PYTHON -B -m pytest -q -p no:cacheprovider --tb=short scripts/test_sol_demand_context.py
& $env:EU5_PYTHON -B -m pytest -q -p no:cacheprovider --tb=short `
    scripts/test_sol_location_window.py `
    scripts/test_sol_substitution_ui.py::SubstitutionUI::test_detail_tabs_and_national_balance_geometry `
    scripts/test_sol_substitution_ui.py::SubstitutionUI::test_location_detail_visibility_and_native_action_footer `
    scripts/test_sol_substitution_ui.py::SubstitutionUI::test_location_button_is_shipped_by_both_base_targets `
    scripts/test_sol_lshud_ui.py::LivingStandardHUD::test_generated_outputs_and_localization_encoding `
    scripts/test_sol_lshud_ui.py::LivingStandardHUD::test_unified_power_and_engel_actual_hud_attachments `
    scripts/test_sol_lshud_ui.py::LivingStandardHUD::test_purchasing_power_tooltip_axis `
    scripts/test_sol_lshud_ui.py::LivingStandardHUD::test_each_section_previews_and_selects_its_map_mode `
    scripts/test_sol_engel_ui.py `
    scripts/test_sol_obsession_situations.py::test_fashion_titles_and_heat_maps `
    scripts/test_sol_obsession_situations.py::test_panels_use_native_read_only_widgets `
    scripts/test_sol_obsession_situations.py::test_all_panel_tooltips_have_concept_subtitles_and_native_content
```

本次静态验证覆盖 102 个文件，无错误。共享库知识测试通过 10 项和 28 个子测试，本地知识测试通过 12 项和 41 个子测试。地点窗口、详情切换、HUD、购买力刻度、地图模式、恩格尔和局势界面核心回归通过 42 项和 50 个子测试。合计通过 64 项和 119 个子测试。原有恩格尔测试与调色板代码产生 13 条 Pillow `getdata()` 弃用警告。

### 源文件核对范围

本任务只读取 `src/`。整个任务起止均有 492 个文件，其中 20 个 GUI 文件的内容发生并行变更，路径与同期商品倍率箭头任务的 `tmp/arrow_strict_pow2_20261222/changed.txt` 中全部 20 个源文件一致。覆盖 stable、独立版、PP 和 JTG 的 HUD、地图提示、地点商品页、商品替代提示及经济面板。保留并行工作，未回滚。整个任务窗口无法报告源文件零差异。

在并行生成结束后，再次单独运行 `--lang all --audit`。本次复跑前后 492 个文件逐项一致，汇总 SHA-256 均为 `b92571ba4436b4c5d3b36865d93f0375bf0897fc7b15e5eb7cec63d7e94ebdaa`。计算方式为按完整路径排序，取每个文件的大写 SHA-256、空格及相对仓库根目录的 Windows 路径，每行用 LF 连接，末尾无换行，以 UTF-8 计算 SHA-256。
