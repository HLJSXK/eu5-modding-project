# 新session交接：只保历史最佳与最新正确自然冷却版

> 清理已完成：两批经独立审计/主审按SHA放行，共61个literal目标，2,303,763,488逻辑字节（约2.146GiB），失败0。原46和补充15的执行收据分别保留。

用户分工偏好：主代理只规划与审计；具体实现、模拟、数据工作委派GPT6.1 Sol。

2026-11-15。先只读确认，不新建worktree、不checkout历史tag、不自动新实验/6000月、不提交或push。

**唯一工作目录：`C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project`，branch `codex/obsession`。** 新chat使用同project/local；即使默认cwd显示Documents主工作区，也必须先转到上述现有obsession路径。HEAD仍7bee0159，但工作树有多轮最新版与清理未提交成果；禁止reset/clean或checkout7bee覆盖它们。

先按该worktree指令依次读 `.eu5-base/CLAUDE.md`、`.eu5-base/AGENTS.md`、`CLAUDE.md`、`AGENTS.md`、共享/本地BRIEF，并用本worktree `scripts/ai_context.py`累计两根上下文。环境Python固定 `C:/Users/Hades/anaconda3/envs/eu5/python.exe`，`PYTHONUTF8=1`；不conda run。`.eu5-base`指共享base，两个tmp真实图/世界junction指主工作区，本轮均不跟随/删除。

## 两个完整保留版本

|角色|完整目录（相对上述worktree）|科学身份|成绩与地位|
|---|---|---|---|
|用户选定历史最佳|`tmp/obsession_market_count_full_20261114_retry1`|runtime `8c2165b6dff3d6b26de10c810fffa0a886ce2f4bff2da89506da307f704ceeb8`；result `4738d6f2f4b5fdf8c01eae22c08d1766a5cbb5ec790b9c53b976be87b53b4b57`；source `f6abad5024ff1e5f9c652927357404d757bf7b6e50c8d2a73fd94da33567ce88`|count k=.001/N阈20、coffee H=.7；21/24到达、6strict、14累计2tol，2negative；selected checkpoint7bee/tag，非全面验收|
|最新版正确试验|`tmp/obsession_market_cooling050_full_20261115`|runtime `af41629950b384f50743ba0f9f73dbd96d598c960444a9d6577b2603bfa858ac`；result `433327a0b740aec905265bb74fac83c6f791a8938ed1398e69c5a9d975644adc`；source `ddcf3978149b889c81574d02634e34ad12e60edfc25f5637ddba2db8e813227c`|6000月R/S/seed0 fit-only；22/24到达、3strict、10累计2tol、3negative；最新实验未被用户选为新最佳|

两版原始saved graph/R_base、source/observer_raw、manifest/result/completed、原年度/月度产物全部保留，82件逐SHA不变。原格式各异：best只有其当时真实记录的年度与月度诊断，不能伪造全图月度地点轨迹；latest另含全市场月度x/f/N/D/I、三城/实际桥月序。保留记录见[清理审计](cleanup_20261115/report.md)和[最终清理核验](cleanup_20261115/final_cleanup_validation.json)。

当前动画 http://127.0.0.1:8778/?v=433327a0b740aec9-market-cooling050&autoplay=1 ，best http://127.0.0.1:8778/count_checkpoint/ 。当前与best原完整35+8+7表都留；**这是保留版本对照，best不是最新版科学父。** 最新原研究父仍半速790bd399/runtime511e，原对照50表数值/身份不改；790b大raw/动画已退役，manifest/source/result等已薄存至 `tools/obsession_sim/fixtures/retained_science_20261115/obsession_market_half_contact_full_20261115/`。

## 正确机制与已纠正误版

用户要求减弱市场低热态自然冷却，**不是降低阈值**。T003（54a4…）误解需求，已作废，不是本轮父版/成绩对照；原身份/source/result字节在薄fixture，历史报告72/73醒目标废，旧大数组/播放已按授权清理。活跃T旋钮/启动注册拒绝该误版，原错误测试按.py.archived留史。

正确790b原18物理文件先精确恢复至511e、原九播放/指针也恢复后，才做唯一c=.5试验：

`z=xM/100; g=z(1-z)(z-.06); dz=max(g,0)+.5*min(g,0)-f*z`。

只缩自然负g；正g、疲劳抑制−fz、疲劳积累/retain规则和地点原算子不变，零疲劳g零点仍x6。f轨迹可因x改变，不能说全程f相同。参数 `market_natural_cooling_scale`默认1走原表达式/运算顺序/U；同态/旧511e全算子回归已过。

市场仍s=.5、dt=.5一子步，名义D=.005N/内部月、实际历月D=.0025N；N为月初当前有效地点≥20绝对数（有主/有效market/非固定zone），不按人口或市场大小除。月初world→冻结N→市场反应/驱动→冻结I供本月原serve，地点变化下月才回N，不新增市场调度。

输出仍原late曲线：up=.2 max(实际ΔxM,0)；down=−s E(z) min(1,max(−实际ΔxM/s,0)/.01)。E是原C96/归一late低态安全smoothstep包络（详74）；这里s=.5与自然c=.5是不同系数，勿互换。接受门控/正负subdelta写回/合计后clip保留，负输入不当正接触证据。

merchant：coffee/tobacco读本月动态xM，tea仅reader暂留旧shared人口聚合（含传统zone）以控制变量；阈20、概率/+28/ownership原通道不变，source热度只门控，不按热度缩剂量。reverse真实热source集合与coldtarget分开。**TODO茶传统商人来源统一到新市场状态语义**，不擅加floor/custom进N/新习俗通道。shared仍用于其他机制/K，K的人口聚合市场指标不等于动态xM。

## 实测结论与未解问题

相对正确790b：M20市场coffee93→100、tea74→78、tobacco99→102，新增7/4/3、旧M20无丢失；共同x<6停滞月52007→39271/29410→25743/18931→16215。非负观察N10→M20中位242→210/173.5→151.5/139→127月，分母与缺失/负lag/删失全部保留。

M20后120月实际N上升coffee83/93→94/100、tobacco74/99→80/102；tea49/74→48/78，不能称三者地点响应都增强。m10 first20=1572-01（父1581-11），N10锚差339→287月、峰N仍152。Balkan1565-07先达50%、峰88.10%@1574-01，仍早于m10自身M20，不能单归其自激。

London/Lisbon/Venice暖覆盖峰99.17%/54.43%/92.52%，但首负后120月仍hot119/119、23/34、90/90，退出中位406/265/393月，退潮仍慢；有再热。历史strict4→3（coffee_1稍过早）、累计2tol12→10，negative仍EastAsia coffee/Anatolia tea/France tea，K1/K2/K5仍失败。[74方法](74_Market_Natural_Cooling050.md)/[75结果](75_Market_Cooling050_Results.md)与完整50表为准，不据总分/激发数自动采用新最佳。

## 入口和恢复边界

`current_working_baseline.json/current_working_config.json`已原字节备份到working_baseline_archive/20261115_pre_retention，然后明确更新为latest。裸--current也实跑2月，确认latest自有graph/R/world/af416，22市场字段前缀相等。旧epsilon_screen会静默误用新配置，现显式退役，原源码/config留档。

下列命令**仅在后续明确需要检查时执行**；新session第一轮只读确认，不自动跑：

```powershell
Set-Location -LiteralPath 'C:/Users/Hades/.codex/worktrees/obsession/eu5-modding-project'
$env:PYTHONUTF8='1'; $env:PYTHONDONTWRITEBYTECODE='1'
$env:EU5_PYTHON='C:/Users/Hades/anaconda3/envs/eu5/python.exe'
# 最新版独立读取自己的保存输入，目录须全新；2月不是历史验收
& $env:EU5_PYTHON -m tools.obsession_sim.epsilon_experiment --reproduce-run tmp/obsession_market_cooling050_full_20261115 --months 2 --out tmp/new_session_latest_probe
# 当前维护门禁19项；历史原19源码hash另存，不冒充新文件hash相同
$taskTemp=Join-Path $env:TEMP ('obsession-handoff-'+[Guid]::NewGuid().ToString('N'))
& $env:EU5_PYTHON -m pytest tools/obsession_sim/test_market_cooling.py tools/obsession_sim/test_cooling_export.py -q -p no:cacheprovider --basetemp $taskTemp
```

最新可独立reproduce，不需已删790b数组。best精确运行必须恢复8c原始源码/观察器字节及其自有输入，并准备共享base；当前af416直接跑best会按runtime拒绝，这是正确边界。需要时在明确授权的隔离恢复目录做，不自动checkout7bee或改本工作树。Git tag是代码/静态播放checkpoint，本地完整best raw/source也保留；原52依赖创建清单不篡改，当前映射在 `cleanup_20261115/checkpoint_retention_update.json`。旧H=.7等完整对照raw不再承诺可复现，Git可恢复的原播放另列。

`tools/obsession_sim/retained_history.py`始终优先SHA核验的薄fixture，不借旧tmp残留让测试假绿。236件历史身份/旧函数/观察器/小验证保留原字节；failed-export旧graph/R经SHA相等复用latest输入。原14份改造前测试源码另档；维护后测试SHA/loader SHA与旧科学19收据明确区分。共享pytest Temp可能有Windows ACL问题，示例使用全新unique basetemp；权限边界内必要测试需正常提权，不复用他人旧Temp。旧candidate/publisher/历史研究CLI依赖的全raw已退役，不把薄档冒充完整run，当前只推荐上面独立入口。

## 清理状态与下一步

按plan5c0a…46literal与补充d375d…15literal，两批61目标删除2197.04MiB、失败0，保留两完整run82件原字节、236件43.97MiB薄档与17张报告小图；不递归 `.eu5-base`/两个tmp junction、不改共享base/其他worktree/Git历史，不自动commit。六个相关小历史baseline约0.98MiB保留为源码/config/小知识证据，不称无关；15个短名pytest旧临时输出单独经审计放行后已删734.20MiB；131份小收据去重为71 blobs、1,598,181B原字节保留，未保重复大source/输入raw。无关GUI/游戏存档tmp均不动。

已过：原科学19、维护19（删除后独立复核）、latest真实2月重现/裸--current两入口、22字段前缀逐值相同、82/236及71收据blob保留SHA、61目标均已缺失、当前与best18HTTP及导航、双根知识5项。图/完整表曾实际查看；app打开queued未确认可见播放，无桌面操作。首轮只核上述状态并告知已接手，等待用户新指令。后续待办：茶merchant来源语义、退潮慢/再热与tea实际N响应、历史时序/三negative/K失败；不自行扫参/换阈值/做新完整世界。
