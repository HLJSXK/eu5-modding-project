# 咖啡疲劳时间尺度归一试验

> 2026-11-13保留状态更新：本页结论与原执行日志保留，但相关旧大帧/月数组/播放已按新清单退役，小协议、source/result和测试证据按依赖保留。文中当时的“当前/保留”不等于现在仍可运行旧比较CLI。 新session以[56](56_Session_Handoff_20261113.md)和当前发布指针为准；本次91文件清理不同于47中的前次清理。

2026-11-13。针对同输入下Christian正增长较弱、疲劳却按同速积累而过早退潮的问题，沿用p=.003，仅调整咖啡**正向fatigue增量**：乘固定地点宗教亲和/2，Christian=.4、默认亲和1的组=.5、Muslim=1。Catholic与Orthodox同属Christian、原算子同型，故一起处理；不是只按天主教名称特判。Tea、tobacco、邻接p、源供给、远程剂量/参数和亲和本身均不直接修改。

**完整模拟显示后方确实更能保持热态，但也改变了全网传播与竞争。没有新增咖啡持久传统、疲劳恢复或强度下限，也不宣称历史验收通过。**

## 查看与身份

- [对照：连续邻接＋咖啡疲劳归一](http://127.0.0.1:8778/normalized_continuous/?v=93f24ba8eb96f09c-fatigue-norm)。
- [对照：p=.003原疲劳规则](http://127.0.0.1:8778/p003_original_fatigue/)。
- [更早p=.00375基线](http://127.0.0.1:8778/baseline/)。本页保留归一试验的科学记录；当前已热持续试验见[55](55_Hot_Stage_Fatigue_Duration_Trial.md)。全部地点可见，已有页面需刷新。

注册及数据位于[coffee_fatigue_normalization](experiments/coffee_fatigue_normalization/protocol.json)：[候选配置](experiments/coffee_fatigue_normalization/candidate_config.json)、[局部算子证据](experiments/coffee_fatigue_normalization/operator_evidence.json)、[全程配对](experiments/coffee_fatigue_normalization/comparison.json)、[验证](experiments/coffee_fatigue_normalization/validation.json)。

完整run为`tmp/obsession_coffee_fatigue_norm_full_20261113`，R世界seed0、6000月，耗时1292.46秒。删去新开关后配置逐字段等于p003对照；原工作配置、两轮旧run及科学文件hash保持。物理源码仅`local_excitable.py`改变，新runtime为`749f4a7d5092340fe844746ebe78f5d4d90551c8ad9c0d96390b7d9c6a86f956`，不冒充旧runtime相同。

## 改的是积累时间尺度

开关`fixed.coffee_fatigue_affinity_normalization`默认关闭。开启时只给咖啡正向df乘静态`profile.religion_group`亲和/2；缺项取1。它不包含culture、竞争B、policy、ban或远程country-faith乘数，以保留原竞争/政策含义。现有咖啡整体基础affinity为默认1；归一参考2来自当前Muslim固定宗教先验。

原有retain仍令f不下降，x仍可归零；没有增加每地点状态或改变x反应式。弱正增长组的疲劳累积更慢，但不等于完整方程的精确时间重参数化。初期也非严格不变：同x28脉冲，Christian第一月新旧x差约+.00219；从x0配相同每月+.24输入，首次x20由第57变第56月，默认组54月不变。

24项测试通过，其中直接执行p003归档的旧反应函数核对默认关闭路径，覆盖三商品；开启后的Muslim局部x/f轨迹及另两商品直接算子保持精确一致。新增规则有额外U成本，不能说运行成本不变；全网Muslim和其他商品仍可能受邻居、竞争与输入变化影响。

## 同输入局部对照：推迟退出，但仍会消退

同为x28单脉冲、f0、B0、policy1、无后续输入；直接调用现有反应函数运行1200个月，没有全局参数扫描。

|组|热态x≥20旧→新|首次严格归零月旧→新|倍率|
|---|---:|---:|---:|
|Christian：Catholic/Orthodox同型|185→413月（15.4→34.4年）|242→473|热期2.23倍|
|默认宗教亲和1|227→423月（18.9→35.3年）|275→473|热期1.86倍|
|Muslim，包括Sunni|558→558月（46.5年）|584→584|1200月x/f逐位相同|

Christian下降沿跨绝对x90/50/20的月份为47/164/185→110/385/413；90→50段117→275月，而50→20仅21→28月、20→1仅15→16月。因此主要拉长高态与前半段衰退，不是把最后的归零尾巴简单拉长一倍。所有局部f均单调不降，所有无后续输入脉冲最终x=0；持续外部供给的情况不据此宣称必定归零。

## 用户截图的1570年同地点比较

使用同一1570年1月年度帧（month2796）；x为量化effective强度，f为原始fatigue的年度量化值。热龄是从首次年度hot样本算起，不能当作精确首达月；首段跨度为首次年度hot到随后首次年度cold的采样间隔，可能遗漏年度之间短暂跌出或再热。

|地点|1570 x旧→新|1570 f旧→新|首次年度hot热龄旧→新|首段hot→cold年度跨度旧→新|
|---|---:|---:|---:|---:|
|Warsaw|98.14→97.99|.031→.039|1→4年|16→36年|
|Riga|89.94→95.07|.082→.047|4→6年|16→36年|
|Moscow|18.52→45.33|.275→.216|45→45年|28→46年|
|Constantinople|16.45→19.70|.302→.239|75→75年|40→45年|

Moscow在同热龄下由低于20变为45.33，是后方保持热态的直接改善。Warsaw的新f略高并不反驳归一，因为它本轮更早3年变热；不能忽略暴露年龄。君堡虽衰退较慢，1570仍低于20，不把全部后方说成已恢复高态。年度首段结束后也可能再次被输入抬升，表内跨度不是永久退出日期。

Al Mukha源点的精确月度首波仍629个月，源及四邻首次x20月份与p003一致；1570仍x0、f约.475。Tabriz实际为Shia、同属Muslim组，1570也仍x0/f约.478，但年度首次退hot样本早了1年。这说明局部同输入恒等不能泛化为所有Muslim地区的实际全网轨迹恒等。

## 全网收益与副作用

|指标|p003原疲劳|新归一|
|---|---:|---:|
|正式A/B fit到达|21/24|22/24|
|容差内 / 两倍容差内|3 / 9|4 / 10|
|order|.714286|.750000|
|Balkan咖啡同期hot人口峰值|29.909%|84.557%|
|Guinea烟草同期hot人口峰值|47.044%|47.044%|
|也门1600年后任何点hot月数|19|48|

Balkan恢复跨半人口，累计433个月、最长连续422个月；coffee4恢复到达。coffee7意大利与tobacco9 Guinea仍缺，三条负约束仍失败。共同到达项误差5项改善、6项恶化、10项相同，不是全面更优。

保持供体热态会改变后续输入资格与竞争。Vienna咖啡单城精确first20从1553.75提前到1520.42（400个月），London咖啡反而1555.83→1556.67（晚10个月）；London茶城市1613.67→1618.25（晚55个月）。城市月度诊断与上表年度样本精度不同，均在配对JSON中分开记录。

也门增加的48个晚期hot月全部来自Adan/node7358再热，发生在1619年10月至1636年11月的范围内，并非连续48月；源Al Mukha没有晚期复燃。它是需要保留的副作用，不能用Sunni局部规则未改掩盖。Tobacco年度gzip与旧p003逐字节相同；tea因竞争等全网反馈改变，未把“直接疲劳算子未改”误写成输出恒等。

## 完成性与复现

完成记录6000月、service_complete=true；三商品各501帧，mask均为空，owner逐帧同世界一致，固定习俗保持，无主地effective x/stage仍隔断。原页面数据gzip保持；两个对照页只更新导航，旧index/validation字节另存，不宣称导航文件未变。

新三商品及p003原疲劳页已在隔离Edge实际加载；新旧1570年同相机截图显示后方热态更厚，保存在候选run的`normalized_1570_browser.png`和`p003_original_1570_browser.png`。HTTP文件SHA、缓存版本和导航复核记录为`browser_validation.json`。最后可选的p00375第三页渲染检查停滞后已结束辅助进程；该页HTTP及导航通过，不冒充三页均完成渲染。

使用eu5环境绝对Python路径与UTF-8，新输出目录：

```powershell
$env:PYTHONUTF8='1'
& C:\Users\Hades\anaconda3\envs\eu5\python.exe -m tools.obsession_sim.epsilon_experiment --current --unmasked-playback --candidate-protocol docs/design/obsession/experiments/coffee_fatigue_normalization/protocol.json --out tmp/obsession_coffee_fatigue_norm_reproduction_new
```

当前页面是新试验，不修改冻结工作基线的验收状态；本轮未加入持久传统，也未继续调整p、源、remote或其他商品参数。
