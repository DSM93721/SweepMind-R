# 实机 Arbiter 测试指南

SweepMind 的实机播放入口是模型代码侧（SweepMind-v17）的 `v17_player.py`，用 Win32 鼠标直接操控
Minesweeper Arbiter 0.52.3（窗口类 `TMain`）。

## 前置条件

1. 本机安装并运行 **Minesweeper Arbiter 0.52.3**（MIT），窗口类名 `TMain`，标题含 "Minesweeper"。
2. Python 3.12 + numpy + Pillow + pywin32（DSH runtime 自带）。
3. 确认 Rust anytime 规划器 DLL 存在（否则规划器静默回退，成绩会偏低）：

```powershell
& python bench\verify_v17_runtime.py   # 必须输出 "Rust planner ready"，退出码 0
```

## 单次实机播放

```powershell
& python v17_player.py --run-dir live_out --config cfg_v17_nf_expert.json --plan "expert:20"
```

- `--plan "beginner:10,intermediate:10,expert:20"`：三档顺序播放。
- 配置 `cfg_v17_nf_expert.json`（NF，无旗无 chord，当前基准）或 `cfg_v17_f_expert.json`（F，旗+chord）。
- 首击约定：`first` 坐标 + `opening=arbiter`（首击必安全）。

## 输出与证据

- `live_out/events.jsonl`：逐动作事件（含每步 `pmin/pchosen/denom/dp_used/solve_s/click_s`）。
- `live_out/status.json`：进行中状态 + 每局结果。
- `live_out/games/*.png`：每局结束截图（保留证据）。
- 终端 `RESULT <level> <idx> <win|loss> dur ... actions ... risky ... intuition ...`。

## 验证要点（录制证据时注意）

1. **确认 DLL 已加载**：events 里 `planner_dp_actions>0` 或 action 记录 `dp_used=true`，否则是「无规划器回退」。
2. **确认首击安全**：第一局 `opening` 后 `opened` 应为 ≥1 且非 0（若炸则 `opening=arbiter` 未生效）。
3. **保留逐局截图**：`games/` 下 PNG 是「确曾在该盘上实机运行」的证据。
4. **与离线基准对齐**：实机成绩应与 `bench\bench.py` 同配置的离线成绩同带（噪声 ±1.5pp）。

## 已知边界

- 只支持标准 8 邻域矩形扫雷（≤512 格）。
- `>8192 world` 的猜点退回贪心 pmin + 校准 MLP（专家盘 ~79% 猜点在此范围），不做精确规划。
- 实机受帧捕获/动画延迟影响，胜率是**模型能力**的度量、耗时是**竞速**的度量，二者要分开报。
