# SOL 双语宣传图审计（2026-12-19）

## 六张成图

全部成图为 2560 × 1440 RGB PNG。逐张核验 PNG 结构、解码尺寸、模式和逐像素回读，并复看 840 像素宽缩略图。下表的禁用符指文本中的装饰点或菱形。边界框涵盖文字及阴影、图标、面板边缘和分隔线等。图表本身的叠加填充、曲线交叉和标签所在底色不计作碰撞。

| 图片 | 字节 | 标签 | 边界框 | 字体与字符组合 | 禁用符 | 重叠 | 越界 | 缺字 | PNG |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| [性能中文](../../assets/sol_performance_20261216_16x9.png) | 2596583 | 85 | 140 | 131 | 0 | 0 | 0 | 0 | 通过 |
| [性能英文](../../assets/sol_performance_20261216_16x9_en.png) | 2579054 | 85 | 140 | 158 | 0 | 0 | 0 | 0 | 通过 |
| [恩格尔中文](../../assets/sol_engel_20261216_16x9.png) | 2817364 | 54 | 110 | 119 | 0 | 0 | 0 | 0 | 通过 |
| [恩格尔英文](../../assets/sol_engel_20261216_16x9_en.png) | 2777824 | 54 | 110 | 130 | 0 | 0 | 0 | 0 | 通过 |
| [风尚中文](../../assets/sol_obsession_20261216_16x9.png) | 2336458 | 35 | 79 | 107 | 0 | 0 | 0 | 0 | 通过 |
| [风尚英文](../../assets/sol_obsession_20261216_16x9_en.png) | 2286564 | 35 | 79 | 102 | 0 | 0 | 0 | 0 | 通过 |

## 清理与防回归

三套图的版本号后均使用竖线。标题带、政策卡及图表填充改用低对比底纹，避免重复菱纹。保留图例色块、数据虚线、政策箭头和原有数据。

| 生成器 | 中文移除中点 | 英文移除中点 | 文字处理 | 每版图形处理 |
| --- | ---: | ---: | --- | --- |
| [性能](../../scripts/gen_sol_perf_infographic.py) | 3 | 3 | 顶栏、存档说明、1692 实测与折算说明 | 无独立圆点或菱形标记，清理柱体及色标菱纹。数值与单位间距固定为 14 像素 |
| [恩格尔](../../scripts/gen_sol_engel_infographic.py) | 6 | 6 | 顶栏、购买力图注、消费层和界面列表 | 3 条虚线各移除 2 个交点菱形，保留完整虚线段和曲线边界 |
| [风尚](../../scripts/gen_sol_obsession_infographic.py) | 7 | 10 | 顶栏、商品列表、统计口径、政策修正和英文日期。中文日期原为单空格 | 移除 3 个峰顶圆点、标题两侧 2 个菱形和图标两侧 6 个菱形。保留细金线，底栏 3 个菱形改为等间距竖金线 |

三套生成器在共用的 `Poster.text` 中检查最终字符串，动态拼接的标签也会在绘制前检查。对三个入口分别注入 U+00B7、U+2022、U+2219、U+2027、U+30FB、U+25C6、U+25C7、U+25CF、U+25CB，27 次均触发拒绝。复核全部 348 个标签，英文句点只用于小数或 `vs.`、`Avg.`、`Prev.`。再次渲染的六张图与落盘文件像素一致。

## 风尚海报改版

两版保留红色卷轴，正文采用上下通栏。以主图上沿至底栏下沿的 1210 像素为正文高度，主图占 53.6%，三联卡占 33.2%，底栏占 6.6%（整图的 5.6%）。余下 80 像素用于分隔标题和间距。每版有 35 个标签，低于 38 个的上限。每版含 7 枚图标。

| 区域 | 左上角 | 宽 × 高 | 文字标签 | 图标 |
| --- | --- | --- | ---: | ---: |
| 顶栏 | 中央绶带 (540, 2) | 1480 × 206 | 2 | 1 |
| 全球风尚扩散 | (60, 214) | 2440 × 648 | 19 | 3 |
| 政策分隔标题 | (60, 862) | 2440 × 64 | 1 | 0 |
| 三联卡 | (60, 926)、(884, 926)、(1708, 926) | 每张 792 × 402，间距 32 | 9 | 3 |
| 单行底栏 | (60, 1344) | 2440 × 80 | 4 | 0 |

绘图区为 2222 × 342 像素，横轴每 75 年一格。三联卡使用 SOL 的封印卷轴、天平和皇冠图标。英文卡片采用常规字宽的 Noto Serif Bold，各行按大写字母高度对齐基线。[生成器](../../scripts/gen_sol_obsession_infographic.py)每版检查 79 个边界框。

## 全球风尚扩散的读法

通栏主图使用实机观察局 `0761c49e`，三种商品的主要波峰在同一纵轴下都能辨认。原始统计在 `tmp/obsession_replay/ground_truth_0761c49e.json.gz`，取 [提取器](../../tools/obsession_replay/extract_trace.py) 的 `frames[].world.<good>.hot20`，即该商品在全球的活跃地点数。每个地点独立计数，三条曲线不相加。其余两局的烟草峰值分别为 9,008 和 4,480，统一纵轴时会压低茶叶曲线的可读性。

[留存表](sol_obsession_0761c49e.csv)覆盖 1342 至 1802 年，每十年 4 月 1 日一帧，共 47 帧。全部 141 个值已核对原档与分区合计。图中用直线连接样本，1350 和 1800 是显示范围的边界，端点在相邻帧间线性插值。峰顶不绘制标记。最高采样值分别为咖啡 1552 年 2,877，烟草 1722 年 2,529，茶 1532 年 898。未做累计、平滑或分品种缩放。原档受 Git 忽略时，脚本仍可用 CSV 和固定 SHA-256 复算。

[观察局归档说明](../design/obsession/109_InGame_Calibration_And_Replay_Verification_20261216.md)记录了三个世界。该图只展示一局旧存档的全球趋势。图例日期来自当前规则，不能据此推断该局每个市场的实际到货时间。

## 风尚数值核对

- [配置](../../data/sol_obsession_config.json)的 `fixed.origin_start` 与[实装脚本](../../src/stable/in_game/common/scripted_effects/SOL_obs_effects.txt)的也门起源窗口一致，为 1440–1460 年。1520 年开放美洲烟草跨洋试销。1600 年开放茶叶向欧洲的出口传播，世界其他地区可以更早饮茶。
- [政策行动](../../src/stable/in_game/common/generic_actions/SOL_obs_situation_actions.txt)、[立场显示值](../../src/stable/in_game/common/script_values/SOL_obs_situation_values.txt)、[修正表](../../src/stable/main_menu/common/static_modifiers/SOL_obs_modifiers.txt)和[结算条件](../../src/stable/in_game/common/scripted_triggers/SOL_obs_situation_triggers.txt)覆盖三种商品。箭头表示可能走向。忽视只移除政策加成，不能保证传统结局。百分比是立场修正，卡片底部说明永久结局对该商品需求的影响。
- [事件目录](../../src/stable/in_game/events/)中四个命名空间合计 54 个唯一事件，含 13 个历史 DHE、33 个通用、6 个传承和 2 个[茶咖转向](../../src/stable/in_game/events/SOL_obs_events.txt)。[局势](../../src/stable/in_game/common/situations/SOL_obs_situations.txt)共 3 个。18 个解锁包括 9 项特权、2 项改革、3 种建筑、3 项内阁行动和 1 项议会议题。

| 政策或结局 | 海报数值及含义 | 当前附加效果 |
| --- | --- | --- |
| Restrict | −280% 立场态度 | 稳定度投资效率 +10%，进口效率 −5% |
| Ignore | 0% 立场态度 | 无政策修正 |
| Promote | +260% 立场态度 | 进口效率 +5%，稳定度投资效率 −10% |
| Rejection | 立场到 −100，该商品人口需求 −50% | 文化传统 +10%，思潮增长 −5% |
| Tradition | 立场在两端之间且满足退潮结算条件，恢复基准需求 | 稳定度投资效率 +5% |
| Obsession | 立场到 +100，该商品人口需求 +100% | 思潮增长 +10%，文化传统 −5% |

## 恩格尔数据核对

由 [曲线配置](../../data/engel_curves.json)、[商品组](../../data/goods_weights.csv)、[篮子](../../data/pop_group_baskets.csv)、[价格](../../data/demand_price_table.csv) 和 [需求量](../../data/target_demand.csv) 重算的结果与 [tables.json](engel_curves/tables.json) 完全一致。共有 7 种人口、20 个替代组、56 种商品和 67 条商品归组记录。部落民的订阅为空。

士兵示例使用预算份额。购买力 y 为可用资金除以固定参考篮子成本。图例按 [SOL_ls_ui_l_english.yml](../../src/stable/main_menu/localization/english/SOL_ls_ui_l_english.yml) 的 SOL_SUBTIER 词条依次显示 Required、Daily、Luxury。面积图和横条图各自核对全部 9 个比例。0.3× 的三个显示值因独立舍入合计 99.9%，原始分数合计 100%。

下表按绘制顺序记录每个标签。单元格内的换行区分独立标签，底栏的竖金线由绘图代码生成。

## 性能，每版 85 个标签

| 位置 | 中文 | English |
| --- | --- | --- |
| 主标题与副标 | SOL 性能优化实测<br>EU5 1.4 \| 脚本瓶颈 (BN) | SOL Performance Benchmark<br>EU5 1.4 \| Script Bottleneck (BN) |
| 新旧版本 | −70.3%<br>新版 SOL 较上一版 | -70.3%<br>New SOL vs. Previous |
| 增量 | +27.4%<br>恩格尔与痴迷增量 | +27.4%<br>Engel & Obsession Cost |
| 均速及硬件 | 26.4<br>秒/年<br>450 年全开均速<br>14600KF + 32G DDR4 实测 | 26.4<br>s/yr<br>450-Yr Full-On Avg.<br>Tested on 14600KF + 32G DDR4 |
| 存档体积 | −180 MiB<br>存档体积瘦身<br>debug 文本存档，常规仅数十 MB | −180 MiB<br>Save File Slimming<br>Debug text saves; normal: tens of MB |
| 同存档标题 | 1692 同存档对比 | 1692 Same-Save Comparison |
| 图例及参考线 | 原版<br>上一版 SOL<br>新版经济<br>痴迷<br>原版 5.91 | Vanilla<br>Prev. SOL<br>New Econ<br>Obsession<br>Vanilla 5.91 |
| 原版 | 5.91<br>5.91<br>原版 | 5.91<br>5.91<br>Vanilla |
| 上一版 | 5.91<br>15.49<br>21.39<br>3.6× 原版<br>上一版 | 5.91<br>15.49<br>21.39<br>3.6× Vanilla<br>Previous |
| 新版 | 5.88<br>4.60<br>10.48<br>SOL −70.3%<br>新版 | 5.88<br>4.60<br>10.48<br>SOL −70.3%<br>New |
| 新版全开 | 5.19<br>6.54<br>1.60<br>13.34<br>较新版 +27.4%<br>新版恩格尔痴迷 | 5.19<br>6.54<br>1.60<br>13.34<br>+27.4% vs. New<br>New + Engel/Obs |
| 演进标题 | 450 年全开演进（1342–1792） | 450-Year Full-On Progression (1342–1792) |
| 图例及折算说明 | 原版<br>SOL 经济<br>痴迷<br>1692 实测，其余按 B+A2 折算 | Vanilla<br>SOL Econ<br>Obsession<br>1692 Measured, Others B+A2 Projected |
| 1342 | 8.16<br>7.81<br>16.52<br>1342 | 8.16<br>7.81<br>16.52<br>1342 |
| 1392 | 6.73<br>6.17<br>13.43<br>1392 | 6.73<br>6.17<br>13.43<br>1392 |
| 1442 | 9.35<br>6.68<br>16.50<br>1442 | 9.35<br>6.68<br>16.50<br>1442 |
| 1492 | 5.97<br>5.85<br>12.21<br>1492 | 5.97<br>5.85<br>12.21<br>1492 |
| 1543 | 6.72<br>6.82<br>13.98<br>1543 | 6.72<br>6.82<br>13.98<br>1543 |
| 1592 | 9.74<br>6.78<br>17.22<br>1592 | 9.74<br>6.78<br>17.22<br>1592 |
| 1642 | 6.59<br>7.58<br>15.34<br>1642 | 6.59<br>7.58<br>15.34<br>1642 |
| 1692 | 5.19<br>6.54<br>1.60<br>13.34<br>1692<br>实测 | 5.19<br>6.54<br>1.60<br>13.34<br>1692<br>Measured |
| 1742 | 6.43<br>6.44<br>13.87<br>1742 | 6.43<br>6.44<br>13.87<br>1742 |
| 1792 | 5.98<br>7.34<br>14.04<br>1792 | 5.98<br>7.34<br>14.04<br>1792 |

## 恩格尔曲线，每版 54 个标签

| 位置 | 中文 | English |
| --- | --- | --- |
| 主标题与副标 | SOL 恩格尔曲线<br>EU5 1.4 \| 消费结构与替代 | SOL Engel Curves<br>EU5 1.4 \| Budgets & Substitution |
| 面积图标题 | 购买力与消费结构演进 | How Purchasing Power Shapes the Budget |
| 图例 | 必需品<br>改善品<br>奢侈品 | Required<br>Daily<br>Luxury |
| 图注 | 士兵阶层示例，购买力 0.1×–10× | Soldiers — Purchasing power y = 0.1×–10× |
| 纵轴 | 0%<br>25%<br>50%<br>75%<br>100% | 0%<br>25%<br>50%<br>75%<br>100% |
| 横轴 | 0.1×<br>0.3×<br>1.0×<br>3.0×<br>10× | 0.1×<br>0.3×<br>1.0×<br>3.0×<br>10× |
| 面积图低档 | 0.3× 贫困<br>54.3%<br>38.4%<br>7.2% | 0.3× Poor<br>54.3%<br>38.4%<br>7.2% |
| 面积图基准 | 1.0× 基准<br>36.8%<br>47.5%<br>15.7% | 1.0× Baseline<br>36.8%<br>47.5%<br>15.7% |
| 面积图高档 | 5.0× 豪奢<br>16.6%<br>48.0%<br>35.4% | 5.0× Affluent<br>16.6%<br>48.0%<br>35.4% |
| 横条图标题 | 三档生活水平篮子对比 | Budget Shares by Living Standard |
| 图例 | 必需品<br>改善品<br>奢侈品 | Required<br>Daily<br>Luxury |
| 横条图低档 | 0.3× 贫困<br>54.3%<br>38.4%<br>7.2% | 0.3× Poor<br>54.3%<br>38.4%<br>7.2% |
| 横条图基准 | 1.0× 基准<br>36.8%<br>47.5%<br>15.7% | 1.0× Baseline<br>36.8%<br>47.5%<br>15.7% |
| 横条图高档 | 5.0× 豪奢<br>16.6%<br>48.0%<br>35.4% | 5.0× Affluent<br>16.6%<br>48.0%<br>35.4% |
| 机制区标题 | 核心机制联动 | How It Works |
| 消费层 | 3 大消费层<br>必需、改善、奢侈 | 3 Spending Tiers<br>Required, Daily, Luxury |
| 替代组 | 20 替代组<br>56 种商品价高平替 | 20 Substitution Groups<br>Prices shift demand for 56 goods |
| 人口篮子 | 7 阶层篮子<br>贵族至农民独立核算 | 7 Pop Types<br>Baskets from nobles to peasants |
| 界面 | 全界面实装<br>地点、国家、地图模式 | In-Game Views<br>Location, Country, Map Modes |

## 风尚，每版 35 个标签

| 位置 | 中文 | English |
| --- | --- | --- |
| 主标题与副标 | SOL 痴迷与风尚<br>EU5 1.4 \| 咖啡 / 茶 / 烟草 | SOL Fashion & Obsession<br>EU5 1.4 \| Coffee, Tea & Tobacco |
| 通栏主图 | 全球风尚扩散 | Global Fashion Waves |
| 咖啡 | 咖啡<br>也门起源 1440–1460 | Coffee<br>Yemen 1440–1460 |
| 烟草 | 烟草<br>美洲跨洋试销 1520 | Tobacco<br>Trial imports 1520 |
| 茶 | 茶<br>茶叶入欧 1600 | Tea<br>To Europe 1600 |
| 统计口径 | 实机观察局：全球活跃地点数 | Observer Run: Active Locations Worldwide |
| 横轴 | 1350<br>1425<br>1500<br>1575<br>1650<br>1725<br>1800 | 1350<br>1425<br>1500<br>1575<br>1650<br>1725<br>1800 |
| 纵轴 | 0<br>1,000<br>2,000<br>3,000 | 0<br>1,000<br>2,000<br>3,000 |
| 分隔标题 | 国家政策与可能结局 | National Policy & Potential Outcomes |
| 暗红卡 | 严管 −280%<br>排斥<br>需求减半 | Restrict −280%<br>Rejection<br>Half demand |
| 岩蓝卡 | 忽视 0%<br>传统<br>基准需求 | Ignore 0%<br>Tradition<br>Base demand |
| 祖母绿卡 | 促进 +260%<br>痴迷<br>需求翻倍 | Promote +260%<br>Obsession<br>Double demand |
| 底栏（单行） | 3 原生局势<br>54 风尚事件（含 13 历史事件）<br>18 原生解锁<br>茶咖之争 | 3 Native Situations<br>54 Fashion Events (13 Historical)<br>18 Native Unlocks<br>Coffee vs. Tea |

## PNG 文件校验值

| 文件 | SHA-256 |
| --- | --- |
| sol_performance_20261216_16x9.png | 85ddf7b69673b07c294daa24fde5aeb6aac2149bd0304bde1de60eedf3211abc |
| sol_performance_20261216_16x9_en.png | 61b642e1385112c5e921036832a8989137511968832188464c981f7ff056b47e |
| sol_engel_20261216_16x9.png | 5458defbded9c568ca0fe1daedfe6b957bd77ce4c5dfd711d0ac2396caebc58d |
| sol_engel_20261216_16x9_en.png | 15cbc95acd2de814bf727f034c948a193e6e68aadf8bc15c13623c2204cc3bd7 |
| sol_obsession_20261216_16x9.png | 372d77b9528ef9beff7ddf5991a436e850733dac67b45fc076a0294cc7b5e73c |
| sol_obsession_20261216_16x9_en.png | bb3212e32978e87b95f376748b40c474983304e47cfb6c2aba85c4577e477a25 |

## 复现与测试

在仓库根目录执行以下 PowerShell 命令。默认生成中文，--lang en 只生成英文，--lang all 生成两版。--audit 额外输出边界坐标，基础审计始终执行。

```powershell
$env:PYTHONUTF8='1'
$env:EU5_PYTHON='C:/Users/Hades/anaconda3/envs/eu5/python.exe'
& $env:EU5_PYTHON scripts/gen_sol_perf_infographic.py --lang all --audit
& $env:EU5_PYTHON scripts/gen_sol_engel_infographic.py --lang all --audit
& $env:EU5_PYTHON scripts/gen_sol_obsession_infographic.py --lang all --audit
& $env:EU5_PYTHON scripts/gen_brief.py
& $env:EU5_PYTHON scripts/validate.py --changed
& $env:EU5_PYTHON -B -m pytest -q -p no:cacheprovider --basetemp "tmp/poster-base-$([guid]::NewGuid())" .eu5-base/scripts/test_ai_context_tasks.py
& $env:EU5_PYTHON -B -m pytest -q -p no:cacheprovider --basetemp "tmp/poster-pytest-$([guid]::NewGuid())" scripts/test_parse_sol_profiler.py scripts/test_engel_curves.py scripts/test_sol_demand_context.py scripts/test_sol_obsession_historical_events.py scripts/test_sol_obsession_situations.py scripts/test_sol_obsession_coupling.py scripts/test_sol_obsession_art.py scripts/test_sol_obsession_trial.py
```

本地 795 项测试和 9 个子测试通过，共享库 9 项测试和 18 个子测试通过。两套测试在独立进程中执行。变更文件静态验证覆盖 3 个文件，未发现错误。三类宣传图均通过任务关键词、脚本路径、组合去重和无关任务检查。

已按渲染顺序复核表内 348 个标签，6 个 SHA-256 均与磁盘文件一致。保留原有 v261219 元数据和迁移文件，未启动游戏，未提交 Git。
