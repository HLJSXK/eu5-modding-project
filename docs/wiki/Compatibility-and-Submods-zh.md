# 兼容性与子模组

> 🌐 **Language / 语言**: [English](Compatibility-and-Submods-en) · **简体中文**

---

## 一、通用兼容性与存档规则

- **强烈建议开新档**：旧存档可以正常加载，读档时不会再触发全图重算，各项缓存会在后续月度/年度脉冲逐步刷新（人类玩家会在首月收到一次版本更新提示），市场价格与缓存也需要若干个月才能趋于稳定。
- **严禁同时启用 `Standard of Living` 与 `SOL Standalone`**：二者是互斥的完整版 / 精简版替代关系。
- **同一时间最多只启用一个兼容子模组**：`SOL-PP`、`SOL-M&T` 与 `SOL-JTG` 都会替换 SOL 的共享核心脚本入口，不能混装叠加。
- **其他修改人口需求或商品的模组**：在没有专用兼容补丁的情况下，任何改动原版商品或人口需求的模组都会与 SOL 的校准冲突。欢迎到 Discord / QQ 群 / 创意工坊反馈兼容需求。

---

## 二、界面集成：Construction Manager、Glorp UI、伟大工程与第三方模组接口

- **Construction Manager 与 Glorp UI**。两个 SOL 版本均基于 [Construction Manager](https://steamcommunity.com/sharedfiles/filedetails/?id=3736668860) 2.2.21 生成地点窗口。启用自动化时，按 CMF、CM、SOL 的顺序加载。启用 CM 后，直接单击或按住 Ctrl 或 Shift 单击升级建筑，都会保留该建筑的自动扩建设置。若使用 Glorp UI，请放在 CM 与 SOL 之前，SOL 会将其统计栏与折叠按钮下移一行。
- **原生内置伟大工程（Great Projects）兼容**：完整版、`SOL Standalone` 与 `SOL-M&T` 均已直接内嵌[伟大工程（Towards Victory - Great Project）](https://github.com/HLJSXK/eu5-towards-victory/wiki)的奇观按钮、侧边栏与队列关闭钩子（`tv_location_wonders_button`、`tv_location_wonders_panel`）。只要把 SOL（或 `SOL-M&T`）排在伟大工程**下方**，两个模组即可无缝共存。
- **给其他模组作者的复用接口**：
  - **地点窗口** 在主卡人口按钮前插入 `sol_location_living_standard_button = {}`，在窗口根挂载 `sol_location_detail_panel = {}`。在每处打开建造队列的动作前加入 `using = sol_location_detail_close_on_queue`。
  - **建筑生活水平修正**：在以 SOL 为依赖的子模组中，可在建筑的 `modifier = { ... }` 块直接使用 `local_sol_living_standard`（固定值）与 `local_sol_living_standard_modifier`（百分比）。

---

## 三、官方兼容子模组详情

所有官方兼容补丁均收录于[SOL 兼容子模组创意工坊合集](https://steamcommunity.com/workshop/filedetails/?id=3769554515)。**子模组必须同时排在 SOL 与对应主大修模组下方。**

### A. SOL-PP 兼容子模组（适配 `Prosper or Perish 0.10.0`）

- **必需模组与加载顺序**：
  1. Community Mod Framework（`2.*`）
  2. [Prosper or Perish](https://steamcommunity.com/sharedfiles/filedetails/?id=3613232232)（`0.10.0`）
  3. Standard of Living
  4. **SOL-PP Compatibility Submod**
- **经济主导权**：
  - 默认由 PP 完全负责经济平衡、食物、气候、地点基础值、道路价格与重叠的战争地点修正。
  - SOL 全部 7 组受开关控制的经济平衡功能在兼容状态下**默认关闭**，可通过 CMF 专属开关 **`启用SOL经济平衡（PP兼容）？`** 按需重新开启。
- **商品、替代组与界面规则**：
  - 基于 1340 PP+SOL 存档重新校准消费篮子（贵族 `×2`、教士 `×2`、市民 `×1.537383`、平民 `×1.706804`）。
  - 将 PP 的 **`silk`（丝绸）** 加入 **`奢侈品`** 替代组作为第 7 名成员（占初始奢侈品预算的 `1/7`）。
  - 将 **`lumber`（木材）** 与 **`victuals`（粮秣）** 的 SOL 人口消费与记账全部清零（保留 PP 自身的 `victuals` 贸易/建筑/后勤用途）。
  - 直接将共享 SOL 生活水平按钮注入 PP 自带的 `pp_location_card` 地点窗口中。

### B. SOL-M&T 兼容子模组（适配 `MEIOU and Taxes 0.2.13`）

- **必需模组与加载顺序**：
  1. Community Mod Framework（`2.*`）
  2. [MEIOU and Taxes](https://steamcommunity.com/sharedfiles/filedetails/?id=3735059838)（`0.2.13`）
  3. Standard of Living
  4. **SOL-M&T Compatibility Submod**
- **经济主导权**：
  - 默认完全尊重 M&T 对商品、价格、食物、RGO、建筑、道路与静态经济/气候/粮价修正的主导权。
  - 可在 CMF 中通过默认关闭的 **`启用SOL经济平衡（M&T兼容）？`** 按需启用 SOL 的开关控经济项。
- **商品、EPBM 与界面规则**：
  - 基于完整 M&T 商品定义重建全部 56 种 SOL 商品（对 `camels` 等 1.4 新增原版商品采用原版兜底），对贵族篮子先乘兼容专用的 **`×2`** 倍率再按 M&T 默认价格反比例缩放数量，清零奴隶需求，保持玉米/小米/稻米均等化与劳工工具需求 `0.002`。
  - 对接 M&T 的 **EPBM** 建筑维护体系：在不改动 M&T 本身国家扣费的前提下，将可归属的国内地产建筑维护费写入 SOL 的五个地点维护变量。
  - 融合 M&T 地点窗口、SOL 生活水平按钮与伟大工程奇观接口。

### C. SOL-JTG 兼容子模组（适配 `Just Goods 1.1` / EU5 `1.4`）

- **必需模组与加载顺序**：
  1. Community Mod Framework（`2.*`）
  2. [Just Goods](https://steamcommunity.com/sharedfiles/filedetails/?id=3785316314)（`1.1`）
  3. Standard of Living
  4. **SOL-JTG Compatibility Submod**
- **86 种商品全替代与校准**：
  - 接管 Just Goods 新增的 **30 种直接消费需求商品**（保留其余 12 种工业/无人口需求商品不动），彻底抵消其原版财富、发展度、大洲/次大陆门槛及全部奴隶商品需求。
  - 按 1340 JTG 各国中位数重新校准全部 **86 种需求商品**（贵族 `×1.2329`、教士 `×0.8648`、市民 `×0.8361`、平民 `×0.8650`），并将 30 种新商品全部并入 SOL 的 **20 个替代组**，同步扩展地点/局势/商品悬浮窗与六槽位 HUD：
    - **粗制品**：`+ plaster`（石膏）
    - **蛋白质**：`+ meat, cheese`（肉类、奶酪）
    - **调味**：`+ ginger, turmeric`（生姜、姜黄）
    - **取暖**：`+ candles, tallow, palm oil, whale oil`（蜡烛、牛脂、棕榈油、鲸油）
    - **家用**：`+ soap, pewterware, candles, tallow, palm oil, whale oil`（肥皂、锡镴器皿、蜡烛、牛脂、棕榈油、鲸油）
    - **祭祀**：`+ aromatics, bells`（芳香物、钟铃）
    - **书写**：`+ optics, precision instruments`（光学仪器、精密仪器）
    - **奢侈品**：`+ brassware, clocks, cosmetics, mirrors, ornaments, perfume, silverware, aromatics, bells`（黄铜器、钟表、化妆品、镜子、饰品、香水、银器、芳香物、钟铃）
    - **香料**：`+ cardamom, cinnamon, nutmeg, star anise, vanilla, ginger, turmeric`（豆蔻、肉桂、肉豆蔻、八角、香草、生姜、姜黄）
    - **珍宝**：`+ jade, diamonds, obsidian`（玉石、钻石、黑曜石）
  - 保留 JTG 当前的 `lazaretto`（隔离所）定义，同时同步 SOL 的生活水平修正钩子。*（建议开新档，旧档转化未经充分验证。）*
