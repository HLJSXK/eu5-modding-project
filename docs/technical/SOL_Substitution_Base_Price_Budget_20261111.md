# SOL 替代：基础价格预算守恒契约

> 现行实现已更新为完整组预算与市场价归一化，见 [2026-11-14契约](SOL_Market_Price_Group_Budget_20261114.md)。下文保留此前基础价预算实现的历史记录。

日期：2026-11-11。状态：已实现并完成所列离线验证，尚未经实机验证。本次仅修改替代分配，不恢复恩格尔曲线，不重新定义购买力。

## 数学边界

原算法A在需求倍率层按成员数/权重归一化；商品基础数量、基础价格不同时，它不保证基础价格预算守恒。此处以金额贡献替代该A/Z公式，不把旧A的输出作为非中性价格下的回归目标。

对人口类型p、合格组h、合格商品g，基础数量为q，参考基础价格为p0，价格响应权重为w。单组定义 `b[g]=q[g]*p0[g]*E[g]`、`B=sum(b)`、`W=sum(b*w)`，输出 `q'[g]=q[g]*w[g]*B/W`。在B、W为正的有效支持集内，`sum(q'*p0*E)=B`。例如p0=(1,5)、q=(1,1)、w=(0.5,1)，结果为(6/11,12/11)，参考金额仍为6（此例E全1）。

重叠组不重复认领完整基础篮子。令k[p,g]为该人口订阅且包含商品g的静态组数，固定 `alpha[p,h,g]=1/k[p,g]`；alpha不随市场供应或价格权重改变。每组用 `b[h,g]=alpha*q*p0*E` 独立计算B和W，再累加 `q'[g]=sum_h(alpha*q*w*B[h]/W[h])`。全1权重时，各有效组贡献还原其分摊基础数量；完整有效支持集下总贡献还原q。资格过滤不因正权重创造无订阅、零数量或原本被排除的商品需求；空组、零预算及零分母沿既有中性回退/清理约定处理，不添加任意小分母制造需求。

p0使用运行态 `default_price(goods:<good>)`，与当前目标基础支出一致，不静态写死。E为扣除自身旧scale后的非负外部有效倍率；E=0不进入支持集。运行预算乘100000降低小数量定点下溢风险，统一因子在B/W中相消；这不是引擎定点精度保证。五目标使用各自实际校准数量与成员关系。

## 守恒声明的适用范围

上述守恒是替代局部理想分配在同一参考价格下的性质。将人口/市场贡献聚合成国家逐商品倍率时，使用相同基础金额权重可保持相应国家合计参考金额；这不意味着每地点或每组最终支出都精确保持预算。本实现将E计入局部预算，因此只对q*p0而不含E的金额不承诺守恒；地点最终需求倍率以及实际市场成交价仍可能破坏最终阶段的等式。国家base/target仅累计参与替代的合格市场商品基线，同商品国家级E在倍率比值中相消。统一国家modifier仍作用于缺货市场潜在需求，故不能将此证明扩大为全国所有潜在需求守恒。继续遵循既有外部修正扣除自身旧scale、effective仅乘一次的约定。

## 范围与性能

不增加逐地点商品循环，结构复杂度保持 `O(P(L+M)+M(R+G+U))`：P人口类型、L地点、M市场、R订阅组成员边、G商品数、U有效人口商品，H为有效人口组数。当前基线H=84、R=291、U=246。早期“新每成员3乘3加、每组1除”是未采用方案的数学粗计，不代表实装。最终表达式核心计数为每有效成员5乘3除3加；旧核心为1乘2除4加，且新人群商品阶段去掉一次neutral除法。因此差额为每市场增加4R乘、R-U除，减少R加；R=291、U=246时为+1164乘、+45除、-291加。另新增每成员预算set，neutral由change改为set，不能据数学加法减少宣称effect语句减少。早期预计的除法减少未采用：最终实现保留定点运算顺序、运行态外部E与基础价读取。此计数仅覆盖核心公式，变量effect、guard、map读写和scope开销分别计数，原生profile另测，不作速度提升承诺。

## 与后续恩格尔方案的关系

[SOL恩格尔计划](SOL_Engel_Curves_Implementation_Plan_20261111.md)保留作历史设计记录，其中旧A/Z、全1恢复旧算法A和相关oracle验收已被本契约替代，不能据该计划恢复旧A。后续恩格尔倍率应作用于组预算或目标金额贡献；不能乘入组内统一权重后再归一化使其抵消。三类16档、购买力参考篮子等属于后续独立设计，本次不实现。

## 实施与验证记录

沿用现有市场权重缓存和刷新周期；本次不新增语义版本迁移，旧存档缓存到下一次正常刷新才被替换，不宣称加载即刷新。可复现生成命令（PowerShell；EU5_PYTHON指向eu5环境python.exe）：

```powershell
$env:PYTHONUTF8='1'
$env:SOL_PP_ROOT='<PP参考mod目录>'
& $env:EU5_PYTHON scripts/gen_sol_chain.py --target all --skip-version
& $env:EU5_PYTHON scripts/gen_sol_chain.py --target all --check
```

五目标生成及check通过。`--skip-version`用于本次非发布生成，避免自动修改发布版本；本次不部署。

同一Python环境下的离线验证：

| 命令（前缀 `& $env:EU5_PYTHON`） | 结果 |
|---|---|
| `scripts/test_sol_substitution.py` | 22通过 |
| `scripts/test_sol_substitution_performance.py` | 8通过（结构检查） |
| `-m unittest discover -s scripts -p test_sol_*compat.py` | 24通过 |
| `scripts/test_sol_slave_demand.py` | 5通过 |
| `scripts/test_sol_living_standard.py` | 23通过 |
| `scripts/test_sol_economy_cadence.py` | 17通过 |
| `scripts/validate.py --changed` | 5项，无错误 |

`git diff --check`通过。`scripts/gen_brief.py`已运行；`scripts/ai_context.py --files docs/technical/SOL_Engel_Curves_Implementation_Plan_20261111.md`成功加载双根435条规则（共享376、本地59）。本次未改知识规则；仓库与base未发现独立知识测试入口，不将其记为已通过测试。独立金额oracle与生成effect测试 `scripts/test_sol_substitution_budget.py` 共5项通过，含100组随机重叠输入。stable、standalone、PP、M&T、JTG最终磁盘effect各用异质E执行全1中性及非中性两场景；逐商品与独立金额oracle对照，参考预算总额采用places=10断言。这是离线解释器执行，不能据此声明引擎定点精度。上述是离线回归，不代表引擎需求、实机计时或多人同步验证。

逐运算Decimal模拟使用 `ROUND_DOWN`、每步 `quantize(.00001)`；两个场景各4商品、3重叠组，含异质E、极小q及显式.49999/1.00001/1.99999边界值，不是系统性边界扫描。观测最大响应误差1.8351e-5，测试界限为两个输出精度单位；全1响应误差约1e-5，因此定点中性只近似成立。该模拟不代表实际引擎验证。

附加UI检查 `scripts/test_sol_substitution_ui.py` 在配置SOL_PP_ROOT后，当前工作树与干净HEAD `205accfc` 均为25项、6失败1错误，结果一致。失败包括goods tooltip两项、hover两项、PP cards两项；错误为M&T的SOL_BUTTON缺属性。未配置PP路径时额外出现的路径错误在设置环境变量后消失。这些现存UI失败未被本次数学替代修复，不列为通过。
