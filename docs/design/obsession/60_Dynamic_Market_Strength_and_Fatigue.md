# 市场独立强度与疲劳机制

2026-11-14。用户要求市场像地点一样迭代强度与疲劳。新增可选`dynamic`，与用户选定count checkpoint直接配对；只一档，不扫参，不自动提交。checkpoint `7bee0159`/`checkpoint/obsession-market-count-20261114`保留。当前正式run `tmp/obsession_market_dynamic_full_20261114`；结果及当前发布状态见[完整报告61](61_Dynamic_Market_Full_Trial.md)和[当前指针](experiments/current_published_run.json)。

## 单一候选契约

每商品每市场持久保存xM∈[0,100]、fM∈[0,1]，初始0/0。沿地点同型反应，市场固定neutral A1/B0/policy1/H1；市场没有天然宗教亲和，不把咖啡地点H=.7套到市场。地点自己的宗教/政策/竞争/H分期均不变。

`local_excitable_eps`是疲劳积累系数ε_f=.00175，`P.eps`才是强度归零zero_cutoff=1e-5，两者不可混用。

市场反应直接复用`local_excitable.excitable_substep`；h=.5，两个Euler子步覆盖一月，T=.06、fatigue ε_f=.00175。每个子步用旧z/f同步计算g=z(1-z)(z-T)，dz=max(g,0)+min(g,0)-fz，f_new=max(f, f+h*ε_f*(z-f))，z_new=z+h*dz。retain疲劳不恢复；x归零或市场失去成员时不清f，没有新增免费重置。

月初world/owner关系更新后，冻结本商品当前effective x≥20、有主、有效市场且非禁传播习俗点的绝对数量N。市场先reaction，按地点相同zero_cutoff=1e-5处理冷却尾部；再向市场x加D=.001*N点/月，并执行100上限及eps归零。offered D和实际接受actual_D分别记录，后者≤D（浮点舍入容差）。没有把市场强制设成20。

更新后的市场给原队列地点固定输入I=.00168926*xM，随后仍乘接收地点affinity*policy/(1+B)。I连续输出，**市场xM低于20仍可输出**；20只用于地点计数和市场阶段诊断。疲劳已在市场反应-fz中作用，不额外折扣I。输入D与输出I是两种量纲和作用位置，不能把xM直接当每月地点+100。

同月N及I分别只冻结一次：本月地点服务导致的新hot/cold到下月才影响N；重复snapshot不会多算市场反应/驱动。继续只服务原正常调度地点，含排队x0；正市场subdelta变化可写回，不增加残差状态。不新增全市场push，旧market_wake在count/dynamic中都停用，country/事件/原节点与邻接调度保留。默认legacy、已有count语义不改。

动态xM/fM仅控制市场内部接收I通道；商人接触、事件、K条件等仍读取原shared_market/shared_country及其地点人口聚合，未把所有市场触发改成xM。市场xM≥20在本报告仅为新状态诊断，不替换冻结benchmark中的市场阶段定义。

## 量级、可激发性与边界

这是有点燃门槛和疲劳记忆的市场筛选，不只是把count信号延迟：中低N可能只到低态，持续高N才有机会激发。设计前局部中性算式先验（600月恒定驱动，随后断供）：N1/20/50/100峰x约.017/.357/.989/2.769，均未到20；N200约第67月到20，N310约42月。它们不是参数扫描/世界验收，也不代表所有强迫输入都会遵循相同寿命。

checkpoint实际128市场，coffee/tea/tobacco单市N峰310/310/336，至少一市场N≥200的月数1488/786/908；存在足够量级的真实旧输入，未因所有市场低于门槛而盲跑。旧轨迹的高N不能保证新两层反馈下仍有同样N，应以本轮真实状态为准。

全市场每月保存N(int32)、x/f/D/actual_D/I(float64)，三商品6000月×128市场未压缩约101MB，压缩NPZ实际bytes/SHA由metadata记录；x/f使用真实float64。字段phase为市场reaction+drive之后及其同月冻结输出，不把年度插值当月值。JSON继续记录服务offered、cold正服务次数和聚合，offered不是clamp之后净增长。

新增O(市场数)反应/状态成本，原地点N全图扫描仍在；U为显式代理计价，不表示Jomini实测最优。

## 门禁与执行

66项preflight通过：旧checkpoint算子逐位验证legacy/count无漂移；neutral市场等同归档中性地点反应；真实月序与同月幂等；输出量纲/门控/不双加；小输入写回；疲劳跨空市场保存；tiny reaction cutoff。真实2400月337节点/336初始hot闭环在没有后续外驱下确曾激发市场，最终地点/市场/N归零且f不下降，未调度哨兵保持冷。此为所测边界，不是证明任意网络都无永续。

导出短检走显式候选`--integration-check --months 2`，人为hot供体＋市场pulse的fixture明确标记非科学试验，覆盖candidate专属origin_front、全状态NPZ、三商品annual/region/yemen/completed；NumPy scalar/array统一序列化，避免上轮导出故障。真实full由全新run自有输入启动，不夹入fixture。

```powershell
$env:EU5_PYTHON='C:/Users/Hades/anaconda3/envs/eu5/python.exe'
$env:PYTHONUTF8='1'
& $env:EU5_PYTHON -m tools.obsession_sim.epsilon_experiment --current --unmasked-playback --candidate-protocol docs/design/obsession/experiments/market_dynamic_state/full_protocol.json --months 6000 --out tmp/obsession_dynamic_new_full
```

输出必须全新目录，不能覆盖已登记run。[配置](experiments/market_dynamic_state/candidate_config.json)仅mode count→dynamic；[协议](experiments/market_dynamic_state/full_protocol.json)绑定父run/config/result与新runtime/observer，[门禁收据](experiments/market_dynamic_state/preflight_validation.json)绑定66项测试及源码。测试新runtime输入fixture单独构造并标明来源，不修改旧执行manifest/hash；冻结targets不改。

runtime：`50c3e4d3b9f91e20988ee614cac7fe3008ff079c8cf9e01cc80344fa2c1b4726`。本轮保留原始档案、月度市场NPZ、可见动画与完整35＋8＋7逐条前后对照；主代理负责最终可见确认，不把queued当成功。
