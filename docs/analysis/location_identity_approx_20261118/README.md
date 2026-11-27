# 地点文化／宗教近似替换逐POP身份扫描

2026-11-18。用户明确批准以地点原生文化、宗教近似取代未经要求的逐POP身份识别。本次只修改指定engel-curves工作树，未部署、启动游戏、提交或恢复旧工作树。R9/R10显示诊断保持。

地点的 `dominant_culture` / `dominant_religion` 产生普通、神职两种有效profile，每种每地点只求一次；七种受支持人口按 `num_pop_type` 数量进入现有market/stratum/profile聚合。主producer与location fallback均无 `every_pop` 或 `pop_size`，人口碎片及同地少数文化不参与近似。奴隶仍无新增需求；原有五个资金池（平民共享一池）、预算与原有分配、清理、刷新频率保持。

地点map新增semantic v2＋目标resolved vectors schema。消费端先初始化valid，在存在schema的独立分支里才比较其值；旧/缺schema或缺map于原消费者安全重建。普通refresh重建country/market桶，不新增world刷新。旧AI结果可保留至原年度同步刷新。缺dominant身份使用neutral，不读取owner身份。

本轮不优化117/546分派或946文化组合链；只降低身份识别频率与将每地类型map收敛为单profile。少数pop保留的原生禁忌与地点近似的SOL预算/支出可能不一致，属于用户批准的近似误差，不能声称逐pop精确或实机卡顿已解决。

源码精确增量：[source.diff](source.diff)。11个生成变化及前后SHA256：[generated_manifest.json](generated_manifest.json)。本轮前原文件存于before/及before_generated/，不覆盖已有dirty状态。实现入口：scripts/sol_diet_profiles.py的render_location_profile_value；scripts/sol_substitution.py的diet_location_schema、render_diet_location_cache、render_location_spending与主collector。正式合同更新在预算riskcard、预算/Engel设计、PROJECT_OVERVIEW和生成BRIEF。

验证结果见 [verification.json](verification.json)。离线通过不代表native定点/刷新、多人、真实游戏性能验收。原有JTG suite和R9显示测试的未通过项需独立列出，不冒充全部suite通过。
