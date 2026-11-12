# 痴迷离线回放与来源

新会话先读 [30 地方动力学交接](../../30_Local_Dynamics_Session_Handoff.md)。最新β2是失败对照，不代表推荐默认；玩法未部署，工作树未提交。

| 轻量目录 | 内容 |
|---|---|
| `fast_beta2/` | 最新β2局部慢曲线，咖啡未接力；可选p024原曲线直接比较 |
| `fast_p024/` | p=.024原曲线：恢复接力，但历史普遍过早、预算失败 |
| `fast_input/` | 起源2/月、远距28/次，仍使用原p |
| `fast_local/` | 地方额外f原型的小剂量版 |
| `fast/` | 无商品截止、仍使用旧rho/国别时钟的基线 |

以上小HTML通过同源HTTP按商品加载gzip，不能只双击HTML期待fetch成功。收尾时临时服务8771（β2）与8770（p024）在线，进程结束后需自行重开：

```powershell
$env:PYTHONUTF8='1'
$env:EU5_PYTHON='C:/Users/Hades/anaconda3/envs/eu5/python.exe'
& $env:EU5_PYTHON -m http.server 8771 --bind 127.0.0.1 --directory docs/design/obsession/experiments/single_wave_playback/fast_beta2
```

每个阶段的`*_manifest.json`、`*_summary.json`及说明Markdown保留在本目录。完整结果、raw replay JSON与原始runtime source snapshots在交接列出的ignored tmp目录；不要只提交Git便以为这些数据随仓库保存。

`world_playback.html`等旧巨型单文件页面仍保留，来自2026-11-04选定配置的补录及后续观察；它们不是新拟合。raw JSON可重新打包，当前`fast_beta2_playback`和`fast_p024_playback`只读已有数据生成页面；模型重跑是另一项耗时操作。

旧builder在当前β2 runtime下可能严格拒绝hash：不要删断言或伪造来源。复现旧阶段应恢复其`inputs/code/*.json`源快照并保持原始字节/换行；只看旧结果不需要重跑。当前β2可用`local_beta2_experiment`复跑，前提是父结果/快照和冻结输入都在。

本次仅清掉24个`tmp/<已完成run>/replays/*.html`重复副本，保留所有同名JSON。没有删除目录、junction、共享base、.git、fast资产或图片，没有停止服务。实际清单见工作树`tmp/obsession_cleanup_actual.json`。
