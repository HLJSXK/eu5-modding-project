# 也门陆路前沿：J=.18三臂标定与渠道审计

2026-11-16。**陆地历史速度应以实际也门源到Hedjaz/Egypt/Persia的传播与原人口半热时点标定。.1517只是此前已测困难场景的接力可持续下限和回流外溢可行性证据，不是这条陆路历史时间的标定结果。**Lisbon/London不再用作本次速度目标。

本轮固定J=.18，没有采样新J。原生邻接-only C的Hedjaz于1497-01、Persia于1568-07达到原人口半数x≥20，已在1505±15、1575±25的原容差内；Egypt同为1568-07，比1520晚48.5年。因此不能根据mixed生产中Persia早约42年就继续降低J，也不能由单J的三臂推出全J空间不存在共同解或宣布新最优值。当前配置仍为既有J=.18，没有优化或采用新参数。

## 本轮标定目标、源与三种口径

用户指定Hedjaz1505、Egypt1520、Persia1575为标定目标，Levant1535仅作途中诊断。Egypt在旧研究是holdout，此次获用户明确指定参与标定；独立profile保留原split字段，另记本研究role=calibration，不能再称本轮盲验证。旧split文件、旧评分与全部旧科学结果不改。

三臂均为当前自有graph/R_base/8输入、原生三商品R/S/seed0、实际3600月，终点1637。A为生产原规则；B用原生disabled_rules禁contact+ownership、保留market接收；C在B上再禁market接收。开关作用于所有商品，包含竞争、随机试验消费和全网反馈；它们是明示诊断，不是production规则变更。C仍计算市场私有状态，但正、负共享market对地点的接收都为零。

三臂实际咖啡源均为al_mukha/node7348：m1319=1446-12开始，m1322首次6、m1326=1447-07首次20；真正active区间1319–1558，每月+2共240次/480 offered剂量。它是原有有限连续源，不能替换成旧回流夹具的单针+28，也不能把地区Yemen半热日期当源起点。

下表日期是同月当前人口权重至少50%的地点effective x≥20的首次月份；“源后”从实际激活m1319计。没有累计ever-hot，没有删去未达/不可达人口。

|区域与原目标|A production：first50；源后|B no contact/ownership|C native adjacency-only|
|---|---|---|---|
|Hedjaz 1505±15年|1489-11；515月|1490-02；518月|1497-01；601月|
|Egypt 1520±15年|1501-11；659月|1532-11；1031月|1568-07；1459月|
|Persia 1575±25年|1533-06；1038月|1541-07；1135月|1568-07；1459月|
|Levant（途中诊断） 1535±15年|1514-04；808月|1528-05；977月|1560-04；1360月|

A的Hedjaz/Levant/Persia分别m1834/2127/2357，与保留current精确相同，新增observer与原formal observer同时核对；Egypt新增精确月观察为m1978。全部人口分母保留，Egypt82点/5076.159人口包括6个native不可达绿洲的34.521人口。

## 生产时点为何不能直接叫陆路前沿

A的Egypt首正/6/20同为m1852，是Cairo接受ownership +28；在m1978半热时，已热人口2682.207全部带remote/market可能祖先暴露，source-rooted native/land正adj机会连接人口为零。它不能充作也门连续邻接前沿的到达时点。

Hedjaz在A半热前区内没有direct正注入，但已热人口同样全带可能remote祖先标记；区外捷径与市场预热可以再沿邻接进入目标区。“目标区内没有商人/所有权注入”不足以证明未污染。A中四区实际正direct记录均为ownership，不能据此将整个A-B差值当成单ownership的独立效果。

|区域|B比A晚：combined远程通道诊断|C比B晚：共享market接收诊断|
|---|---:|---:|
|Hedjaz|3月|83月|
|Egypt|372月|428月|
|Levant|169月|383月|
|Persia|97月|324月|

B/C的真实direct尝试与contact诊断记录均为零。B保有市场预热，C全图正market接收offer总量及selected signed接收offer均为零。B-C移除的是整个正负market接收机制，不是只关一项正剂量；A-B还包含跨商品和随机网络反馈。这些差值只对本轮固定J/世界/种子和干预口径成立。

## 可复核的源前沿、x/f与路线边界

C区内分别首个正、首次6、首次20如下，它们不一定属于同一地点，更不等于区域半人口时点。

|C区域|首正月|首次6月|首次20月|first50月|
|---|---:|---:|---:|---:|
|Hedjaz|1789|1809|1821|1920|
|Egypt|2383|2403|2415|2778|
|Levant|2317|2337|2349|2679|
|Persia|2317|2337|2349|2778|

全图保存首次正/6/20时的x/f与污染flags、实际正adj offer的全部snapshot合格热邻边、原chosen witness和source-rooted机会parent证书。C的Hedjaz首次20节点f为.00334931；Egypt/Levant/Persia已到20节点f为.00334931–.00374330，没有把冷接力视为无疲劳。按first50当月新hot节点中最小ID导出的例证为Khulays18hop、Rashid44hop、Qaryatayn41hop、Tabriz44hop，均逐段连回实际源、parent snapshot x≥20且连接时间严格递增，详[C机会路径例证](experiments/yemen_land_calibration_20261116/C_route_examples.json)。它是一个可行机会链证书，不是唯一必要父或最短制胜路径。

详细逐月x/f只覆盖Yemen与四区域共826节点；中间Asir/Hail/Qassim/Iraq等走廊保留全图首次阈值x/f、边摘要和parent snapshot，未保存其完整逐月私有轨迹。图含184条strait；static hop只给地理下界，忽略动态owner/road接收条件，不能用hop×孤立33月代替真实结果。

C到达时Hedjaz没有possible_strait标记；Egypt/Levant/Persia已热人口均带可能strait祖先标记，同时source-rooted strict-land机会连接的热人口又都超过原总人口半数。两条证据必须并列：不能据机会路径存在宣称strait不必要，也不能据可能祖先标记断言strait必要。本轮没有另跑删strait的反事实，C称“无remote/market的原生邻接”，不冒称已隔离的纯陆路必要因果时间。A/B的ever-source-exposed机会标记还能跨冷却/复燃保留，尤其不能把它当作一路连续hot的因果热链。

## 仅C、0<J≤.18的条件下界（不是新增生产run）

另用当前h=.5、每月两次反应后接收input的顺序，构造故意放宽的比较系统：z=x/100，U0=0，U(n+1)=R(R(Un))+.0036，R(z)=z+max(z(1−z)(z−.06),0)。它令A恒2、f恒0，删去所有天然负项、竞争和门控，并让每个可服务月都收满剂量。R在首次过20所需的区间保序，因此它从上方包住实际C的冷接收点；这不是固定“33月/hop”的静态经验公式。

IEEE运算可能产生.36000000000000004，故重算另将每月dose放宽到.3600000001、每个乐观半步再加1e-10强度并向+∞ nextafter。放宽后第28月仍仅18.419625564，第29月22.956030515；每边至少29月的结论不靠末位相等。current initial_customs为空，C中tea/tobacco无连续源且x0不变量，AlMukha不在wine区、源preemption0；源首hot前也无咖啡hot donor，所以此范围源首20仍为m1326，与J无关。

Egypt原分母中native距离≤42仅1968.547/5076.159=38.780247%，≤43为2702.297/5076.159=53.235074%；每月冻结sender禁止同月跨跳、single witness不叠加。因此即使采用上述更快比较系统，半人口最早也不早于1326+43×29=m2573=1551-06，仍比原容差上界1535-01晚197月。**在“C、当前world/source/其余参数固定、0<J≤.18”这个明确范围，继续降低J不能让Egypt进入1520±15年，故也不能让三目标同时进入原容差。**不外推到保留market的B、production A或J>.18，不宣称所有J都无共同解。

完整假设、保序说明、原人口CDF和来源SHA见[条件界证书](experiments/yemen_land_calibration_20261116/optimistic_bound.json)；[小脚本](experiments/yemen_land_calibration_20261116/optimistic_bound.py)仅读C/当前源码并做标量比较重算，不构造StructuralRun、不启动新J候选。

## 验证、保留与本轮边界

5项聚焦门禁通过：actual source未激活的2月A前缀合法保存且5个原market字段/全状态精确一致；24月真实source+adj+market+inject暖夹具仪表中立；非累计半人口反例；隐藏owner<0正raw状态不误判灭绝；原生contact/ownership正control与B/C零通道、B正market/C零market反例。暖夹具state/U/FIFO/ledger/全部原生RNG/marker完全一致。三臂14个top-level artifacts与own8字节另经独立只读核验，原人口逐月重算first50一致，无遗留P1/P2。

全部三臂按协议完成3600月，四区均已达到first50；不存在把未达简单宣称永久失败的情况。实现仅在私有raw x和market_x全零、有限源结束、原生未来事件/pending空且remote关闭时才允许有限波灭绝判定；有效x为零不够。

- [独立协议](experiments/yemen_land_calibration_20261116/registration_J018/protocol.json) · [本轮calibration profile与Egypt用途](experiments/yemen_land_calibration_20261116/registration_J018/calibration_profile.json) · [5项预检](experiments/yemen_land_calibration_20261116/preflight_validation.json) · [三臂摘要](experiments/yemen_land_calibration_20261116/summary.json)
- [A原calibration](experiments/yemen_land_calibration_20261116/A_review/calibration.json) · [B原calibration](experiments/yemen_land_calibration_20261116/B_review/calibration.json) · [C原calibration](experiments/yemen_land_calibration_20261116/C_review/calibration.json)
- [A归档SHA收据](experiments/yemen_land_calibration_20261116/archive_A_receipt.json) · [B短路径归档SHA收据](experiments/yemen_land_calibration_20261116/archive_B_short_receipt.json) · [C归档SHA收据](experiments/yemen_land_calibration_20261116/archive_C_receipt.json)

完整compact输出原bytes保存在tmp/yland_A_20261116（40,751,759B）、B（37,682,495B）、C（34,256,247B），源Temp和既有B_j018副本保留，嵌入Temp路径未重写。用时A931.05s/B306.57s/C238.27s。物理runtime7b1488d1…/world8b103b68…和旧89/旧science/current未改；runner90e2c664…、testc1f74b85…、protocoldbcc10e3…原SHA完整记录在preflight。新增工具用途已写overview，local BRIEF已再生，双根知识检查5项通过，没有重跑无关门禁或发布。
