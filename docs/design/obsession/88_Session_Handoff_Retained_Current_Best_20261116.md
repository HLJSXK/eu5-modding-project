# 新session交接：只保当前与历史最佳

2026-11-16。**唯一仓库：`C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project`，branch `codex/obsession`。所有repo命令必须显式使用这个绝对workdir；新chat默认cwd即使显示Documents也不能在主工作区操作。** HEAD仍7bee，不等于未提交最新模型；禁止checkout/reset/clean/提交、另建worktree或覆盖已有删除成果。先按该worktree读取共享/本地CLAUDE、AGENTS、两BRIEF与context builder；`.eu5-base`和两个tmp junction只读，不跟随删除。

## 当前事实与操作

只保留两套完整6000月科学run：

|角色|完整目录|身份与结果|
|---|---|---|
|当前|tmp/obsession_merchant_world_full_20261116|result ddf9087d55139e095d3d04ff51847109de6dae171326804d5cd42487780fbf54；source73c90ba31e506537d5e6c5dc5b9f06179c8e1b52d5a3e08ac069f9c0d32ecd40；runtime7b1488d1…/world8b103b68…；20到达/5strict/13累计2tol|
|历史最佳，仅回退对照|tmp/obsession_market_count_full_20261114_retry1|result4738d6f2…/sourcef6abad50…/runtime8c2165b6…；checkpoint7bee；21/6/14|

[当前动画](http://127.0.0.1:8778/?v=ddf9087d55139e09-merchant-world&autoplay=1) · [当前原完整35＋8＋7表](http://127.0.0.1:8778/benchmarks.html) · [历史最佳count](http://127.0.0.1:8778/count_checkpoint/)。只留这两版导航。原表内J018仍是真实科学参考身份，不能换成best冒充直接父；旧J018/spread080/cooling050完整raw和播放已退役，只有SHA薄身份/原result/source/必要小证据，不是完整run。

Python固定 `C:/Users/Hades/anaconda3/envs/eu5/python.exe`；设置PYTHONUTF8=1、PYTHONDONTWRITEBYTECODE=1。PowerShell工具用login:false避免profile启动长等待；写此worktree正常require_escalated，不绕权限。首轮只读核对，不自动模拟/调参/补源。

当前维护入口（仅用户明确需要时执行，全新输出目录，推荐OS Temp避免重复大输入）：

```powershell
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' -m tools.obsession_sim.epsilon_experiment --current --unmasked-playback --months 2 --out <fresh>
# 或 --reproduce-run tmp/obsession_merchant_world_full_20261116 替换 --current
```

必须读current自己graph/R_base与inputs/registered_world的8个facts/manifest/priors/spec/targets/measurement/faith输入；清单须等原run_started.saved_world_inputs再验SHA。R_base不是全世界。构造仍要求当前global frozen元数据内部有效。input_parent旧J018是历史来源标签，其thin身份在fixtures/retained_science_20261116；当前维护不需恢复它的完整raw。旧完整protocol/review命令明确退役，历史注册只可identity_only核元数据，不执行旧算子或伪造runtime。

best精确重现需要其8c原源码、自己的保存输入和原9ade事实，不能在当前7b下假称相同模型，不自动checkout7bee。原9ade与作者224e、最终b04世界及Welser生成证据在merchant_world_repair/pre_repair和当前自有8档，均保原bytes。

## 四组必须保持的机制边界

1. **origin只开局x0/f1，绝无原产身份硬锁。** 通用满f才拒正输入，任何非origin同样适用；partial不乘(1-f)。负冷却、已有x原反应衰减、满f但仍hot的donor出流保留。移入/移出market或owner变化不按origin重置x/f；initial_origin_nodes只是静态来源metadata。
2. 三good统一single-witness any-hot，J=.18；多个热邻不叠加，咖啡专属fatigue归一/H=.7不套茶烟草。market marker达20激活后持久，商人读flag允许source xM0；reverse目标未flag。ordinary ownership仍读实际hot地点；原产zero不补ownership来源。当前market参数s=.5、D=.005N/内部月（.0025N/历月）、T=.06、c=.5只缩自然负g、正gain=.16/late负包络、retain eps=.00175；完整参数以current config为准，旧T003误版不作父版。
3. 新world R驻商按host-local处理，ownership后解析actor，不因同market远处领地遮蔽；市场中心/接收资格原条件仍保留，影响所有good。facts1568，Welser1528主体按augsburg实际AGC而非NUR/AUG；Lisbon Augsburg1503–1522为末次1521证据窗，NUR1530–1550为年代代理，不声称精确商馆关闭日。八归档输入才是所选世界，不仅R_base。
4. latest20/5/13与烟草1521-03真实CAS标记源96/97→Lisbon+28，只是一轮新世界结果；低地1535-10仍比目标1600早约64年，Guinea未达。通路打通不是时序校准；best21/6/14只是另一机制回退对照。K原热度定义不是marker验收，原人口分母/目标不删改，不把未判当通过。

## 已完成清理与验证

原25+独立补充1共26literal、668files、950,367,562B（约906.34MiB）已删，失败0；无ACL改动/junction遍历/reset/clean/提交。current冻结run/replay科学文件不变，只served root/best导航副本维护。原3旧full身份与source/result等小档迁thin；旧236证据/71receipt blobs仍在。受影响原61源码原bytes归档，新82维护门禁SHA另记；旧full-only测试.py.archived，不靠skip/xfail。

预删82指定维护门禁通过；删除后OS Temp current真2月own8/36字段前缀、22HTTP、2页JS、2full科学SHA与thin/原证据核验通过。没有重复82或新6000。小receipt保留，原pytest/维护大副本也已按补充计划删。当前物理7b与full世界8b没改。

最终权威清单与收据：`docs/design/obsession/cleanup_20261116/final_cleanup_validation.json`，引用原plan16f…、补充plan481e…、两删除receipt及post核验；[清理报告](cleanup_20261116/report.md)。方法85、结果86与历史方法/小图/原比较表均保留；旧handoff中的“current/保留”以本88和final manifest为准。

## 未解问题与下一步

烟草时序仍有早到/Guinea缺失，咖啡后期中心反复回流而邻点不复燃；不能据分数自动采用或再扫参。后续要先按用户新目标规划审计，再授权具体模型/数据/模拟工作。本次新chat由当前主代理建立；接手首轮只读确认，用户后续任务即为相应执行授权，不重复确认；主代理规划审计，具体实现/数据委派GPT-6.1 Sol。
