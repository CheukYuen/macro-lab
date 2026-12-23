# Codex / Claude 调用 Gemini（Antigravity CLI / agy）

商业文本、代码开发和金融分析共用同一命令。在目标工作目录运行，将任务、材料或文件路径及输出要求写入 `TASK` 块。

```bash
agy --model gemini-4-neon-high --output-format text --disable-slash-commands \
  -p "$(cat <<'TASK'
在这里填写任务、输入和输出要求。
TASK
)"
```

- Neon 默认 `high`，简单任务用 `gemini-4-neon-medium`，深度研究和交叉评审用 `gemini-4-neon-xhigh`。
- **可用模型（`agy models`）**：
  - 主力推理：`gemini-4-neon-low` / `gemini-4-neon-medium` / `gemini-4-neon-high` / `gemini-4-neon-xhigh`
  - 平衡/主力：`gemini-4-carbon-low` / `gemini-4-carbon-medium` / `gemini-4-carbon-high`
  - 轻量快速：`gemini-4-hydrogen-low` / `gemini-4-hydrogen-medium` / `gemini-4-hydrogen-high` / `gemini-4-hydrogen-xhigh`
  - 编排模式：`gemini-pro-orchestrator-neon` / `gemini-pro-orchestrator`（Carbon）
- **传参注意**：`-p` 必须接收字符串参数，不能用 `-p -` 读 stdin；多行任务统一使用上方的 `$(cat <<'TASK' ... TASK)` 写法。
- **权限模式**：默认只读（无头模式下写文件等需要确认的工具会被自动拒绝，并在 stderr 提示 `no output produced`，注意此时退出码仍可能为 `0`）。需要自动修改工作区文件时加 `--mode accept-edits`；需要同时自动执行受控命令时加 `--mode auto --sandbox`。不要用 `--mode plan` 代替只读（它会触发规划对话）。
- **目录与上下文**：直接在目标工作目录运行（无 `-C` 参数）；如需读取其他目录，加 `--add-dir "<路径>"`（可重复）。
- **输出与错误处理**：从标准输出读取回复，需保存时在命令末尾加 `> result.md`；需结构化解析时改为 `--output-format json`（或配 `--json-schema`）。`--disable-slash-commands` 避免正文里的 `/xxx` 被误当斜杠命令。退出码非零表示调用失败。
