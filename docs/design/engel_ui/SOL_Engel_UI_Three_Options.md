# 恩格尔曲线工作状态 UI：方案一变体（定稿）

日期：2026-11-11　分支：`codex/engel-curves`
选定方案：**方案一的变体** —— 不动现有购买力条，只在"购买力"行上加第 2 层 tooltip；
鼠标指哪个阶层，就显示哪个阶层的恩格尔状态；内容 = 严谨百分比 + 一个多段饼图。

状态（2026-11-13）：**经济后端与真实前端已接入五目标 `src/`，离线验证完成，实机验收待做**。总行展示所有阶层汇总；游戏输出已移除演示数，改读最终需求支出缓存。下方保留早期演示版记录。

## 真实后端接入更新（2026-11-13，优先于演示版记录）

用户已确认展示**最终需求支出**。游戏输出现在只读恩格尔真实缓存，标注“不代表实际成交”；按当前价核算替代与求解后的潜在需求。总行汇总全部阶层；国家/总行无单一段号。缺缓存/关闭时留空，零篮子不定义y、零总额不定义占比。`runtime/`是使用离线执行真实effects计算缓存后渲染的新预览，非实机截图。`implemented/`只保留早期演示版审阅记录。

## 演示版实现记录（真实绑定已由上节取代）

- `scripts/sol_engel_ui.py` 拥有演示金额、按金额汇总和12个提示类型；由 `scripts/gen_sol_ls_gui.py` 生成 stable/standalone 的 `SOL_engel_tooltips.gui` 与双语本地化。
- 地点与国家的六行购买力容器挂接提示；阶层名称保留原版阶层提示，资金/基准数字保留原解释。PP/JTG重建自己的界面时继承挂接，M&T继承基础UI。
- 演示不读取当前经济数值、不执行脚本、不改变购买力条。各阶层有不同样例；国家样例按阶层分别加权。总行先加总三类金额，再求占比，绝不冒充平民池。
- 金额统一两位、百分比一位，饼图直接使用同一组未归一化金额。演示y使用样例资金/样例B0，与屏幕上真实购买力条明确分离。
- 地点单一池显示段号；总行与国家汇总不对应单一段，显示“—”。部族零篮子，y和占比为“—”，金额零、不画饼图。
- 最新预览及外框状态fixture：`implemented/`。后续接真实后端需替换数据适配层；不得把演示数写入经济缓存。

以下为2026-11-11原型记录；其中总行=平民、无数据只留空及未接入src的描述已被上述用户决定取代。

---

## 1. 交互与位置

| 项 | 决定 |
|---|---|
| 触发 | 悬停某一行购买力（总行或任一阶层行） |
| 显示 | 该行对应资金池的恩格尔状态 tooltip（同一时刻只有一个） |
| 位置 | 现有地点 tooltip / 国家 situation 面板的 6 行购买力，**版式零改动** |
| 实现挂点 | 每行的容器 widget 加 `tooltipwidget = { using = <对应阶层的 tooltip 类型> }` |
| 不做什么 | 不改条、不改行高、不加游标、不加堆叠带、不加 HUD 条、不加新面板 |

## 2. Tooltip 内容

```
┌ [必需图标] 平民 · 恩格尔曲线状态 ──────────────────────┐
│ 购买力 y   所在段    参考篮子                          │
│ 1.37       2/16      1 249                             │
│ ───────────────────────────────────────────────        │
│        ╭───────╮    ▌ 必需  61.2%   762.4              │
│        │ 饼图   │    ▌ 日用  27.4%   341.2             │
│        ╰───────╯    ▌ 奢侈  11.4%   141.9              │
│ ───────────────────────────────────────────────        │
│ y = 可支配资金 / 固定参考篮子支出；段号为 16 段表内的  │
│ 位置。指数 0.5 / 1 / 1.5 为示范参数，尚未按存档校准。  │
└────────────────────────────────────────────────────────┘
```

- **百分比**：`=1%` 精度一位小数，来自脚本值 `*_share_*_display`，不四舍五入到整数。
- **金额**：两位小数，来自 `*_amount_*_display`；三类之和 = `B·y`。
- **饼图**：`piechart` + 三个 `pieslice`，值 61.2 / 27.4 / 11.4 由引擎归一化，
  颜色为三档固定色（必需 196,138,62 · 日用 104,158,92 · 奢侈 128,138,150），
  与行内文字色一致。
- **口径**：`y` 用固定参考篮子 `B0`，与现有条的展示用 `B` 是两个分母，注释行明说。

## 3. 多段条调研结论（你问的"EO5 是否原生支持"）

**原生支持，但没人用它画"进度"。**

| 证据 | 内容 |
|---|---|
| `outliner_entries.gui:6537` | `barchart { direction = vertical  barslice_no_highlight{texture value color} ×2 }`，市场食物存量/缺口两段 |
| `combat_tooltips.gui:2908` | 同一 `barchart`，三个 `barslice`（正规军/雇佣兵/征召兵），带各自 `tooltipwidget` |
| `guelphs_and_ghibellines.gui:7`, `:1229` | 两处 `barchart` |
| 全量计数 | `barslice` 17 次，`pieslice` 366 次、`pieslice_no_highlight` 427 次 |
| `progressbars.gui` | `type progressbar = progressbar { gfxtype = progressbargfx }`——进度条是**单值**控件 |

结论：
1. **多段条 = `barchart` + 多个 `barslice`**，值由引擎归一化成占宽比例，支持 `direction = vertical` 与逐片 `tooltipwidget`。**这就是原生多段条**，可行性没问题。
2. 它只有 4 个香草用例，且全部用在"构成占比"（食物存量、兵源构成），没有一个当进度条用；
   而 `pieslice` 有 793 处。也就是说：**多段条能用但很冷门，饼图才是这套 UI 的常用语汇**。
3. `progressbar` 本身只接受单值 + 满/空两张纹理，无法叠成多段；想要"三色分段进度"只能拿
   `barchart` 或三个并排 `progressbar` 手动分宽——后者正是我在已废弃的方案二里做的事。

因此本方案用**饼图**而非多段条：同样是多段构成，793 处用例、零自定义分宽逻辑。

> 渲染器侧同样支持：`engine.py:_barchart` 读 `barslice`/`barslice_no_highlight`，
> `engine.py:_pie` 读 `pieslice`。注意 `_pie` **只认 `pieslice`**，写成
> `pieslice_no_highlight` 会得到 0×0 的空图——这一点是实渲染时踩到的。

## 4. 交付物

| 文件 | 说明 |
|---|---|
| `proto_engel_tooltip.gui` | 原型：`engel_tier_row` + `engel_estate_tooltip`（`ContextualTooltipType`） |
| `engel_tooltip_v3.png` | 离线渲染器输出，1600×1200（`--scale 2`） |
| `_render/mocks_engel.json` | 9 个脚本值 + tooltip 元数据 mock |
| `_render/main_menu/localization/simp_chinese/` | 原型本地化 + 三份 SOL UI 词表副本（仅供渲染器读取） |
| `_render/main_menu/gfx/interface/sol_proto/tier_need.dds` | 标题图标（渲染器资源根所需） |

复现命令（在工作区根目录）：

```powershell
$env:PYTHONUTF8='1'
& $env:EU5_PYTHON .eu5-base/ai_gui_assessment/renderer/run.py `
  --workspace . --mod-root docs\design\engel_ui\_render `
  --gui-file docs/design/engel_ui/proto_engel_tooltip.gui `
  --name engel_estate_tooltip `
  --mocks docs/design/engel_ui/_render/mocks_engel.json `
  --output engel_tooltip_v3.png --output-root "$PWD\docs\design\engel_ui" --scale 2
```

## 5. 渲染验证

| 项 | 结果 |
|---|---|
| 未解析表达式 | 29 条，**全部**是香草 tooltip 外框（`UIAction.*` / `ExtraTooltipInfo.*` / `UsesTimerLocking` / `PdxGuiWidget.IsTooltipLocked`），`engel_*` 0 条 |
| 缺失纹理 | 0 |
| 缺失本地化 | 0 |
| 饼图 | 三色像素 1407 / 770 / 394，比例 54.7 / 29.9 / 15.3%（目标 61.2 / 27.4 / 11.4%，偏差来自饼环纹理抗锯齿与图例色块） |
| 数值单元格 | 逐格像素检测均有字形，非占位符 |
| 尺寸 | 整框 519×272 GUI 单位（`y`/段/篮子三列 + 饼图 + 三行 + 注释） |

## 6. 接进 `src/` 时需要做的（尚未做）

1. `gen_sol_ls_gui.py` 的 `balance_row()`：给每个池的容器 widget 挂 `tooltipwidget`，
   共 6 个（总行 + 5 阶层；总行 = 平民共享池口径）。
2. 脚本值：`engel_y_display`、`engel_segment_display`、`engel_basket_display`、
   `engel_share_{need,daily,luxury}_display`、`engel_amount_{need,daily,luxury}_display`。
   前三个可由现有 `*_liquid_display` / `*_base_display` 推导；三类支出需恩格尔运行时接线。
3. 本地化：`SOL_ENGEL_TT_*` 四个键 + 复用现有 `SOL_SUBTIER_*`。
4. 运行时未接线前，tooltip 只能显示 `–`（沿用"没有数据就留空"的约定），不造数。

## 7. 已知限制

- 原型用 mock 数值，**不是实机数据**；实机需恩格尔运行时。
- 饼图三色比例与文字百分比存在抗锯齿级偏差，显示时以文字为准（契约：比例数字是权威）。
- 29 条未解析表达式是渲染器对香草 tooltip 外框的已知缺口，不是本方案引入的。

## 2026-11-13 实现验证

- `scripts/test_sol_engel_ui.py`：4项通过；原购买力界面 `test_sol_ui_f_route.py`：5项通过。
- PP校验修正为木材预期0成员，与既有排除木材规则一致。`test_sol_pp_compat.py`：11项通过；本工作树测试需设置 `SOL_PP_ROOT` 指向 `C:/Users/Hades/Documents/code/prosper-or-perish-upstream/mod/Prosper or Perish (Population Growth & Food Rework)`。
- `gen_sol_ls_gui.py --check` 通过；`validate.py --changed` 验证14个文件，无错误。
- `implemented/commoners_zh.png`、`commoners_en.png`、`total_zh.png`、`empty_zh.png` 均从生成后的真实GUI类型渲染。外框状态由 `frame_mocks.json` 明确提供；演示经济数值来自UI生成源本身，不由渲染mock补造。四张预览未解析表达式、缺失纹理、本地化均为0。
- 尚未部署/启动游戏验证；实际hover命中、二层提示锁定、不同UI缩放仍须实机验收。

渲染复现：在工作树根目录使用eu5解释器运行 `.eu5-base/ai_gui_assessment/renderer/run.py --workspace . --mod-root src/stable --name sol_engel_local_commoners_tooltip --mocks docs/design/engel_ui/implemented/frame_mocks.json --output commoners_zh.png --output-root docs/design/engel_ui/implemented --width 440 --height 330 --scale 2`。英文加 `--language english`；国家总计类型为 `sol_engel_country_total_tooltip`，零篮子为 `sol_engel_local_tribesmen_tooltip`。

## 后端接线后的最终验证

- 130项相关回归通过：完整恩格尔、五目标实际effects、原价格预算、外部需求、PP/M&T/JTG兼容、奴隶零需求、SOL、调度及新UI。
- 独立离线曲线3项与查看工具5项通过。共享任务上下文5项通过，后端任务词/文件路由及负例均验证。
- `gen_sol_chain.py --target all --check`通过，`validate.py --changed`验证26个文件无错误，差异格式检查通过。
- `runtime/`中文、英文、总行、零篮子、待计算预览均无未知表达式、纹理或本地化缺失；数据来自离线执行生成effects，不是游戏存档。
- 更广泛的旧商品UI套件仍有6个失败与1个错误：旧香草复制/模板预期、hover行数、PP组数、M&T旧SOL_BUTTON测试接口。与此前预算计划记录的类别一致；相关goods_details/market_tooltips及M&T生成器无本次内容差异，未作为新恩格尔测试通过项。
- 未部署、未启动游戏；原生定点范围、实际刷新/悬停、多人与性能A/B仍待实机验收。参数是用户确认沿用的默认配置，尚未按实际存档校准。

## 2026-11-13 实机挂接错误修复

用户日志确认 `using = sol_engel_*_tooltip` 把type错误展开为tooltipwidget的多子项/属性。共享行生成器改为单个type实例，实例显式覆盖标题/图标/概念行以隔离父提示覆盖。已更新11个HUD、地点/国家面板消费者。4项项目UI测试、28项共享渲染器测试通过；实际HUD六行挂接及标题逐项展开通过，`runtime/attached_nobles_zh.png`无未知表达式/纹理/本地化缺失。五目标生成check通过，29文件静态验证无错误。尚需重新构建并重启游戏确认原日志不再出现。
