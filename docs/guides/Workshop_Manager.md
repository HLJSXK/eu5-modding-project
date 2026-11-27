# SOL Workshop 全功能管理入口 (`scripts/workshop_manager.py`)

完整引擎、Steamworks 字节限制及保密机制说明见[共享指南](../../.eu5-base/docs/guides/Workshop_Manager.md)。本工作区通过 `scripts/workshop_manager.py` 读取 [workshop-targets.json](../../workshop-targets.json) 与 `.workshop/<target>.json`，为 `sol`、`sol-standalone`、`sol-pp`、`sol-mnt`、`sol-jtg` 全部 `5` 个发布目标提供一键管理。

## 目标与对应描述文件

[workshop-targets.json](../../workshop-targets.json) 已将 5 个目标及其 `english` / `schinese` 描述文件、`metadata.json`、`thumbnail.png` 关联起来：

- 默认目标：`sol`（不传 `--target` 时默认使用）
- 全部目标：`sol`、`sol-standalone`、`sol-pp`、`sol-mnt`、`sol-jtg`

## 常用工作流示例

```powershell
$env:EU5_PYTHON = 'C:\Users\Hades\anaconda3\envs\eu5\python.exe'
$env:PYTHONUTF8 = '1'

# 1. 批量查看全部 5 个 SOL 目标的线上状态与中英字节数
& $env:EU5_PYTHON scripts/workshop_manager.py status --all-targets

# 2. 批量离线检查全部 5 个目标的描述（<= 7999 字节）、BBCode、标签与封面
& $env:EU5_PYTHON scripts/workshop_manager.py validate --all-targets

# 3. 对比指定子模组（或默认 sol）本地 docs/ 与线上 Steam 的差异
& $env:EU5_PYTHON scripts/workshop_manager.py diff --target sol-pp

# 4. 仅同步描述（不动 Mod 文件、不动标签与封面）：预览 -> --check -> --apply
& $env:EU5_PYTHON scripts/workshop_manager.py sync-desc --target sol --lang zh
& $env:EU5_PYTHON scripts/workshop_manager.py sync-desc --target sol --lang zh --check
& $env:EU5_PYTHON scripts/workshop_manager.py sync-desc --target sol --lang zh --apply

# 5. 仅同步标签（等价于 update_workshop_tags.py）
& $env:EU5_PYTHON scripts/workshop_manager.py sync-tags --target sol --check

# 6. 从线上同步最新 BBCode 回到本地映射的 docs/workshop_description*.txt（或导出到临时目录）
& $env:EU5_PYTHON scripts/workshop_manager.py pull --target sol --out-dir tmp/workshop_pull
& $env:EU5_PYTHON scripts/workshop_manager.py pull --target sol --sync-docs

# 7. 运行离线回归测试（共享套件 + SOL 封装测试，不连接真实 Steam）
& $env:EU5_PYTHON scripts/test_workshop_manager.py
```

## 注意事项

- `--apply` 更新操作**必须**在普通 PowerShell 中运行，且本机 Steam 需已登录对应条目的作者账号；同时禁止在 `--apply` 上使用 `--all-targets`，防止误批量改写线上条目。
- 中文字段读写依赖本地用户环境变量 `STEAM_WEB_API_KEY`，严禁任何命令读取、打印或写入密钥明文（详见 [保密风险卡](../../.eu5-base/docs/knowledge/risk_cards/secrets_and_workshop_api.md)）。
- 完整模组内容构建与发布仍由 `build.bat` 与 `workshop.ps1` 负责，两者继续共享 [workshop-targets.json](../../workshop-targets.json) 与 `.workshop/*.json`。
