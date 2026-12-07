# 商人世界修正：独立注册与唯一完整试验方法

2026-11-16。用户授权修复后跑一轮；不调参数。J=.18及所有marker/full-fatigue/coffee H规则与J018配置逐值相同。本轮改变的是世界资料和R商人资格定义，不是烟草参数补丁。

## 最小主体修正与数据来源

作者版新增48事实；本轮仅把1528 Welser加勒比条目主体改为actor_location=augsburg，按该时实际AGC解析，避免NUR误配，也不机械用首都Dillingen的AUG。原1528–1556输入窗口沿用，本轮不另裁定该窗口历史结束日。

Lisbon原NUR1503–1640混合上德意志条目退役，换成Augsburg1503–1522、Nuremberg1530–1550：前者覆盖1503设所与最后明确证据1521，1522是end-exclusive证据窗，不声称商馆当年关闭；后者为1530/1540两年代永久代表的年代级代理，W-B。未扩加断续晚期。来源：[Jürgen Pohle，The Commercial House of Welser（2012）](https://eve.fcsh.unl.pt/en/themes-and-facts/commercial-house-welser)。Augsburg城市是AGC，NUR首都Nuremberg，AUG首都Dillingen，已有真实时段解析测试。

活跃数据1568事实：作者版2旧IDs退役、3条Welser新记录，净+1。France/Dutch Lisbon等所有共同ID内容逐条未改。生成器从原J018的9ade原bytes重建输出与当前b04deedd…逐byte一致，原基底/当前重复生成均幂等；详generator_validation.json。

原9ade事实通过HEAD+CRLF恢复并逐SHA验证；作者224e事实/manifest/源码/EPS/生成器/旧current入口原bytes在pre_repair。历史run manifest/source/result不改，新数据不是给旧run换hash。

## 明示全R机制变化

R驻留actor在ownership更新后解析，驻留所在城市已经属于actor时不作为外商登记；不再因actor在同market别处有领地遮蔽其已登记驻留。市场中心主权者、首都/目的资格以及forward/reverse原规则仍保留。这会改变既有coffee/tea和烟草，不能只称新增美洲资料。

Veracruz记录采用Tenochtitlan城市代理；Cuetlaxtlan与其都在market97，未发现跨市场错误，未扩大修改。

## 输入身份、运行与门禁

独立协议experiments/merchant_world_repair/full_protocol.json：runtime7b1488d1…、world8b103b68…、facts原SHA b04deedd…；完整参数与J018相同。J018/f88只作旧world2cd48、runtime683参考。

新run自有inputs/registered_world保留facts、frozen_manifest、priors、spec、targets、measurement与faiths八文件原bytes，protocol/manifest逐SHA绑定；加载实际覆盖facts/priors/faiths/spec/targets，不把旧R_base当整个world。current/reproduce加载选中run的清单时还须与原run_started.saved_world_inputs完全一致，不能重算清单偷换评分。构造仍要求当前global frozen元数据内部有效，这是初始化依赖，不宣称脱离当前全套元数据检查；实际世界内容则使用所选自有归档。旧reproduce runtime校验不放松。

61短门禁通过：完整round2/marker/full-fatigue56项，新增真实新protocol热/冷全出口、24月observer状态/U/FIFO/RNG中立、参数额外改动拒绝、归档清单篡改拒绝、Welser主体/证据窗。generator单独幂等核验。测试中的合成热/冷fixture不进入完整科学run。

唯一完整入口：`-m tools.obsession_sim.epsilon_experiment --current --candidate-protocol docs/design/obsession/experiments/merchant_world_repair/full_protocol.json --unmasked-playback --months 6000 --out tmp/obsession_merchant_world_full_20261116`。固定R/S/seed0 fit-only全图，无合成links/draws/seeds，不扫参。

复用J018的marker、茶波斯月度、Lisbon/Madrid接收、市场N/x/f/D/actual_D/I与年度地点/owner观察；烟草新增实际来源、主体与原人口分母覆盖诊断。新owner按自有归档Timeline核验，不能要求等旧world帧。完整35＋8＋7原定义保持，K旧热度/marker适配限制继续声明，不以删origin人口或改目标掩盖失败。

完成后的科学核验、结果、staging需主审确认后才发布；旧四full/源档/hash与best均保留，不提交、删除或reset。
