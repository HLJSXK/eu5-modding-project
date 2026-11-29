# 市场升温/退潮的有符号输出曲线

2026-11-14。用户要求市场不新增调度，仅调曲线数值，必要时给负值。本轮唯一候选：D=.01N、I=.20ΔxM；原市场/地点reaction、疲劳retain、邻接与所有正常调度保留，不扫参、不自动提交。直接科学对照是上一dynamic版；最佳count checkpoint7bee0159/tag保持。完整结果见[63](63_Signed_Market_Full_Trial.md)。

## 公式与时序

月初冻结当前有主、非习俗、有效市场且地点effective≥20的绝对N；neutral市场先reaction，再加D=.01N并clip0..100/zero_cutoff=1e-5。h=.5、T=.06、fatigue ε_f=.00175和retain不变。

输出I(t)=.20*(xM_after_reaction_and_drive(t)-xM_previous_post_state)。上升为正、下降为负，平台及市场冷停后为0，不用-b*f制造永久负罚。Δx不是只算反应项，也不是年度帧差。基础I单位为每次正常地点服务的x点，正负均保留接收affinity*policy/(1+B)。

仅在原本会被服务的节点加入signed I；包含原队列cold点，不遍历market_members唤醒、不新增市场调度。source＋邻接＋signed市场合计后统一clip/eps，正负小量对称保留实际变化写回，然后走原节点/邻接notify。取消后y=old不写回，不将负I提前floor或截成正。

负量不加入inputs_this_month、商人或K的正接触证据，只进入独立signed诊断。默认level曲线和旧legacy/count/dynamic行为保留。新状态仍只控制内部接收，其他商人/事件/K市场触发继续使用原shared聚合。

## 量纲先验与解释边界

[离线曲线证据](experiments/market_phase_output/offline_curve_check.json)固定旧dynamic真实N而仅重演市场，不是新世界预测或benchmark拟合。D=.001N时London/Lisbon/Venice市场峰仅1.49/.61/1.42，单纯Δ输出仍太弱；固定一档D=.01N后，三者市场峰约97.92/97.29/97.64、xM≥20各229/227/232月，基础I峰约+2.48/+2.43/+2.47，负峰-.485/-.481/-.462，累计正/负约±20点。

同一旧N检查全市场正I峰约2.69；本R/S无事件政策放大，按最高亲和2约5.4点/服务，非直接设20。固定R市场容量最高336，即用g(z)≤4/27的保守反应上界，D≤3.36、.20Δx×2仍低20。这不否认保留的remote/source旧机制可直接注入28，也不保证任意其他世界/政策组合一样。

真实full的N受两层反馈改变，必须用实际轨迹判断。共同正脉冲可能压缩首热时间，负脉冲能否共同退潮则取决于实际服务、source/adj和地点私人f，不能仅凭市场曲线尖峰宣布全市场同步。

## 验证与数据

89个唯一测试已有通过证据：原50c归档snapshot/local_terms/write条件/core_serve/local reaction独立80月对照旧三模式x/f/U；signed小量/0和100clip/对称门控/负证据隔离；source＋负I统一clip；正负热fixture完整候选导出。新runtime输入fixture明确新建，不改旧档案身份。

每市场每月保存N/x/f/D/actual_D/Δx/I。每商品服务诊断分开正负offered、正负服务次数和存储写回。negative_offer_net_*的before位于local_reaction之后，故net升只说明本次serve的source/adj合计可抵消负I；不含该月本地反应，不等于整月升降，也不是独立市场因果量。

London/Lisbon/Venice保存固定1337非custom市场全roster（含初始无主）的真实月度x/f/owner/market/eligible及成员变化。新月序区分市场20前已hot(A)、冷但曾hot(B)、从未hot(C，不等于未接触)；正I可早于市场20，A不作非市场因果判断。首达保留未达分母，首退出保留右删失/资格丢失；市场x峰、地点覆盖峰与峰后首负I分别记录。负起点cohort取前一月末hot，从负月开始查退出，允许lag0。

旧dynamic仅有全域annual地点帧，公平对照使用同年度网格的未量化stage>=d/owner资格；不插值假造月事件。实际同步图同时展示新monthly地点曲线和配对annual覆盖/首达退出分散。

- 正式run：`tmp/obsession_market_phase_full_20261114`；R/S/seed0、6000月、fit-only。
- runtime：`18c8dd33d50f1ad39dd16759e372219d593d8977df64e1f0a8cf86cce3b3cd43`。
- [配置](experiments/market_phase_output/candidate_config.json)、[协议](experiments/market_phase_output/full_protocol.json)、[门禁](experiments/market_phase_output/preflight_validation.json)。

输出独立目录，保留所有旧run/身份/最佳checkpoint，不把测试或离线固定N曲线当本轮科学执行。最终需动画＋完整50表（direct dynamic差异及best count关系）和真实地点同步曲线，主代理负责可见交付。
