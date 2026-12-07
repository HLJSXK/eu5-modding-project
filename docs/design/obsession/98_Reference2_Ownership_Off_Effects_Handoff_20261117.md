# 参考版本2：领地回流作用试验与接手

用户指定s=.80陆路校准版本为**参考版本2**。正式current仍是它的全通道正常模型；本轮关闭ownership只是独立对照，不自动替代参考2，也没有给旧Git HEAD贴科学版本标签。
固定注册：[reference_2.json](experiments/reference_versions/reference_2.json)；稳定[参考2入口](http://127.0.0.1:8778/reference_2/)。注册记录/config/profile快照与49科学raw原bytes保持，不推断或创建ref1。

## 关闭后实际发生了什么

|24正式B级fit|参考2正常回流|同s.8关闭回流|
|---|---:|---:|
|到达|19|19|
|严格容差内|12|9|
|累计2tol内|15|15|

10区域中，延后：coffee_1、coffee_2、coffee_3、coffee_4、coffee_5、coffee_6、coffee_11、coffee_12；提前：无；新增未达：无；新增到达：无。

|原区域/算子|参考2月度日期|关回流月度日期|变化月|
|---|---|---|---:|
|coffee_1 Mecca / 20|1506-01|1506-03|2|
|coffee_2 Cairo / 20|1522-09|1567-09|540|
|coffee_3 Syria / 20|1559-03|1559-12|9|
|coffee_4 Constantinople / 20|1618-12|1634-10|190|
|coffee_5 Iran / 20|1567-03|1577-03|120|
|coffee_6 Venice contact / positive|1575-12|1607-12|384|
|coffee_7 Venice fashion / 20|未达|未达|未达变化|
|coffee_10 France / 20|未达|未达|未达变化|
|coffee_11 Austria / 20|1695-09|1713-10|217|
|coffee_12 North Germany / 20|1702-10|1726-05|283|

所有日期保留原同期实际人口至少50%地点满足原阈值的测量；不是单城、累计ever或采纳率。Egypt/France/Italy接触两侧都有实际月度独立观察，原formal fit/holdout split不改。

![区域作用对照](experiments/ref2_ownership_off_20261117/region_ownership_effect.png)

## 这个通道的直接角色

ownership读首都市场外所有实际hot有主地人口/全国人口，按原hazard抽签后给首都+28；不需要连续邻接路段，不扣源热，不直接写market_x，接收仍有满疲劳门禁。source node由最大eligible ID选作见证，不是最热或唯一因果源。

参考2记录9684次Bernoulli成功后的inject调用（不是所有候选/试验），7847次正增量、1837次零增量。正增量7570次执行前0<x<20（约96.5%），157次x=0，120次x≥20。它主要表现为低热度首都的补充输入并即时推过20；不保证反应/市场作用后的月末仍热，不把全部补充叫再点火。
候选在contact之前以首都x<20构造，contact先执行；120个实际oldx≥20调用均有前序同月contact，是同月叠加。1837个茶零增量全落已知开局f1 origin；它们不是正回流贡献。157个oldx0不自动称首次ever；只有12个在已存轨迹覆盖范围有更早月末hot证据（咖啡2/茶6/烟草4），可说曾热后零热再次接收，其余历史不明。
参考2Cairo在1507-04收到ownership +28，oldx0→28，source见证az_zubayir/node7461；源hot人口share=.00588213。其后Egypt区域1522-09半热，关通道后1567-09；这两层证据并列，不把45年差值独占归给该节点。
参考2的Vienna实际1665-01 ownership见证为node2094/cuhea、fact eu_hab_royal_hungary_1526；不能套用原s1的Bruges1555→Vienna旧速度路径。参考2Lisbon与London的首个ownership正输入分别1562-03（manama见证）/1663-02（tangier见证）；这些不是自动等同各地首次热或区域半人口日期。
[逐事件old/new/delta/date/facts](experiments/ref2_ownership_off_20261117/reference2_ownership_events.json) · [调用分类与代表案例](experiments/ref2_ownership_off_20261117/reference2_ownership_analysis.json)。

## 对照差值与其它通道

|商品|正常/关闭：contact正输入|正常/关闭：ownership正输入|关闭后market正/负服务|关闭后邻接正服务|
|---|---:|---:|---:|---:|
|coffee|2887/2752|2489/0|7962809/9138876|8228457|
|tea|2175/1910|2537/0|6204725/5868546|2976897|
|tobacco|6665/6615|2821/0|6320481/6131207|5732873|

关掉的是整个通道；实际差异包含market/adj/contact机会与跨商品反馈。它是给定模型/世界/seed的一次整体干预比较，不把某个source见证或每个+28独占为区域日期变化的唯一原因；关后某些点更早也不表示该通道直接负注入。
![回流外溢](experiments/ref2_ownership_off_20261117/return_spillover_curves.png)
Lisbon/London图是真实单点月度x，只作回流外溢观察，不用来拟合陆地速度或替代区域半人口。原8负约束/7条件在完整表；禁用、未判不算通过，原K heat/marker与wine结构限制保留。

## 身份、保护与维护

新run `tmp\ref2_ownoff_20261117`，实际6000月R/S/seed0、三商品20893点各501无mask帧；唯一配置差异disabled=[]→[ownership]，s=.8/J=.1517、merchant/world/source/fatigue/阈值与人口均不变。runtime仍 `f5cd7f12e8a489e016cc17330a54698e05eb88c142892dc00abe8ccc530c0d75`。新result `3ddacb8fadf42f3c4b39f5a12c702bfe25e8996f558ab3bed0f6e6fbf0167749`，source `1e6c77b848906a678c7b9c070c1c1f4f48315ffb4c71a090c596c5f8ab477ab0`。

[关闭回流动画](http://127.0.0.1:8778/ref2_ownership_off/?autoplay=1) · [作用表/图](http://127.0.0.1:8778/ref2_ownership_off/effects.html) · [原35＋8＋7](http://127.0.0.1:8778/ref2_ownership_off/benchmarks.html) · [正式参考2](http://127.0.0.1:8778/reference_2/)。
源码：[只读事件分析](../../../tools/obsession_sim/reference2_ownership_analysis.py)、[完整对照导出](../../../tools/obsession_sim/reference2_ownership_review.py)。[97注册/协议](97_Reference_Version_2_Registration_20261117.md)、[完整验证](experiments/ref2_ownership_off_20261117/validation.json)、[完成receipt](experiments/ref2_ownership_off_20261117/completion_receipt.json)。

接手：98更新参考名/独立诊断导航，96仍解释s.8校准的科学来源。唯一repo C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project，所有repo命令显式绝对workdir、login:false；共享/本地CLAUDE/AGENTS、双BRIEF和双根context累计。固定C:/Users/Hades/anaconda3/envs/eu5/python.exe，PYTHONUTF8=1/PYTHONDONTWRITEBYTECODE=1，写worktree正常require_escalated。不checkout/reset/clean/commit/删run/改ACL或跟随junction；不自行调参/自动化/操作桌面浏览器。
current及参考2始终tmp/land080_full_20261117、config SHA789d52a1bf782c7013aa49f0586e46c1c425eda4a80eed5286683fc0f5cfe827，disabled=[]。按实际需求才用epsilon_experiment --current或--reproduce-run tmp/land080_full_20261117、--months 2、fresh短out；不要把诊断提升current。新诊断复现用本页协议明确--diagnostic-protocol，source自持graph/R_base/own8，普通runtime不符仍拒绝。参考2 registry由本次protocol按SHA绑定，不能追加诊断链接修改它；诊断索引独立文件。固定分工主代理规划审计/GPT-6.1 Sol实现，Sol额度报错先同Sol重试。
