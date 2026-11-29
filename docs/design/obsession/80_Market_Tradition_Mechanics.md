# 市场标记与满疲劳接收：纠正后的机制

2026-11-16。上一实现把origin身份写成永久禁入和地域归零，误解了用户意图，已撤除。原80/81、代码/config/protocol与验证收据原字节保存在`experiments/full_fatigue_receiving/superseded_hardlock/`，旧两次2月输出不回写。

当前origin只提供**开局条件**：对应市场xM=0/fM=1，开局成员地点x=0/f=1，marker=true。之后不按origin身份拒绝push、edge、注入、serve、reaction、N或sender，也不反复归零/灌满疲劳。成员移入/移出、owner变化都不按身份重置状态；`initial_origin_nodes`只是静态开局来源metadata。

现在使用通用满疲劳接收门控，适用于任何商品、任何地点/市场，非origin也一样：

- 地点f达到1时拒绝正contact/ownership/event注入，以及serve中的正连续source、邻接、正market input。
- 市场f达到1时不接受正外驱；名义offered D仍为s*.005*N，actual_D才显示实际接收0。
- 负source与负market冷却保留，已有x不强制抹零，intrinsic reaction仍原式。x0/f1在retain下自然保持；有x/f1的默认反应测试确实衰减。
- 不新增满f donor禁发：若有已有热度，仍可按原sender规则出流。origin开局x0本身没有热sender。
- f未满时输入和算子完全保持，不乘(1-f)；.9状态下开启/关闭gate逐值对照通过。

持久marker与三商品any-hot规则不变：普通市场xM≥20激活，冷却后保留；商人只读marker，reverse目标须未marker，固定+28与原概率保留。普通hot地点ownership保留，zero origin不补ownership路径。三商品J=.144；咖啡专属fatigue归一/H=.7不套给茶/烟草。

原产集合仍为茶中心命中旧习俗地理的21市场、开局3423成员；烟草37旧美洲原料点映射7市场、2165成员。详[逐名映射](experiments/full_fatigue_receiving/origin_mapping.json)。这些集合决定开局条件与来源标记，不是后续地域禁令。

当前配置启用`full_fatigue_receiving_gate`，新物理runtime为`683681b6117d945865c602d49d07b8a08b1baa0be0f0c1be7f777b2428823f3b`。关掉该兼容开关保留旧接收规则；旧custom档仍需原归档算子，不伪造复现身份。

44项门禁通过：15项更新后的marker/any-hot测试、11项通用满疲劳测试、18项旧自然冷却兼容测试。覆盖非origin满f、origin受控降f可接收、负输入、已有x、满f donor、membership不重置、marker冷却持久、zero marker source及真实FIFO。

新的保存输入验证仅自然2月和显式fixture2月，目录分别`tmp/full_fatigue_natural2_20261116`、`tmp/full_fatigue_fixture2_20261116`。自然运行0contact/0普通latch；明确声明的合成residency/forced draw/普通x20 fixture产生2contact/1普通latch。均mechanics_only=true、reproduction=false，不产历史评分。NPZ输出真实x/f、marker、initial_origin_nodes、offered_D/actual_D；I是接收门控前offer，不能当实际入量。观察器只读断言，不修复状态。

当前工作配置/协议已切到新机制；[验证收据](experiments/full_fatigue_receiving/validation.json)绑定新runtime、runner与两个新2月身份。旧硬锁两次2月、三套历史full结果及原82文件SHA保持，历史动画仍spread080，未更新为新模型效果。

```powershell
$env:PYTHONUTF8='1'; $env:PYTHONDONTWRITEBYTECODE='1'
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' -m tools.obsession_sim.market_tradition_mechanics --months 2 --out tmp/<fresh-directory>
```

入口限制1–24月，严格校验注册protocol/current配置；改配置须重新注册。只有显式`--integration-fixture`才增加声明的机械干预。没有新6000月、调数值、拟合、历史验收或最佳替换。
