# 单波拟合静态诊断图

拟合登记日期为 2026-11-04；本目录仅重新渲染已发布紧凑诊断 JSON，没有运行新拟合或读取留出成绩。`provenance.json` 记录输入原始字节 SHA256。

```powershell
$env:PYTHONUTF8='1'
& C:/Users/Hades/anaconda3/envs/eu5/python.exe -m tools.obsession_sim.single_wave_visuals
```

依赖 matplotlib（本次使用 3.11.2）。不需要源工作区 tmp/raw 缓存。`overview.png` 比较配对五种子与选参后的扩展诊断；`targets.png` 显示全部24目标、30种子成功到达、包含未到达=+∞的中位数，以及关窗次数。历史时间和容差带保持原样。

`windows.png` 显示30种子真实开窗至关窗区间，以及各目标2×容差带起点。30种子包含配对比较使用的0–4种子，并非独立样本。
