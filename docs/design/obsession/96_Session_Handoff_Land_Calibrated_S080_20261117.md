# 新session交接：当前陆路校准基础s=.80

2026-11-17。唯一repo `C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project`，所有repo命令显式此绝对workdir、PowerShell login:false。先共享CLAUDE/AGENTS、再本地CLAUDE/AGENTS及双BRIEF、跑双根context。固定Python `C:/Users/Hades/anaconda3/envs/eu5/python.exe`，PYTHONUTF8=1/PYTHONDONTWRITEBYTECODE=1；写worktree正常require_escalated。不checkout/reset/clean/commit、不新worktree/删旧raw/改ACL/跟随junction删除。

96覆盖94及更早文档的current描述；95是本次完整校准结果。用户本轮明确按陆路表找合理速度，优先于前一阶段十倍慢固定目标。选s=.80=原速度80%/减20%，内生过程约长25%；相对s=.1过慢端是加快8倍。没有新增商人指派，没有关闭现有通道，没有按全局分数选择。

当前自持run `tmp/land080_full_20261117`，49raw文件/179117572逻辑B；6000月R/S/seed0、三商品20893地点各501无mask帧。result `76ebf1b752ecf9a8f8339f2b274278a4f3e43e0e7b574d3ea89a4fc1f048f9ad`；source `37bf05820e29254ffa02082a555bede30224f9c0e00e4619666d35bc2ce84404`；runtime `f5cd7f12e8a489e016cc17330a54698e05eb88c142892dc00abe8ccc530c0d75`；world `8b103b68bfbe2d0bade4dee0951267ef168a93ce2d3f419afe8ecd7b09518e2e`；graph `885eb0440604f979939f2185f356b8d0bc79e51f3585f4d2769c335e63ee8ec3`。current config SHA `789d52a1bf782c7013aa49f0586e46c1c425eda4a80eed5286683fc0f5cfe827`，逐值等完整run.config，s=.8/J=.1517/disabled=[]/rollbacks=[]。

来源：原s1作为历史对照，原current s.1为过慢端点；实际s.8筛选4800月后，审计选择固定并独立完整6000。前4800月真实数组/事件/校准比对；全图只比共同年度0..4788，不冒4799全图对比。具体prefix与raw SHA在full_validation/promotion_receipt。

原源1446-12激活、源点1447-07首次20、区域源1457-01；三种起算敏感性有独立估计文件。实测汉1506-01/埃1522-09/波1567-03/Austria1695-09/NG1702-10落原窗；Levant1559-03晚9.17年出上界、Balkan1618-12更晚、Italy接触早与其它未达均保留，不说所有陆路已解。原Vienna←Bruges是在商人落地后2月的ownership实际跳跃，新s.8的实际source route不同；正常mixed模型并非纯邻接反事实。Egypt/France/Italy接触新增月度观察不改变旧formal split或人口分母。

[根当前动画](http://127.0.0.1:8778/) → land_s080；[校准表/图](http://127.0.0.1:8778/land_s080/calibration.html)；[原35＋8＋7表](http://127.0.0.1:8778/land_s080/benchmarks.html)。原s1、s.1与ownership-off raw均保留不改；旧页面只改对照标题/当前根导航，dynamic/map/markers/benchmark不变。Shared references/global frozen metadata保留原有效状态。

维护仅按需要用fresh短out，不自动扫参或跑6000：
```powershell
$env:PYTHONUTF8='1'; $env:PYTHONDONTWRITEBYTECODE='1'
& 'C:/Users/Hades/anaconda3/envs/eu5/python.exe' -m tools.obsession_sim.epsilon_experiment --current --unmasked-playback --months 2 --out <fresh>
# 或 --reproduce-run tmp/land080_full_20261117
```
只读被选run自己的graph/R_base/8 registered inputs并验原manifest SHA；历史source/reproduction标签不作外部加载器。普通不同runtime的reproduce仍拒绝；land协议显式绑定当前源/原s1比较/profile。不要改global structural_config/frozen_manifest设置时钟。

[95](95_Land_Clock_Calibration_S080_20261117.md)、[full validation](experiments/land_clock_calibration_20261117/full_validation.json)、[选择决定](experiments/land_clock_calibration_20261117/selection_decision.json)、[推广receipt](experiments/land_clock_calibration_20261117/promotion_receipt.json)。源码与raw复现路径见95。固定分工仍主代理规划审计/GPT-6.1 Sol实现数据；Sol错误先重试同Sol，不擅自换模型。不操作桌面浏览器或创建自动化。
