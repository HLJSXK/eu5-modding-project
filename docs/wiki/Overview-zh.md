# 总览

> 🌐 **Language / 语言**: [English](Overview-en) · **简体中文**
>
> **模组名称**：`[v1.4] Standard of Living`（`hades.sol`）· **当前版本**：`v261118` · **适配游戏**：EU5 `1.4.*` beta
> **必需前置**：[Community Mod Framework (CMF) 2.x](https://steamcommunity.com/sharedfiles/filedetails/?id=3692202776)（`SOL Standalone` 不需要）· **开档建议**：大版本更新后强烈建议开新档。

## 模组缘起与设计目标

在原版欧陆风云5（EU5）中，人口商品需求基本固定在较低水平，主要由发展度缩放。各阶层挣到的钱花不出去，只能在金库里堆起巨额存款；市场需求反而要靠国家不断建造终端消费建筑、自己掏钱买货才能维持运转。

**Standard of Living（SOL）** 从底层重构了这条经济闭环：

- **收入闭合的人口消费**：各阶层实际消费能力由当地未征税财富、非王室贸易收入、地产建筑维护费和全国存款压力共同决定；发展度不再放大或限制人口需求。
- **价格驱动的商品替代**：人口按“整组”订阅商品类别，并在 20 个替代组内部根据市场价格把需求从昂贵或缺货的商品转向便宜的可替代品。
- **超越金钱的生活水平**：独立出“生活水平”指标，将医院、清洁水务、工业污染与文化建筑计入生活质量，直接影响当地移民吸引力、人口增长速度与全球年度排名。
- **反滚雪球与更严苛的战争平衡**：通过时代经济递增、更昂贵的建设与道路成本、食物-繁荣度双向反馈及高额战争代价，抑制中后期无脑滚雪球。

## 五个发布目标

| 发布目标 | Mod ID | 包含内容 | 是否需要 CMF |
|---|---|---|---|
| **[v1.4] Standard of Living** | `hades.sol` | 完整版：购买力需求、国家级求解器、商品替代、生活水平系统、四格 HUD 与四地图模式，以及全部经济、食物和战争平衡改动 | 是（`2.*`） |
| **SOL Standalone** | `hades.sol_standalone` | 精简独立版：仅含核心 SOL 系统（购买力需求、求解器、商品替代、生活水平、HUD 与地图模式），不含任何经济/食物/战争平衡改动。严禁与完整版同时启用 | 否 |
| **SOL-PP 兼容子模组** | — | 适配 **Prosper or Perish（`0.10.0`）**，默认保留 PP 经济主导权，并处理 `silk`、`lumber` 与 `victuals` 规则 | 是（`2.*`） |
| **SOL-M&T 兼容子模组** | — | 适配 **MEIOU and Taxes（`0.2.13`）**，默认保留 M&T 经济主导权与 EPBM 维护费账目 | 是（`2.*`） |
| **SOL-JTG 兼容子模组** | — | 适配 **Just Goods（`1.1`）**，接管全部 30 种新增直接需求商品，并将替代组与界面扩展至 86 种商品 | 是（`2.*`） |

> **关于 `SOL Standalone` 的重要提醒**：如果不带完整版的反滚雪球平衡改动单独启用 `SOL Standalone`，经济滚雪球速度会明显加快。除非你明确只需要核心需求/替代/界面系统并自行搭配其他平衡模组，否则强烈建议游玩完整的 **Standard of Living**。

> **EU5 `1.3` 玩家请注意**：如果你停留在默认的 `1.3` 正式版，请使用独立的 [Standard of Living (v1.3)](https://steamcommunity.com/sharedfiles/filedetails/?id=3698931463) 条目，切勿同时启用 `1.3` 与 `1.4` 两个版本。

## 版本演进简史

- **EU5 1.1（`SOL 1.1`）**：曾包含商品替代组和按阶层划分的恩格尔曲线。
- **EU5 1.2–1.3**：由于游戏引擎改动破坏了原有接口，这段时期仅保留基于收入的购买力需求；恩格尔曲线、文化/宗教偏好及市场中心稀缺修正均已退役。
- **EU5 1.4（`beta`）**：以全新的国家级框架恢复**商品替代**；正式分离**生活水平**与**购买力**；用**四格左侧信息栏**与**四张地图模式**替代旧版局势面板；新增**直接财富读取**、**按商业容量加权的贸易收入分配**与**食物-繁荣度双向反馈**；在地点窗口原生融合 **Construction Manager 2.2.21** 与**伟大工程（Great Projects）**；并移除读档 GUI 回调以根除联机 OOS 隐患。

## 致谢

SOL 在很大程度上建立在以下两个现已停更模组的思路与基础之上：

- [SoL Based Pop Demands](https://steamcommunity.com/sharedfiles/filedetails/?id=3618308174)（作者：**1onepower**）
- [Anti Snowballing](https://steamcommunity.com/sharedfiles/filedetails/?id=3644897537)（作者：**Ethereal**）

## 社区与相关链接

- **Wiki 首页**：[Home](Home)
- **更新日志**：[版本更新记录](Changelog-zh)
- **Steam 兼容子模组合集**：[创意工坊合集](https://steamcommunity.com/workshop/filedetails/?id=3769554515)
- **Discord**：[加入 SOL Discord 服务器](https://discord.gg/Yy87G2hBHz)
- **QQ 交流群**：`1070041687`
- **Bilibili 中文视频指南**：[BV17uDKBuEXX](https://www.bilibili.com/video/BV17uDKBuEXX/)
