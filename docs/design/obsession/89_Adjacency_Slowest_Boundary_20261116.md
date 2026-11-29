# 低剂量邻接接力边界：局部搜索与真实世界验证

2026-11-16。**本次1e-4网格、六种固定冷起场景的广义接力最低已测共同通过值为J=.1517；相邻.1516真实灭绝。J=.1517也通过了本次真实世界代表冷落点的一、二跳观察。**这限定于已测场景、有限链及本轮R/S/seed0，不是全实数、无限链或全世界时序最慢的证明。当前配置与发布仍保持J=.18；本页是实验结果，不是新current交接。

## 边界为何从.1522修正为.1517

.1522是较保守的“child须在donor首个连续热段结束前到20”重叠边界；.1521在该合同第二跳失败，却能在donor断热后靠已有x继续自激。因此不能把首热期不重叠当成永久断链。

广义合同允许这段原生残余增长，失败须实际所有节点x和market_x归零且无未来输入。.1516在月1787真灭绝；.1517六环境10节点均9跳通过，最限制的酒区咖啡另通过16节点15跳，末点月5837，未被6000月上限删失。后继逐跳390/392月，热期347/348月，child可比上游断热晚42/45月到20。有限实测周期不能推出无限链保证。

统一J由酒区咖啡限制：其后继较J=.18的155月慢至390/392月，约2.52倍；烟草只从54月慢至66月，约1.22倍。.1517剂量较.18低15.72%，并不使每种商品同比减速。完整合同、全部失败点、六环境与长链原始来源见[局部报告](experiments/adjacency_boundary_20261116/local_report.md)及[广义验证](experiments/adjacency_boundary_20261116/sustained_validation.json)。

## 真实落点：能保住哪些冷邻域

两候选各自复用current自己的graph、R_base和8份归档输入；只改fixed.any_hot_J，固定R/S/seed0、fit-only、6000月。预先固定Lisbon、Madrid、London、Venice、Bruges、Temasek、Isfahan，三商品全部保留观察，没有按结果挑城。

下表每格为“首个实际正remote注入日期；之后一跳/二跳首次20的月数”。cold以该注入前一月末x=0判定；virgin cold另要求f=0，并排除邻点首次20前的直接正注入和连续source。本表候选的数值均取virgin cold子集。

|场景|current J=.18|保守J=.1522|广义边界J=.1517|
|---|---|---|---|
|咖啡 Lisbon|1528-09；155/309|1538-05；345/683|1538-09；369/729|
|咖啡 London|1581-11；108/215|1583-09；152/302|1586-03；153/304|
|咖啡 Venice|1512-07；155/310|1518-07；345/690|1518-09；369/742|
|咖啡 Madrid|1561-01；152–153 / 已覆盖5点280，其余5点无月度|1561-07；342/599|1561-06；预热，不列冷接力|
|茶 Isfahan|1598-02；77/152|1635-08；101/200|1626-03；101/200|
|茶 Temasek|1402-12；邻点仅年度采样|1402-12；54/108|1402-12；54/108|
|烟草 Lisbon|1521-03；邻点仅年度采样|1521-03；66/131|1521-03；66/132|
|烟草 Bruges|1522-05；邻点仅年度采样|1522-05；66/131–132|1522-05；66/132|

.1522在表列场景有96个virgin cold“节点×商品”邻点记录，.1517有86个，均最终到20，没有这些可比冷邻点的断链。Madrid .1522仅5个一跳与5个二跳符合该条件；.1517全部7个一跳和10个二跳已预热，故不计其中心冷起接力。其他预热、负lag或另有remote来源的点只保留全局观察；全276条邻点记录不能全部充作中心接力成功证据。

所有表列冷邻域均有正market接收offer参与；单一any-hot witness不是唯一因果parent。实际adj offer、signed market offer、服务、接受/拒绝inject及源marker/概率分别留档。跨J还会改变抽签消费、落地时间与全网反馈，因此“最终到20”不证明纯邻接必要性。baseline烟草与Temasek邻点只有年度量化帧，不能冒充精确首次20；Isfahan baseline为精确月度hot bits但没有x/f。

**首波冷起成功没有修复后期retain-fatigue不复燃。**表列候选的virgin邻点在首个热段结束后，本轮都未再次到20；这不担保所有商人、所有晚期回流或所有非同质路径可持续。

## 全网减慢与非单调反馈

下表按实际同一month-start市场快照，将eligible x≥20地点数N加权求平均年份。N是地点数，不是人口或采纳率；这些描述性指标没有加入原验收。

|商品|J=.1522平均年份后移|J=.1517平均年份后移|累计hot地点月相对current：.1522 / .1517|
|---|---:|---:|---:|
|咖啡|16.09年|15.32年|96.92% / 96.62%|
|茶|31.25年|30.32年|98.11% / 98.42%|
|烟草|6.82年|6.33年|99.71% / 99.67%|

主要变化是整波右移；累计热地点月接近不能解释为没有减速。统一J下烟草仍明显更快：真实Lisbon/Bruges冷邻首跳约5.5年，二跳约11年，远短于酒区咖啡。两完整run均保留了未改变的原目标算子。

**全网时序不随J逐点单调。**.1517比.1522剂量更低，coffee_11却从1634-05提前到1581-02，早639月；Isfahan茶落点也早113月。咖啡峰值由current6089降至.1522的5240，而.1517回到5861；总热地点月亦有非单调项。这些差异是同一seed下的动态反馈，不能将.1517称为所有日期最晚或最佳全局配置。

## 原验收副作用与仍未解决的问题

35条原定义完整保留：正式分母为24条B级fit，另有coffee_0 C级参考，其余holdout/输入等不评分。没有以显示全图为由评分holdout。

|完整世界|24B到达|严格容差内|累计2tol内|
|---|---:|---:|---:|
|current J=.18|20|5|13|
|J=.1522|20|8|15|
|J=.1517|20|7|15|

这些分数用于列副作用，未用于择参或自动采用。.1517的低地烟草目标于1538-10到达，比1600仍早61.25年；.1522为1538-08。Guinea烟草仍未达；coffee_7、tea_5、tea_9也仍未达。Venice/Isfahan的局部邻域可点火，不等于意大利/波斯全区域人口门槛通过。

两run仍有2项负约束违规：咖啡东亚1650前，.1522为1589-07、.1517为1592-05；茶安纳托利亚1800前，分别1627-09、1627-01。其他约束未见违规不等于结构都可有效检验，Muslim wine/coffee仍受wine最高30限制。K1/K2/K5均失败；K3未实现/禁用，K4/K6/K7未形成有效判定，未判不等于通过。K1/K7原热度定义不是marker验收，原custom/offer与accepted边界限制沿用。

## 身份、验证与保留

物理runtime始终7b1488d1…，world始终8b103b68…；两新run source bundle同为73e8fbf6…，不是旧科学run重现。候选config恢复J=.18后逐值等parent，own8清单先对原run_started.saved_world_inputs，再逐byte SHA与frozen内部绑定。独立runner短核验4项通过：真实baseline2月35个NPZ字段、暖态24月有/无仪表state/U/FIFO/ledger/全部原生RNG/marker一致，以及额外配置和SHA偷换反例。两完整世界另获独立只读复核，无遗留P1/P2。

- [J=.1517 review与逐点证据](experiments/adjacency_boundary_20261116/world_J01517_review/report.md) · [原result](experiments/adjacency_boundary_20261116/world_J01517_review/result.json) · [验证](experiments/adjacency_boundary_20261116/world_J01517_review/validation.json)
- [J=.1522 review与逐点证据](experiments/adjacency_boundary_20261116/world_J01522_review/report.md) · [原result](experiments/adjacency_boundary_20261116/world_J01522_review/result.json) · [验证](experiments/adjacency_boundary_20261116/world_J01522_review/validation.json)
- [J=.1517原bytes归档收据](experiments/adjacency_boundary_20261116/archive_J01517_receipt.json) · [J=.1522原bytes归档收据](experiments/adjacency_boundary_20261116/archive_J01522_receipt.json) · [短门禁](experiments/adjacency_boundary_20261116/world_check/validation.json) · [原科学与控制文件保护收据](experiments/adjacency_boundary_20261116/protection_receipt.json)

完整compact runs已分别复制到tmp/adj_boundary_j01517_20261116（77,251,803B）和tmp/adj_boundary_j01522_20261116（77,434,943B），逐文件SHA一致；原Temp源及manifest中的Temp路径保持原字节。result分别8f51d7be…与941213ac…，用时2177.30s与2096.00s。首次深输出路径在初始化因Windows MAX_PATH失败，未执行月模拟；其新目录保留。没有恢复旧raw、再跑第三候选、提交、reset、clean、清理旧/Temp或发布。
