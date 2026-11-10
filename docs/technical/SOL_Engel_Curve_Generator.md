# 恩格尔曲线工具

## 本地查看

双击工作区根目录的 **打开恩格尔曲线.cmd**，或直接打开 `sites/engel-explorer/dist/index.html`。无需服务器、联网、登录或安装依赖。请保留整个 dist 文件夹。

交互页面始终显示上方支出线图，下方同时显示当前消费比例条形图与饼图；桌面并排、窄屏上下排列。三图共用人口与购买力 x。在线图悬停或触控点击选取位置，离开后保留；下方比例图不改变 x。也可使用滑块、数值输入，或在线图聚焦后用左右键、Home/End。零资金、零篮子均不定义消费占比。

## 文件与更新流程

- `data/engel_curves.json`：示范参数与组分类，当前指数为 **0.5 / 1 / 1.5**，尚未按存档校准。
- `scripts/gen_engel_curves.py`：生成权威分段表、CSV及静态图；支持 `--config PATH`、`--output PATH`。
- `docs/analysis/engel_curves/tables.json`：权威整数节点、段系数、参数及量化偏移。`nodes.csv` 便于查看和外部导入，`curves.png/svg` 便于对比、分享。
- `sites/engel-explorer/dist/`：可直接本地打开的页面、样式、脚本及网页数据。`sync-data.cjs` 将权威表同步为本地普通脚本 data.js，不使用 fetch。
- `scripts/test_engel_curves.py`、`sites/engel-explorer/test.cjs`：数学、导出与离线页面检查。

在工作区根目录执行：

```powershell
$env:EU5_PYTHON='C:\Users\Hades\anaconda3\envs\eu5\python.exe'
$env:PYTHONUTF8='1'
& $env:EU5_PYTHON scripts/gen_engel_curves.py
node sites/engel-explorer/sync-data.cjs
& $env:EU5_PYTHON scripts/test_engel_curves.py
node --test sites/engel-explorer/test.cjs
```

随后双击根目录入口刷新查看。仅查看不需要 Python 或 Node。测试也可从任意目录使用脚本绝对路径执行。

## 模型与精度

横轴 x = 月资金 / 本人口基础篮子支出，范围固定为 [0,10]（购买力相对基准为 −100% 至 +900%，计算式 `(x-1)×100%`），不外推；它不同于旧运行时计划的每千人名义资金轴。三类平滑参考支出为 `B*x × a_i*x^p_i / Σ(a_j*x^p_j)`，零点支出全为零。指数有序、正且跨度不超过1，使绝对支出非减，必需占比下降、奢侈占比上升。生成器同时检查量化后的趋势，不满足就报错。

七人口保留独立基础篮子，但仍只有五个收入池：劳工、农民、士兵共用平民资金。未来接线必须按实际人口权重汇总并只分配一次共同资金。当前部落民基础数量全零，因此其支出全零，横轴没有实际资金含义。

基础数量取自 `target_demand.csv`，价格取自 `demand_price_table.csv`。每件商品只计一次；跨组商品按已订阅组的历史组尺寸 / 当前成员数拆分类别。未订阅组的正消费归入必需兜底并记录，组分类仍为设计提案。当前仅覆盖基础目标篮子，不覆盖兼容目标。

三类共享17个间距0.625的节点，构成16线性段。一个 tick = 0.00001 支出；B 先取最近tick再向上对齐步长有理数分母的倍数（当前5/8的分母为8），与原篮子偏移小于0.00008，并在JSON明确记录。节点除最后一个正权重类别外均向下取整，余数交给最后一个正权重类别；零类别保持零。

段内支出（tick）=`Fraction(slope_ticks)*x + Fraction(intercept_ticks)`；三类斜率和为B，截距和为零。因此有理数求值在所有区间严格守恒。CSV保留五位节点；不可独立舍入各类别段系数后声称守恒。网页使用权威节点插值及预算余数约束，金额和比例只在显示时舍入，独立显示数相加可能有末位误差。

静态图同色实线为分段表、淡虚线为平滑参考、黑虚线为总支出。所有工具只生成分析产物，**未接入游戏运行时**。旧的 `SOL_Engel_Curves_Implementation_Plan_20261111.md` 保留未完成的运行时设计；其中旧的16固定档/不归一化表契约已由本文取代。

表格式为schema 2：breakpoints明确列出17断点；段斜率与截距为有理数字符串，旧quarter字段已移除。配置max_x=10，segment_count必须为16；budget_quantization记录实际对齐倍数和误差界。x=1位于第一、第二断点之间，分段表与平滑参考在基准处可能存在拟合误差。
