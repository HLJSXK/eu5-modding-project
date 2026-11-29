# SOL Obsession Trial 实机观察者测试手册

## 1. 测试目标与环境清单（零歧义路径）

本手册面向已部署的 **SOL Obsession Trial**（模组版本 261126，声明支持 EU5 1.4.*）。这是方案 C + C.1 守卫的标准单表月度版。每种商品每月服务一张活跃地点列表，无四桶轮转。先用测试集 A 验证加载、地图模式、P0 原语和存读档，再用测试集 B 记录传播并测量相对原版的性能与存档开销。

| 用途 | 绝对路径或标识 |
| --- | --- |
| 工作树 | C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project（分支 codex/obsession） |
| 模组源码（只读核对） | C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project/src/sol_obsession_trial/ |
| 已部署模组 | C:\Program Files (x86)\Steam\steamapps\common\Europa Universalis V\game\mod\sol_obsession_trial（ID hades.sol_obsession_trial） |
| 游戏可执行文件 | C:\Program Files (x86)\Steam\steamapps\common\Europa Universalis V\binaries\eu5.exe（启动参数 -debug_mode） |
| 播放集配置 | C:\Users\Hades\Documents\Paradox Interactive\Europa Universalis V\playsets.json |
| 游戏设置 | C:\Users\Hades\Documents\Paradox Interactive\Europa Universalis V\pdx_settings.json |
| 日志目录 | C:\Users\Hades\Documents\Paradox Interactive\Europa Universalis V\logs\ （debug.log、error.log、game.log） |
| 本地存档目录 | C:\Users\Hades\Documents\Paradox Interactive\Europa Universalis V\save games\ |
| 性能采样脚本 | C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project/tools/perf_monitor/eu5_perf_log.ps1 |
| 本次测试归档目录 | C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project/tmp/obsession_ingame_test_20261126/ |

以下相对路径均以工作树为起点。执行时新建指定归档目录及所需子目录。发现已有同名存档或归档文件时，保全原文件并报告冲突。禁止修改任何源码、已部署模组文件或采样脚本，禁止执行 `git commit`、`git checkout`、`git reset`、`git clean`，禁止删除任何既有 `tmp/` 目录或产物。禁止读取或输出环境变量及凭据。

## 2. 前置检查（启动前必核）

1. 确认部署目录存在。递归统计普通文件，包含 .metadata 内的文件，两边应各有 **12 个**。比较相对路径集合和逐文件 SHA-256，两边应完全相同。发现缺失、额外文件或哈希不一致时，记录前置检查失败并停止。
2. 以 UTF-8 读取 `playsets.json`。找到 `playsets` 中 `isActive` 为 `true` 的唯一播放集，检查其 `orderedListMods` 中的 `path` 和 `isEnabled`。A 和 B1 必须启用指向第 1 节部署目录的 `sol_obsession_trial/` 条目，禁用 SOL 本体及所有经济、地图与其他玩法模组。可保留经核实仅改字体的模组，须记录名称和路径。B2 必须禁用 `sol_obsession_trial/`，使用纯原版玩法。B 阶段如保留纯字体模组，两组必须保留相同条目。
3. 优先通过启动器调整播放集。若直接编辑 playsets.json，在 EU5 和启动器均退出后只改对应条目的启用状态，保存为 UTF-8，启动前重新核对。A2 使用简体中文界面。B1、B2 使用同一游戏版本、画质、DLC 和自动存档设置，且 pdx_settings.json 中 maximize_tick_speed 为 true。记录主菜单显示的游戏版本。
4. 启动前先确认上一轮游戏已退出，且所需日志已复制。记录本轮启动挂钟时间和三份源日志的存在状态、大小与最后修改时间。用以下命令启动 A、B1 或 B2。判定时只使用可归属本轮的记录。日志若追加，按本次启动边界截取判定范围，归档时仍复制完整文件。

~~~powershell
& 'C:\Program Files (x86)\Steam\steamapps\common\Europa Universalis V\binaries\eu5.exe' -debug_mode
~~~

## 3. 测试集 A：M1 实机 P0 原语与地图模式烟雾复验（必做闸门，约 5 分钟）

### A1 启动与元数据检查

等主菜单加载完成，检查本次启动的 debug.log。须同时出现以下两个片段（前面可带引擎前缀），且无涉及 pdx_mod_metadata 或 Expected member (short_description) 的报错。两条挂载均命中且无上述报错才通过。

~~~text
Mounted Data: C:/Program Files (x86)/Steam/steamapps/common/Europa Universalis V/game/mod/sol_obsession_trial/in_game
Mounted Data: C:/Program Files (x86)/Steam/steamapps/common/Europa Universalis V/game/mod/sol_obsession_trial/main_menu
~~~

### A2 1337 观察者开局与三张地图模式

1. 从主菜单新开 1337 年单人局，选择一个可进入游戏的国家并记录其名称。进入地图后保持暂停，用键盘左上角的 `~` / `§` 键打开调试控制台（按键随键盘布局而异），输入 `observe` 并按 Enter。确认玩家国家控制界面已切换为观察者界面，关闭控制台。B1 与 B2 使用相同的起始国家和操作。
2. 打开底部**经济地图模式**菜单，从左向右数到**第 4 列（index = 3，市场列）**。确认下表三项均可见，逐项点击并确认切换生效。三枚图标须正常显示，无白色或粉色占位方块。

| 简体中文名称 | 地图模式 ID | 截图命名用商品键 |
| --- | --- | --- |
| 咖啡热潮 | sol_obs_coffee | coffee |
| 茶热潮 | sol_obs_tea | tea |
| 烟草热潮 | sol_obs_tobacco | tobacco |

3. 在本次归档目录的 m1/ 下保存两张 PNG。m1_mapmode_menu.png 要拍全第 4 列及三项。m1_mapmode_tooltip.png 要在任一热潮模式下悬停于**有所有者的陆地地点**，同一画面看清地点名、热度与累积疲劳的两个数值。数值可以为零。打开成品确认两张均可读后，才将 A2 记为 PASS。

### A3 控制台 P0 探针

在已载入的 A 局保持暂停。先记下 debug.log 的当前行数或字节偏移，打开控制台并仅提交一次以下命令。探针会实际移动市场中心和易手，A 局专用于这一测试。

~~~text
effect sol_obs_run_p0_probe = yes
~~~

只检查执行后新增的 debug.log 行，忽略引擎前缀。下列七项必须全部出现。所有 SOL_OBS_P0_PROBE 行都不得以 ;FAIL 结尾，包括 initialized 和各计数诊断。

~~~text
SOL_OBS_P0_PROBE;single_list_coffee;PASS
SOL_OBS_P0_PROBE;single_list_tea;PASS
SOL_OBS_P0_PROBE;single_list_tobacco;PASS
SOL_OBS_P0_PROBE;center_relocation;PASS
SOL_OBS_P0_PROBE;center_swap;PASS
SOL_OBS_P0_PROBE;owner_transfer;PASS
SOL_OBS_P0_PROBE;merchant_power;PASS
~~~

商人力量项还必须有以下回读行。第一个数值是该国在市场内的商人力量，第二个是市场总商人力量。

~~~text
SOL_OBS_P0_PROBE;merchant_power_readback;[SCOPE.GetLocalVariable('sol_obs_p0_merchant_power').GetValue|5];[SCOPE.GetLocalVariable('sol_obs_p0_total_power').GetValue|5];PASS
~~~

上面一行是 Z_SOL_obs_p0_probe.txt 中的精确源码字符串。游戏会把方括号表达式替换为数值。要求两个数值均存在且结尾为 ;PASS，并在报告保留整条原始回读日志。

### A4 短程运行、存读档一致性与零错误门禁

1. 关闭控制台，以 5 速运行至 **1339-02-01** 并暂停，保存本地手动档 obs_m1_p0_1339.eu5。若对话框自动补扩展名，只输入 obs_m1_p0_1339。确认文件名正确、大小大于零，并复制到 m1/。在一张热潮地图上记录一个有所有者陆地地点的名称、地图 ID、热度与累积疲劳，供回读。
2. 检查本轮 debug.log。year=1338 与 year=1339 各须有 coffee、tea、tobacco 三条 SOL_OBS_ANNUAL，对应两次 1 月遥测。两年中 tea 和 tobacco 各自的 hot_markets 都必须 > 0。填入六条记录的计数，逐商品记录 active 从 1338 到 1339 是否上升，作为商旅接触后活跃地点开始增长的观测。active 持平或下降照实记录。年度汇总无法单独判定增长来源。日志的 month 是累计月数，按 year 识别年份。
3. 退回主菜单前，将完整 debug.log、error.log、game.log 复制到 m1/before_reload/。从主菜单读取 obs_m1_p0_1339.eu5，确认日期为 1339-02-01 且已暂停。若视角变回玩家，立即暂停并重新提交 observe。切回同一地图模式并悬停同一地点，核对两个数值与存档前显示一致。保持 5 速再跑六个月，至 **1339-08-01** 暂停。复制结束时的三份完整日志至 m1/。
4. 在启动、探针、短跑和读档阶段持续核查 `debug.log`、`error.log` 与 `game.log`。按第 5 节统计 `error.log` 和 `game.log` 中的 `SOL_obs` 相关错误，要求 **0**。`debug.log` 中如出现可归因于试装模组的加载或运行错误，也立即触发硬性中止闸门。特别核查 `merchant_power_in_market`、`Event target link 'owner'` 和三张试装地图及其 DDS 贴图的报错。

**硬性中止闸门。** A1–A4 任一项 FAIL，或 A 的任一阶段出现 SOL_obs 运行报错，立即暂停并中止 A。归档现有日志、截图及已生成的 A 存档，填写失败步骤、首条错误及证据路径并回报。禁止进入 B1 或 B2。A1–A4 全部 PASS 且 error_count 为 0 才进入 B。

## 4. 测试集 B：M3 配对观察者长跑（传播情况与标准单表性能基线）

**统一条件。** A 全绿后分别重启游戏做 B1 和 B2。两个独立新局均从 **1337-04-01** 开始，先暂停并执行 `observe`，确认观察者状态后按 5 速运行。使用同一游戏版本、DLC、画质、自动存档设置和 `maximize_tick_speed = true`。计时期间将 EU5 保持在前台，两个运行在正常推进时使用相同的原版地图模式和缩放。禁止在长跑档中执行 `sol_obs_run_p0_probe` 或使用 A 存档起跑。目标终点为 **1800-01-01**。只有时长受限才启用 **1750-01-01** 的最短方案，必须跨过 1740 节点。两组计划使用同一终点，记录实际终点及缩短原因。

### 两组通用的暂停、计时和存档动作

1. 在工作树根目录打开独立采样终端。确认当前只有本轮 EU5 进程，按各组命令启动采样，看到本轮进程已匹配且 CSV 已写入首条数据后回游戏解除暂停。记录解除起始暂停瞬间的 start_wallclock。
2. 两组在 **1470-01、1550-01、1650-01、1740-01、1800-01** 暂停并存档，以各月 1 日为操作目标。另在 **1350-01-01、1400-01-01、1450-01-01、1500-01-01、1600-01-01、1700-01-01、1750-01-01** 做仅计时的暂停点。提前监看日期。启用最短方案时，1750-01-01 同时作为终点和额外存档点，1800 节点标未到达。
3. 暂停时立即记录实际游戏日期及真实挂钟时间（本机日期、时分秒及 UTC 偏移），再操作存档或截图。处理完毕后在同一游戏日期恢复并记录恢复挂钟时间。将每次计划内或意外暂停写入本轮 `pauses`，为每个节点统计其暂停瞬间之前已结束的暂停秒数。同一时刻的重叠暂停只扣一次。终点暂停时间同时作为 `end_wallclock`。错过目标日期时记录实际日期，按第 5 节处理错过的端点，禁止用目标日期代填实测值或通过读档补计时。
4. 在规定的存档节点存本地手动档，名称见各组步骤。待保存完成后核对实际文件名，使用 PowerShell 的 `(Get-Item -LiteralPath '存档绝对路径').Length` 取字节数。若存档对话框自动补扩展名，则输入去掉 `.eu5` 的名称。仅计时的暂停点登记时间后立即恢复。

### Run B1（实验组，启用 SOL Obsession Trial）

按第 2 节核对播放集，并在本次 debug.log 中确认两条试装模组挂载记录。新开 1337 观察者局，保持暂停并启动采样。

~~~powershell
powershell -ExecutionPolicy Bypass -File tools\perf_monitor\eu5_perf_log.ps1 -IntervalSeconds 5 -OutDir tmp\obsession_ingame_test_20261126\perf_trial
~~~

| 游戏节点 | 本地存档名 | 截图 |
| --- | --- | --- |
| 1470-01 | obs_trial_1470.eu5 | 无 |
| 1550-01 | obs_trial_1550.eu5 | 三张 |
| 1650-01 | obs_trial_1650.eu5 | 三张 |
| 1740-01 | obs_trial_1740.eu5 | 三张 |
| 1800-01 | obs_trial_1800.eu5 | 无 |
| 1750-01（仅缩短方案） | obs_trial_1750.eu5 | 无 |

三个截图节点均保持暂停，缩放至欧亚或世界视野，然后固定视角，按 coffee、tea、tobacco 顺序切换三张地图模式。每次等地图着色后保存一个 PNG，文件名为 trial_<year>_<good>.png，共九张，放在 trial/。截图应可辨认模式和地图内容。拍完恢复原先的地图模式与缩放，再继续跑。

到终点暂停并记录结束时间，立即在采样终端按 Ctrl+C。完成终点存档后退出游戏。将完整的 debug.log、error.log、game.log 及各节点存档复制到 trial/，逐个登记并核对归档存档的字节数。保留 perf_trial/ 内采样脚本生成的 eu5_perf_<yyyyMMdd_HHmmss>.csv 和同名 .txt，并记录采样文件相对路径。脚本默认进程名为 eu5，省略 DurationMinutes 时持续至 Ctrl+C 或游戏进程退出。

debug.log 中 SOL_OBS_ANNUAL 带引擎写入的 **[HH:MM:SS] 真实挂钟时间戳**。保留每年三个商品各一行，按下列顺序解析字段。完整日志切勿中途清空或覆盖。

~~~text
SOL_OBS_ANNUAL;<good>;year=<年>;month=<累计月数>;active=<活跃地点数>;hot_markets=<热点市场数>;coffee_incumbents=<咖啡既有主导国数>;tea_incumbents=<茶既有主导国数>;tea_pivots=<累计茶转向数>
SOL_OBS_COFFEE_ORIGIN;<游戏内日期>;<地点显示名>
SOL_OBS_TEA_PIVOT;<游戏内日期>;<国家标签及显示名>
~~~

按原日志保存里程碑的游戏日期和显示文本。跨真实午夜时，结合采样的挂钟日期与日志顺序为年度时间戳补日期。年度时间戳用于核对 B1 的运行时间线，两组分段耗时统一使用 GUI 节点的挂钟时间计算。

### Run B2（对照组，纯原版观察者）

确认 B1 的完整日志和存档已经归档。在 playsets.json 或启动器中禁用 sol_obsession_trial/，按第 2 节复核后使用 -debug_mode 重启。检查本次 debug.log 无试装模组的两个挂载片段。全新开 1337-04-01 局，暂停并执行 observe，随后启动采样。

~~~powershell
powershell -ExecutionPolicy Bypass -File tools\perf_monitor\eu5_perf_log.ps1 -IntervalSeconds 5 -OutDir tmp\obsession_ingame_test_20261126\perf_vanilla
~~~

按相同的暂停、计时与存档操作完成 1470-01、1550-01、1650-01、1740-01、1800-01 节点，分别保存 obs_vanilla_1470.eu5、obs_vanilla_1550.eu5、obs_vanilla_1650.eu5、obs_vanilla_1740.eu5、obs_vanilla_1800.eu5。缩短方案在 1750-01-01 保存 obs_vanilla_1750.eu5。各节点的真实挂钟时间精确到秒，存档大小精确到字节。到终点暂停、记录时间、按 Ctrl+C 停采样并完成终点存档，退出游戏后将三份完整日志和存档复制到 vanilla/，保留 perf_vanilla/ 的 CSV 和 .txt。

## 5. 标准化交付清单与回报格式

### 归档清单

- tmp/obsession_ingame_test_20261126/m1/ 收录两张 PNG、A 存档及三份完整日志。退回主菜单前的日志另存 m1/before_reload/。
- tmp/obsession_ingame_test_20261126/trial/ 收录九张 PNG、B1 存档和三份完整日志。vanilla/ 收录 B2 存档和三份完整日志。缩短方案交付实际到达的节点及 1750 终点档。
- perf_trial/、perf_vanilla/ 分别收录性能 CSV 和硬件信息 .txt。报告引用实际相对文件名。
- tmp/obsession_ingame_test_20261126/test_report.json 为 UTF-8 JSON。A 中止时仍提交报告与已有证据。

### test_report.json 模板

保留全部固定键。A 的各状态值为 `PASS`、`FAIL`、`NOT_RUN`。B 的状态值为 `COMPLETE`（到达 1800-01-01 且交付齐全）、`SHORTENED`（按最短方案到达 1750-01-01 且交付齐全）、`INCOMPLETE`、`NOT_RUN`。缺必要存档、截图、日志或采样，或目标终点早于 1750-01-01，记为 `INCOMPLETE` 并在 `notes` 写明原因。未观测或无法计算的值填 `null`，列表无条目用 `[]`。计数及字节数为 JSON 整数，实际测得为零时填 `0`。归档文件路径相对本次归档目录，以正斜杠分隔。外部崩溃证据保留绝对路径。游戏日期用 `YYYY-MM-DD`，里程碑另外保留日志原始日期文本。挂钟用 `YYYY-MM-DDTHH:MM:SS±HH:MM`，计算须考虑日期和 UTC 偏移。

~~~json
{
  "game_version": null,
  "trial_mod_version": "261126",
  "start_country": null,
  "playsets": {"a": null, "b1": null, "b2": null},
  "m1_gate": {
    "status": "NOT_RUN",
    "a1_startup_metadata": "NOT_RUN",
    "a2_observer_map_modes": "NOT_RUN",
    "a3_p0_probe": "NOT_RUN",
    "a4_short_run_reload": "NOT_RUN",
    "probe": {
      "single_list_coffee": "NOT_RUN",
      "single_list_tea": "NOT_RUN",
      "single_list_tobacco": "NOT_RUN",
      "center_relocation": "NOT_RUN",
      "center_swap": "NOT_RUN",
      "owner_transfer": "NOT_RUN",
      "merchant_power": "NOT_RUN",
      "merchant_power_readback": null,
      "fail_count": null
    },
    "error_count": null,
    "annual_counts": {
      "1338": {"coffee": null, "tea": null, "tobacco": null},
      "1339": {"coffee": null, "tea": null, "tobacco": null}
    },
    "active_increased_1338_to_1339": {"coffee": null, "tea": null, "tobacco": null},
    "reload_tooltip": null,
    "screenshots": {"menu": null, "tooltip": null},
    "failure": null
  },
  "trial_run": {
    "status": "NOT_RUN",
    "start_wallclock": null,
    "end_wallclock": null,
    "end_game_date": null,
    "checkpoints": [],
    "pauses": [],
    "coffee_origin": null,
    "tea_pivots": [],
    "peak_active": {"coffee": null, "tea": null, "tobacco": null},
    "error_count": null,
    "screenshots": [],
    "perf_csv": null,
    "perf_info": null,
    "notes": []
  },
  "vanilla_run": {
    "status": "NOT_RUN",
    "start_wallclock": null,
    "end_wallclock": null,
    "end_game_date": null,
    "checkpoints": [],
    "pauses": [],
    "perf_csv": null,
    "perf_info": null,
    "notes": []
  },
  "comparison": {
    "segments_50y": [],
    "checkpoint_segments": [],
    "initial_partial_segment": null,
    "peak_period_1700_1750": null,
    "cpu_ram_range": null,
    "cpu_ram_peaks": {"trial": null, "vanilla": null},
    "save_size_deltas": []
  }
}
~~~

### 字段填法与计算

- `start_country` 填开局时选中的国家显示名。每条 `pauses` 填 `{"game_date":"YYYY-MM-DD","paused_wallclock":null,"resumed_wallclock":null,"reason":"…"}`。仅记录已经开始推进之后发生的暂停。终点暂停及中止时未恢复的暂停保留 `resumed_wallclock: null`。若某段暂停时间未知，受影响区间的净耗时填 `null`。
- 播放集字段每组填 {"name":"…","enabled_mods":[]}，enabled_mods 内每项为 {"name":"…","path":"…"}。A2 成功后 screenshots.menu 和 screenshots.tooltip 分别填 m1/m1_mapmode_menu.png 与 m1/m1_mapmode_tooltip.png。A3 的 merchant_power_readback 填整条原始日志，fail_count 填探针本次新增的 FAIL 行数。A4 的 reload_tooltip 填 {"map_mode":"…","location":"…","heat_before":0,"fatigue_before":0,"heat_after":0,"fatigue_after":0}，四个示例零值替换为实测数字。
- annual_counts 每个已观测的商品年份键填 {"month":0,"active":0,"hot_markets":0,"coffee_incumbents":0,"tea_incumbents":0,"tea_pivots":0}，各值替换为原日志整数。active_increased_1338_to_1339 按商品填布尔值。failure 填 {"step":"…","message":"…","evidence_paths":[]}，未失败时为 null。
- 两个 checkpoints 数组按目标日期排序。第 4 节每个节点均留一项，结构为 {"target_date":"YYYY-MM-DD","game_date":null,"wallclock":null,"cumulative_paused_seconds":null,"save_path":null,"save_bytes":null}。target_date 为 1 日，game_date 为实际暂停日期。只计时或未到达的节点，save_path 和 save_bytes 为 null。未到达的节点所有实测字段均为 null。开局时间来自 start_wallclock，开局游戏日期固定为 1337-04-01，开局累计暂停为 0。异常、缩短原因、暂停时间不明的范围和崩溃证据路径以字符串写入对应 notes。B1 的 screenshots 逐项填 PNG 相对路径。
- coffee_origin 填 {"date":null,"date_raw":"…","location":"…"}，每个 tea_pivots 元素为 {"date":null,"date_raw":"…","country_tag_and_name":"…"}。date 为可从原文确认的标准化游戏日期，date_raw 保留原文。按日志顺序保留全部转向记录。peak_active 每种商品填 {"year":0,"active":0}，取本组已取得的年度遥测中 active 最大的一年，同值取最早年份。
- A 与 B1 的 error_count 统计本轮 error.log 和 game.log 中可归因于试装模组的错误，包括 SOL_obs 路径或标识符，以及可由文件、作用域或地图模式追溯到试装模组的错误。以日志文件和原始记录位置为单位计数。同一原始日志的多份归档只算一次，不同时间的重复报错各计一次。缺日志导致无法确认总数时填 null，A4 无法确认零错误则判 FAIL。
- segments_50y 按 1350→1400、1400→1450、1450→1500、1500→1550、1550→1600、1600→1650、1650→1700、1700→1750、1750→1800 顺序填。每段结构为 {"from":"YYYY-MM-DD","to":"YYYY-MM-DD","months":600,"trial_ms_per_month":null,"vanilla_ms_per_month":null,"delta_ms_per_month":null,"delta_pct":null}。两端须有对应的实际 1 日计时数据。缺测、错过日期或累计暂停无法确认时，受影响的测量及依赖它的差值填 null。B 未开始时数组留空。只要 B 已开始，保留全部分段行并显式填缺测值。
- `checkpoint_segments` 使用相同结构，以开局和手动存档节点为端点，顺序为 1337-04-01→1470-01-01、1470→1550、1550→1650、1650→1740、1740→1800。最短方案将末段终点定为 1750-01-01。除开局外，简写年份的端点均为 1 月 1 日。各段 `months` 按 `12 × (结束年 − 开始年) + 结束月 − 开始月` 计算。B1、B2 实际终点不同但都取得 1750-01-01 计时数据时，末段比较到 1750-01-01。
- initial_partial_segment 使用同一结构，区间 1337-04-01→1350-01-01，months 为 153。peak_period_1700_1750 使用同一结构复制 1700-01-01→1750-01-01 的结果。每组区间净秒数 = 挂钟终点减起点的秒数 − 终点累计暂停秒数与起点累计暂停秒数之差。ms/月 = 净秒数 × 1000 ÷ 游戏月数。delta_ms_per_month = B1 − B2。delta_pct = 100 × 差值 ÷ B2，分母缺失或为 0 时填 null。先用未舍入值计算，落盘时保留至小数点后两位。截图、手动存档和菜单操作耗时通过累计暂停时间扣除。
- CPU/RAM 峰值取两组同一游戏区间，从开局到两组均在目标日期取得有效挂钟记录的最后一个共同节点。将该区间写入 `cpu_ram_range`，格式为 `{"from":"1337-04-01","to":"YYYY-MM-DD"}`，无共同节点时填 `null`。用各组对应的起止挂钟筛选 CSV 的 `time` 列，再计算 `eu5_cpu_cores`、`eu5_cpu_pct_of_all`、`max_core_pct`、`eu5_working_set_mb`、`eu5_private_mb` 各列最大值。按原列名填入 `cpu_ram_peaks.trial` 和 `cpu_ram_peaks.vanilla`。CPU 字段分别为等效逻辑核数、EU5 占总逻辑核百分比、系统最忙单核百分比。两个内存字段为采样脚本按 `1MB` 单位换算的工作集和私有内存。缺列或无有效样本时，对应字段填 `null`。
- save_size_deltas 按存档节点填 {"target_date":"YYYY-MM-DD","trial_bytes":null,"vanilla_bytes":null,"delta_bytes":null,"delta_pct":null}。两组存档实际游戏日期相同才算差值。差值字节数 = B1 字节数 − B2 字节数。百分比 = 100 × 差值 ÷ B2 字节数，分母缺失或为 0 时填 null。

## 6. 常见异常处理与回退规则

| 异常 | 立即处理与回报 |
| --- | --- |
| 游戏崩溃或进程退出 | 立即记录轮次、最后可确认的游戏日期、真实挂钟、最近操作、crashes/ 和 exceptions/ 中本次新增目录或文件的完整路径，随即上报。两目录位于 C:\Users\Hades\Documents\Paradox Interactive\Europa Universalis V\ 下。先保全日志、已有采样输出和已完成存档。A 按硬闸门处理。B 将本轮标为 INCOMPLETE，保留已到达节点。若重跑计时，从 1337-04-01 另起新局，保全原轮证据。 |
| 弹窗暂停或界面阻塞 | 记录弹窗标题、游戏日期、出现和解除的挂钟时间。关闭纯提示弹窗并恢复观察者和 5 速。若弹窗要求作出会改变世界状态的选择，保持暂停，留图并回报。无法确认暂停起止时，在备注标明受影响区间，相关净耗时填 null。 |
| 地图模式截图为黑屏 | 保持当前日期暂停，回到游戏前台，等着色和 UI 完成，重选同一模式并改用 Windows 窗口截图。打开 PNG 检查画面及所需文字。A2 仍取不到证据就判 FAIL。B1 记录缺失的商品与节点，保留当时日志和存档。 |
| 控制台未响应 | 保持暂停，确认用 -debug_mode 启动、游戏窗口在前台、输入焦点在控制台，切换英文输入法。若命令可能已提交，先查控制台和新增日志，避免重复执行探针。A 的命令或证据仍缺失，判对应步骤 FAIL。B 无法进入观察者时保持暂停并回报，计时从成功进入观察者后才开始。 |
| debug.log 覆盖、截断或混入别轮 | 立即暂停，复制当前可读的三份日志，核对阶段副本与启动挂载边界，只用可归属本轮的记录。A 缺必要证据即 FAIL。B 在备注标明缺失范围，将受影响的遥测、错误计数或时间数据填 null。B1 的日志与存档副本未核查前，禁止启动 B2。 |

核对所用的源文件均在工作树内。模组 ID 和版本来自 src/sol_obsession_trial/.metadata/metadata.json。地图模式及中文名称来自模组内 in_game/gfx/map/map_modes/SOL_obs_map_modes.txt 与 main_menu/localization/simp_chinese/SOL_obs_l_simp_chinese.yml。P0 与遥测来自 in_game/common/scripted_effects/Z_SOL_obs_p0_probe.txt、SOL_obs_effects.txt 和 in_game/common/on_action/SOL_obs_on_actions.txt。采样参数及 CSV 字段来自 tools/perf_monitor/eu5_perf_log.ps1。
