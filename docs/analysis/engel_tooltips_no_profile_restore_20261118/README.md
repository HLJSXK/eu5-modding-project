# 完整Engel／购买力tooltip恢复，身份profile继续停用

2026-11-18。用户已反馈无profile beta＋Engel版不卡，要求恢复tooltip。本轮未部署、启动游戏或提交，没有运行旧restore；先保存刚测不卡的源及输出，再选择性复用已接受的GUI生成块。

恢复：完整地点／国家Engel、国家商品百分比／金额／降序列表，地点／国家购买力表，HUD四区及tooltip，动态购买力地图。R5旧商品combined T/B简化继续；六槽、组分配、external、B/T／系数及单位支出仍是当前beta经济。身份getter／分派／profile容器／diet factor／禁忌扣除／weight接管没有恢复，108空壳资产保持。

显示在原市场×人口类型分配时观察同一个scope:sol_sub_target_amount，阶层合并平民；beta清T前复制total，再调用原排序／share／bar helper，不为显示重新遍历人口或回算经济。金额是本版默认参考价目标T，不是实际购买或当前市场价支出；商品金额单元格的中英hover已标注参考价，不增加说明字幕行。三类预算F和商品目标sum是两个不同分母。

Engel显示schema单独增加语义版本，旧R6／profile金额不能提前显示；PP schema独立。实际五目标producer/getter一致，另修复PP旧goods集合含零需求lumber造成的隐藏schema不匹配。新旧档在原同步月／年度刷新内填充；关闭时清显示，master-off有PP marker才进行一次PP地点清理，正常经济刷新不追加清扫。

经济无profile数值对照、完整UI／PP／schema与本轮前后实际生成样本验证见verification.json；精确增量见source.diff，输出哈希与before备份见generated_manifest.json和before*/。旧固定金额／逐身份测试不属于当前用户合同；没有改其断言伪装经济相同。

完整显示增加正常刷新时的显示统计和排序，不能承诺恢复后仍与无UI版一样流畅；需要通常授权部署、完整重启和原周期刷新后再确认。不得运行旧R9/R10或旧profile恢复脚本覆盖当前经济。
