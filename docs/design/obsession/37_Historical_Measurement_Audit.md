# 37 历史目标测量审计

> 原始数据保留状态：本页旧run/回放/raw结果已清理，结论与关键数值保留；旧数据链接仅作历史记录（小协议/测试fixture例外）。当前结果与复现入口见[47](47_Current_State_and_Experiment_History.md)。


仅核对仓库09/20既有史料，不声称外部独立史学验证。24个A/B拟合项为咖啡9、茶7、烟草8。年代B不赋予空间B；候选均diagnostic/provisional，不改冻结基准。

|目标|旧范围|史料事件层级|实际候选 / 算子|依据与不确定性|
|---|---|---|---|---|
|coffee_1|{"where": {"area": "hedjaz_area"}}|麦加城市咖啡风尚|{"where": {"area": "hedjaz_area"}} / population_share|09 §2.3 麦加表行；保留旧口径，尚未解决/待证据|
|coffee_3|{"where": {"area": "levant_area"}}|黎凡特城市群风尚|{"where": {"area": "levant_area"}} / population_share|09 §2.3 叙利亚表行；保留旧口径，尚未解决/待证据|
|coffee_4|{"where": {"region": "balkan_region"}}|伊斯坦布尔首店/城市风尚|{"names": ["constantinople"]} / any_location|09 §2.3 伊斯坦布尔表行；20 §6.2/6.3；单城设计候选，空间代表性待核|
|coffee_5|{"where": {"region": "persia_region"}}|伊朗城市风尚|{"where": {"region": "persia_region"}} / population_share|09 §2.3 伊朗表行；保留旧口径，尚未解决/待证据|
|coffee_7|{"where": {"region": "italy_region"}}|威尼斯首家咖啡馆|{"names": ["venice"]} / any_location|09 §2.3 威尼斯表行；20 §6.2/6.3；单城设计候选，空间代表性待核|
|coffee_8|{"where": {"region": "great_britain_region", "owner_tag": "ENG"}}|牛津—伦敦首店；候选仅伦敦|{"names": ["london"]} / any_location|09 §2.3 英格兰表行；20 §6.2/6.3；单城设计候选，空间代表性待核|
|coffee_9|{"where": {"area": ["holland_area", "brabant_area", "flanders_area"]}}|低地城市群风尚|{"where": {"area": ["holland_area", "brabant_area", "flanders_area"]}} / population_share|09 §2.3 低地表行；保留旧口径，尚未解决/待证据|
|coffee_11|{"where": {"area": "austria_area"}}|维也纳首张咖啡馆许可|{"names": ["vienna"]} / any_location|09 §2.3 奥地利表行；20 §6.2/6.3；单城设计候选，空间代表性待核|
|coffee_12|{"where": {"region": "north_german_region"}}|北德城市风尚|{"where": {"region": "north_german_region"}} / population_share|09 §2.3 北德表行；保留旧口径，尚未解决/待证据|
|tea_3|{"where": {"region": "russian_region"}}|俄国外交赠茶/首接触|{"names": ["moscow"]} / any_location|09 §4.3 俄国接触表行；20 §6.2/6.3；单城设计候选，空间代表性待核|
|tea_4|{"where": {"region": "russian_region"}}|俄国宫廷/莫斯科风尚|{"names": ["moscow"]} / any_location|09 §4.3 俄国风尚表行；20 §6.2/6.3；单城设计候选，空间代表性待核|
|tea_5|{"where": {"region": "persia_region"}}|伊朗城市饮茶风尚|{"where": {"region": "persia_region"}} / population_share|09 §4.3 伊朗表行；保留旧口径，尚未解决/待证据|
|tea_7|{"where": {"area": ["holland_area", "brabant_area", "flanders_area"]}}|荷兰贸易城市风尚|{"where": {"area": ["holland_area", "brabant_area", "flanders_area"]}} / population_share|09 §4.3 荷兰风尚表行；保留旧口径，尚未解决/待证据|
|tea_8|{"where": {"region": "great_britain_region", "owner_tag": "ENG"}}|伦敦首次售茶广告|{"names": ["london"]} / any_location|09 §4.3 英格兰接触表行；20 §6.2/6.3；单城设计候选，空间代表性待核|
|tea_9|{"where": {"region": "great_britain_region", "owner_tag": "ENG"}}|英国宫廷与伦敦风尚|{"names": ["london"]} / any_location|09 §4.3 英格兰风尚表行；20 §6.2/6.3；单城设计候选，空间代表性待核|
|tea_11|{"where": {"region": ["north_german_region", "scandinavian_region"]}}|北欧沿海/宫廷城市群|{"where": {"region": ["north_german_region", "scandinavian_region"]}} / population_share|09 §4.3 北欧表行；保留旧口径，尚未解决/待证据|
|tobacco_0|{"where": {"region": "iberia_region"}}|伊比利亚港口药用风尚|{"where": {"region": "iberia_region"}} / population_share|09 §3.3 伊比利亚表行；保留旧口径，尚未解决/待证据|
|tobacco_1|{"where": {"region": "france_region"}}|法国宫廷尼科献药/鼻烟|{"where": {"region": "france_region"}} / population_share|09 §3.3 法国表行；保留旧口径，尚未解决/待证据|
|tobacco_3|{"where": {"area": ["holland_area", "brabant_area", "flanders_area"]}}|低地城市群吸烟|{"where": {"area": ["holland_area", "brabant_area", "flanders_area"]}} / population_share|09 §3.3 低地表行；保留旧口径，尚未解决/待证据|
|tobacco_4|{"where": {"region": "balkan_region"}}|奥斯曼大都市传播与禁令代理|{"where": {"region": "balkan_region"}} / population_share|09 §3.3 奥斯曼表行；保留旧口径，尚未解决/待证据|
|tobacco_5|{"where": {"region": "japan_region"}}|日本传入/禁令代理|{"where": {"region": "japan_region"}} / population_share|09 §3.3 日本表行；保留旧口径，尚未解决/待证据|
|tobacco_7|{"where": {"region": "hindustan_region"}}|印度宫廷风尚；阿格拉设计锚点|{"names": ["agra"]} / any_location|09 §3.3 印度表行；20 §6.2/6.3；单城设计候选，空间代表性待核|
|tobacco_8|{"where": {"region": "russian_region"}}|俄国禁令代理|{"where": {"region": "russian_region"}} / population_share|09 §3.3 俄国表行；保留旧口径，尚未解决/待证据|
|tobacco_9|{"where": {"region": "guinea_region"}}|西非贸易传播|{"where": {"region": "guinea_region"}} / population_share|09 §3.3 西非表行；保留旧口径，尚未解决/待证据|

population_share判当月同时达标人口，不累计历年达标节点。单城20为模型强度，不是20%人口。positive仅model_contact_proxy，不等于史实首见。seed/外部输入/邻接须区别归因。

36当前p=.004/T=.06，coffee4=1535，附件迟150年属于旧配置。附件tobacco4截断，余下目标由本地表补齐。

完整24项新口径尚未运行。现有6000月trace仅coffee源/Lisbon/London39节点，年度帧不得插值成月首达。5880月2206.63秒，完整约37.5分钟，本轮不重跑。基线原文/hash见tmp/measurement_audit_baseline。

伦敦月度子证据对照：[measurement_london_comparison.json](experiments/measurement_london_comparison.json)。同一selected配置、manifest/hash核对且旧报告恰为24拟合项：旧英格兰区域1557.25，新伦敦单城1542；改测量不保证更贴近1655，不能据此调参。全24新口径未跑。
