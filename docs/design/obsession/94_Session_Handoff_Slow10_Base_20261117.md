# 新session交接：当前基础传播十倍慢

2026-11-17。唯一仓库 `C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project`；所有repo命令显式此绝对workdir、PowerShell login:false。先共享CLAUDE/AGENTS、再本地CLAUDE/AGENTS与双BRIEF，运行双根context builder。固定Python `C:/Users/Hades/anaconda3/envs/eu5/python.exe`，PYTHONUTF8=1、PYTHONDONTWRITEBYTECODE=1；写worktree正常require_escalated。不checkout/reset/clean/commit、不新worktree、不改ACL、不跟随junction删除。

## 当前选择覆盖旧current说明

用户多次要求真正把十年量级曲线变为百年量级，并明确先慢基础、随后再指定商人加速。主代理审计物理验证与完整run后授权将slow10作为当前基础；不是按fit score选best。94覆盖91/92关于current的表述，旧文件作为历史保留。

- 当前自持run：`tmp/slow10_20261117`，47原始文件/119,792,039逻辑B；全6000月、R/S/seed0、三商品20893节点各501无mask帧。
- result：`b7b0b556a7cba1cf9a30c1dc3723f1c0f9d2a545de76ad7f6ada6a762d387c3c`；source bundle：`1ce87f1385e5bc543791185180972da70b121dc831ce93aaccc833588ede8b84`。
- runtime：`f5cd7f12e8a489e016cc17330a54698e05eb88c142892dc00abe8ccc530c0d75`；world：`8b103b68bfbe2d0bade4dee0951267ef168a93ce2d3f419afe8ecd7b09518e2e`；graph：`885eb0440604f979939f2185f356b8d0bc79e51f3585f4d2769c335e63ee8ec3`。
- current config SHA256：`8f306fe467bc1bb9d259e2a34c03167ff459aa8f187758a0ec12d6ec0834736a`，逐值等于新run.config。s=.1、J=.1517、disabled_rules=[]、rollbacks=[]；所有原商人/ownership/world通道正常，没有新增指定商人事实。
- 根入口[当前动画](http://127.0.0.1:8778/)进入[slow10](http://127.0.0.1:8778/slow10_J01517/?autoplay=1)，[曲线](http://127.0.0.1:8778/slow10_J01517/curves.html)，[原35＋8＋7完整表](http://127.0.0.1:8778/slow10_J01517/benchmarks.html)。127.0.0.1:8778用固定Python隐藏服务，根目录为experiments/epsilon_slowdown/replay；恢复时不操作其它服务。

## 物理时钟与科学边界

唯一配置变化是fixed.endogenous_time_scale=.1，地点正负反应和fatigue同缩放、邻接累积offer同缩放、市场相对.5保留而有效.05；signed正delta只缩一次，负包络用有效dt且q用内部速度。持续coffee源实际开始日期/选择不变，月offer2→.2，240内生月→2400日历月；归一化源脉冲总offer不削弱。世界历史日期、驻商/所有权事实及28点离散输入的概率/剂量保持日历；不意味着每个实际城市都10倍。

保留原强度/T/eps阈值、原f1开局门禁、满f拒正输入/负冷却和已有x反应、any-hot不叠加、marker持久语义、原FIFO。慢模式真实sub-delta输入写保留，防数值门槛吞掉缩小驱动。无J/epsilon救分，无身份硬锁。

验证：茶首冷接收点8.50→83.75年，hot19→190.25年；六场景首跳9.709–10.078倍，donor hot9.995–10.010倍，峰保持。源/market同步曲线与默认s1归档原源码1600月小链和全世界2月prefix逐值一致；30 focused检查通过。原生隔离试验不是全世界结果。真实源→hays38→370月=9.737倍、两点无external正inject；热期到1837仍热，按右删失报告，不伪造完整hot持续10倍。London商人冲击仍可能快跳；Lisbon本轮未热，不当陆路标定。

正式fit6/24到达、0严格/0累计2tol，C源区/9holdout/输入行不混分母。零观察负约束不等于所有机制已验收；K1/K5失败，K2/K4/K6/K7未有效判定，K3禁用；未判不算通过。各K旧heat/marker、wine上限等原定义限制保留。目标人口分母、阈值与原35+8+7都未改。用户下一阶段若指派商人加速再实现，不自动新增。

## 保留比较与可复现证据

原速度全机制 `tmp/j1517_play_20261116`（原49文件167,921,430B）与原速度ownership-off `tmp/ownoff1517_20261116`均原bytes保留；旧页面只有标题/导航更新，dynamic/map/marker/benchmarks数据不动。原始新旧run内source/reproduction标签是科学来历，不应沿标签去加载旧父raw；维护只读被选run自身graph/R_base/own8。

[93报告](93_Basic_Propagation_TimeScale10_20261117.md)、[protocol](experiments/time_scale10_20261117/protocol.json)、[probe证据](experiments/time_scale10_20261117/probe_validation.json)、[世界比较](experiments/time_scale10_20261117/comparison.json)、[验证](experiments/time_scale10_20261117/validation.json)、[推广receipt](experiments/time_scale10_20261117/promotion_receipt.json)。Native原始results/17 NPZ在`tmp/slow10_probe_20261117`；旧源码兼容输入在`tmp/slow10_reference_code_20261117`与reference_probe目录。脚本为`time_scale_probe.py`、`time_scale_probe_review.py`、`time_scale_review.py`，93有精确链接。普通reproduce不同runtime仍拒绝；本实验只有显式time-scale协议允许新runtime对照旧source。

## 唯一维护入口

仅按实际验证需求用fresh短out，不自动跑新6000或参数网格：

```powershell
$env:PYTHONUTF8='1'; $env:PYTHONDONTWRITEBYTECODE='1'
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' -m tools.obsession_sim.epsilon_experiment --current --unmasked-playback --months 2 --out <fresh-short-output>
# 或
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' -m tools.obsession_sim.epsilon_experiment --reproduce-run tmp/slow10_20261117 --unmasked-playback --months 2 --out <fresh-short-output>
```

新run自持world8，逐项SHA对原run_started.saved_world_inputs。constructor仍需当前global frozen元数据内部有效及shared references；不要改global structural_config/frozen_manifest设时钟。物理runtime/源归档对应f5cd新实现；新current不需要旧J1517raw才能运行。旧91文档是历史入口，不反向覆盖新current。

固定分工：主代理规划审计，具体实现/模拟/数据委派GPT-6.1 Sol；额度报错先重试原Sol，不擅自换模型。除用户后续明确任务外不继续调参、不恢复已删旧best/raw、不创建自动化；不操作桌面浏览器。
