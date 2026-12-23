# Claude / Gemini 调用 Codex（Astra）

商业文本、代码开发和金融分析共用同一命令。在目标工作目录运行，将任务、材料或文件路径及输出要求写入标准输入。

```bash
codex exec -m gpt-6.3-astra -s read-only -C "$PWD" \
  -c 'service_tier="priority"' -c 'model_reasoning_effort="high"' \
  --ephemeral - <<'TASK'
在这里填写任务、输入和输出要求。
TASK
```

- 推理档位默认 `high`，简单任务用 `medium`，深度研究和交叉评审用 `max`。
- `service_tier="priority"` 请求 Fast 加速。仅凭调用成功或耗时无法确认实际档位。
- 默认只读。需要修改文件时，将 `read-only` 改为 `workspace-write`，并写明允许修改的文件。
- 在可信的非 Git 目录运行时，加 `--skip-git-repo-check`。
- 从标准输出读取回复。需要保存时，在末尾的 `-` 前加 `-o "result.md"`。退出码非零表示调用失败。
