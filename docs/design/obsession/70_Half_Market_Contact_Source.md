# 半速市场与分商品商人来源

2026-11-15。用户授权一档6000月R/S/seed0试验，直接父为D005（65c196），最佳checkpoint7bee0159保持、不自动提交。

市场内部时间s=.5，名义驱动仍D=.005N/内部月，历月实际驱动=.0025N。hmax=.5，每历月1个dt=.5反应子步，x与retain疲劳一起减速；地点/邻接/正常FIFO调度不动。月初更新world→冻结N→市场反应→驱动→冻结I→商人读取。本月地点反应和商人注入不回写市场，等下月。

up=.2 max(实际ΔxM,0)，不再乘s。晚负包络E保持，down=−s E(xM/100) min(1,max(−实际ΔxM/s,0)/.01)。q用内部时间变化，负剂量只乘一次s。无驱动且不触cutoff的两半步反应与旧一月两步一致；外驱每月kick与世界反馈使总体轨迹不保证严格拉长两倍，总剂量/商人次数也不保证不变。

显式contact_market_readers：coffee/tobacco=market_x，tea=shared_market。默认缺省仍全部shared，旧legacy/count不因缺少xM而灭源；配置market_x必须dynamic有效。只替换旧forward热source谓词、reverse热source及已有冷target谓词，不新增forward冷target过滤。阈值20、概率、+28、接收资格、ownership独立通道全部不动。reverse诊断的source市场集合和确定witness与冷target分开，另存xM/旧均值/概率/实际接受剂量，不消耗随机数。

TODO：茶传统习俗商人源如何统一到新市场状态。全习俗茶市场N=0/xM=0，严格读xM会关掉Guangzhou/Kyoto等旧出口；按用户决定本轮仅茶商人reader保留旧策略，三商品市场反应仍半速，不能说茶整体轨迹不变。不加floor、custom计入N或额外习俗通道。烟草严格采用xM，不做传统来源fallback。

旧shared聚合仍用于竞争、事件、ownership及条件评分，未删除。reader数组查表同为O(1)，市场少一个反应子步只是小部分工作；只报告实际elapsed/U，不承诺提速。无全市场wake/新调度、地区特判或扫参。

[配置](experiments/market_half_contact/candidate_config.json)、[协议](experiments/market_half_contact/full_protocol.json)、[短检](experiments/market_half_contact/preflight_validation.json)。新run为tmp/obsession_market_half_contact_full_20261115；旧run/source/hash保持。27项针对门禁覆盖半速16、reader10、非空热完整候选出口1。正式full已完成，结果见[71](71_Half_Market_Contact_Results.md)，不等同全面历史验收。市场疲劳积累参数ε_f=.00175，强度归零阈值zero_cutoff=1e-5，两者不同。

诊断source_markets/target_market为内部数组下标，须用同run的market_state_metadata.market_names解析为外部market ID；不能把下标直接当作市场ID。reverse witness是来源资格集合中的确定证人，不是唯一因果源。
