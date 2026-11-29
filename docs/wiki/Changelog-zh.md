# 更新日志

> 🌐 **Language / 语言**: [English](Changelog-en) · **简体中文** · [Wiki 首页](Home)
>
> **版本号说明**：各版本采用 `YYMMDD` 日期编号，同步覆盖 EU5 `1.4.*` beta 的全部五个发布目标（`Standard of Living`、`SOL Standalone`、`SOL-PP`、`SOL-M&T`、`SOL-JTG`）。

---

## `v261118`（2026-11-18）

### 贸易收入分配与购买力
- **新增按商业容量加权的非王室贸易收入**（[购买力与人口需求](Purchasing-Power-and-Demand-zh)）：
  - 提取国家非王室月度贸易池（`max(0, monthly_trade_income ÷ modifier:trade_income − monthly_trade_income)`）并纳入各阶层可支配预算。
  - 先按有主陆地地点的有效商业容量（`max(0, 1 + local_merchant_capacity_modifier) × local_merchant_capacity`）分配至各地点，再按当地五阶层相对政治力量（`local_relative_estate_power`）切分至各阶层。
  - 采用归属校验缓存，确保易手地点不会泄露前任宗主的贸易份额；在现有的“玩家每月 / AI 每年”调度下同步计入购买力、千人均年化生活水平与国家级求解器目标。

### 食物产出与行动价格调整
- **上调自给农业产出**（[经济与战争平衡](Economic-and-War-Balance-zh)）：
  - 在 `Standard of Living` 与 `SOL-JTG` 中将 `NLocation.SUBSISTENCE_AGRICULTURE` 由原版 `0.8` 提高至每千自给人口每月 **`0.9` 食物**（`SOL Standalone` 不包含此项；`SOL-PP` 与 `SOL-M&T` 屏蔽此定义以保留各自大修原值）。
- **清理部分行动价格覆盖**：
  - 移除 SOL 对 `pilgrimage_action`、`head_of_cabinet_promotion`、`rtr_rein_in_area_price` 与 `intervene_in_italian_campaign_price` 的 `TRY_REPLACE` 价格覆盖（同步清理 `SOL-M&T` 中的对应条目），恢复这些行动在 EU5 `1.4` 中的原版资源花费。

### 多目标同步
- 将全部五个目标（`Standard of Living`、`SOL Standalone`、`SOL-PP`、`SOL-M&T`、`SOL-JTG`）的元数据版本号及旧档迁移标记统一更新为 `v261118`。

---

## `v261113`（2026-11-13）

### 联机 OOS 修复与生命周期重构
- **移除导致读档 OOS 的旧 GUI 回调**（[购买力与人口需求](Purchasing-Power-and-Demand-zh)）：
  - 彻底删除曾引发多人联机读档不同步的三个旧版 GUI 生命周期调用及注册项（`SOL_migration_caller.gui`）。
  - 开新局世界缓存初始化改为原生 `on_game_started_after_lobby` 触发，新局版本标记 `SOL_migration_<YYMMDD>_seen` 改由 `on_game_start` 写入。
  - **读档时不再触发全图重算**，而是直接沿用存档内已有缓存直至下一次计划脉冲；新占领或殖民且无缓存的地点先给予中性 `0` 增量等待下次求解；旧档在首个玩家月度脉冲向全体人类玩家触发一次迁移弹窗。
  - 在代码仓新增可选的 OOS 追踪与对比诊断工具（`scripts/sol_oos.py`）。

### 直接财富读取与实际阶层扣税
- **废除基于控制力反推的财富估算**：
  - 改为直接读取 EU5 `1.4` 的 `location_potential_tax_base` 作为地点财富，并按实际税收 `location_tax_base × 阶层税率` 扣减，从而让低控制力或零控制力地点未被征走的本地财富完整留在各阶层收入池中。

### 食物、气候与时代递增平衡调整
- **繁荣度 / 荒废度 ↔ 食物消耗双向反馈**（[经济与战争平衡](Economic-and-War-Balance-zh)）：
  - 在 `Standard of Living` 与 `SOL-JTG` 中为原版 `prosperity` 与 `devastation` 注入 `local_pop_food_consumption = 0.40`：全人口类型在满繁荣时食物消耗 `+40%`，满荒废时 `−40%`。
- **粮价与饥荒的月度繁荣度反馈**（`Standard of Living` 与 `SOL-JTG`）：
  - 为 `cheap_food_in_location` / `expensive_food_in_location` 分别增加 `+0.005` / `−0.004` `local_monthly_prosperity`，并为 `province_starving` 追加 `−0.01`（每月额外 `−1` 个百分点）繁荣度惩罚。
- **回调普通冬季食物惩罚**：
  - 移除了普通冬季的额外食物惩罚，恢复原版普通冬季数值（保留加重的 `raised_levies` 征召惩罚与缓和后的小冰期修正）。
- **时代经济递增调整**：
  - 移除了第 2–6 时代 `+10%～+50%` 的人口食物消耗惩罚。
  - 将第 1–6 时代的全局每月繁荣度修正由 `−0.15%～+0.10%` 调整为 `−0.25%`、`−0.20%`、`−0.15%`、`−0.10%`、`−0.05%`、`0%`。

### 界面与兼容子模组重构
- **Glorp UI `1.4` 与伟大工程地点窗口集成**（[界面与地图模式](Interface-and-Map-Modes-zh)）：
  - 将 `Standard of Living` 与 `SOL Standalone` 的地点窗口重新基于纯净 **Glorp UI `1.4`**（`3601047146`）生成，并直接集成 **[伟大工程（Great Projects）](https://github.com/HLJSXK/eu5-towards-victory/wiki)** 奇观按钮、侧边栏与队列关闭钩子（`SOL-M&T` 窗口同步适配）。
- **三大兼容子模组更新**（[兼容性与子模组](Compatibility-and-Submods-zh)）：
  - **`SOL-PP`**：针对 **Prosper or Perish `0.10.0`**（`967cadbe`）重构。默认由 PP 掌管全部经济平衡（SOL 的 7 组经济开关改为默认关闭的 `启用SOL经济平衡（PP兼容）？`）；将 PP `silk` 加入`奢侈品`替代组，将 `victuals` 与 `lumber` 的 SOL 人口需求清零，基于 1340 PP+SOL 存档重新校准消费篮子，并将 SOL 按钮注入 PP 的 `pp_location_card` 窗口。
  - **`SOL-JTG`**：适配 **Just Goods `1.1`** / EU5 `1.4`。从旧版 26 种中性商品扩展为将**全部 30 种 Just Goods 直接需求商品（共 86 种商品）**并入 SOL 的 20 个替代组，按 1340 各国中位数完成 86 种商品重新校准，同步扩展面板/悬浮窗/HUD 至 86 种商品，并保留 JTG 的 `lazaretto` 定义同时挂接 SOL 生活水平修正。
  - **`SOL-M&T`**：针对 **M&T `0.2.13`** 完成校验，对贵族篮子在按 M&T 价格反比例缩放前引入兼容专用 `×2` 倍率，并与 M&T 对齐 `province_starving` 定义权。

---

## `v261024`（2026-10-24 —— 10 月大版本更新）

### 恢复国家级商品替代
- **价格驱动的商品替代体系**（[商品替代](Goods-Substitution-zh)）：
  - 在 EU5 `1.4` 上重建替代系统：将 **56 种商品**划入 **3 个档次下的 20 个替代组**（共 67 条归属），实行阶层整组消费、**7 档市场价格权重**（`×2.0` 至 `×0.25`）以及市场断供自动退出。
  - 通过轻量级缓存驱动的 **`商品替代（某商品）`** 国家自动修正生效，保留并正确相乘外部需求修正；可在 CMF 中通过 `启用商品替代？` 开关控制。

### 独立生活水平系统
- **正式分离生活水平与购买力**（[生活水平系统](Living-Standard-zh)）：
  - 购买力仍是决定人口商品需求的唯一输入；生活水平（`生活水平 = 固定值之和 + max(0, 1 + 百分比之和) × 千人均年流动资金`）仅反映实际生活质量，不产生金币也不改动需求。
  - 新增两种原生位置修正类型（`local_sol_living_standard` 与 `local_sol_living_standard_modifier`）并覆盖首批 **17 种建筑**（医院、隔离所、疫病院、引水渠、特色医疗建筑、制革/腐化/钢铁污染厂、剧院、歌剧院与图书馆），随建筑等级与投入品满足率原生缩放。
  - 实装生活水平人口反馈：当地移民吸引力（每点 SOL `+0.02`，于 SOL `25` 达到 `+0.50` 上限）与人口增长（SOL `< 0.1` 时 `−0.1` 个百分点，SOL `> 10` 时 `+0.1` 个百分点），以及高/中/低等级与每年 `1 月 1 日` 刷新的全国及五阶层世界排名。

### 全新界面与四个地图模式
- **四格 SOL 信息栏与四个地图模式**（[界面与地图模式](Interface-and-Map-Modes-zh)）：
  - 隐藏旧版“生活水平”局势界面（`visible = { always = no }`），在左侧国家按钮下方新增 `570×36` 的**四格 SOL 信息栏**（生活水平与同比、购买力、直接展示最多 6 个正向替代商品图标的商品替代、全球排名；兼容 Glorp UI）。
  - 新增 **4 个自定义地图模式**（`SOL生活水平`、`SOL购买力`、`SOL商品替代`、`SOL排行榜`），支持悬停预览、左键切换与专属手绘图标，在商品/市场悬浮窗补充替代组信息，并在无主地点隐藏 SOL 按钮。

### 1340 校准、清零奴隶需求与 AI 年度调度
- **基础消费篮子重校准与求解器优化**（[购买力与人口需求](Purchasing-Power-and-Demand-zh)）：
  - 按 1340 年各国中位数重新校准 56 种商品基准篮子（贵族 `×1`、教士 `×2`、平民 `×4`、市民约 `×0.66`），关闭发展度倍率与 33% 购买端加价（`DEVELOPMENT_SCALE_ON_DEMAND = 0`、`POP_NEEDS_INCOME_SCALE = 1`），抵消全部原版发展度/财富门槛，并将所有目标中的奴隶商品需求清零。
  - 默认启用 AI 周年计算（CMF `性能优化` 中的 `降低AI运算频率`）以配合四类 `4×4` 精确求解 + 209 顶点严格不恶化遍历，并同步更新 `SOL Standalone`、`SOL-PP`、`SOL-M&T` 与 `SOL-JTG` 至 EU5 `1.4.*` beta。
