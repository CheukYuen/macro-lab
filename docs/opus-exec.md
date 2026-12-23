# Calling Claude (Opus) from Codex / Gemini

**Write prompts in English.** Leave Chinese source material untranslated. For Chinese output, say so in the prompt.

Run in the target directory and pass the task on stdin:

```bash
claude -p --model claude-opus-5-6 --effort high \
  --tools "Read,Grep,Glob" --permission-mode dontAsk \
  --strict-mcp-config --disable-slash-commands --no-session-persistence <<'TASK'
Write the task, inputs, and output requirements here.

Do not present an assumption or inference as fact: word it as uncertain, or leave it out.
TASK
```

- **Effort**: keep `high` for everyday work, use `medium` for simple tasks and `max` for deep research and cross-review.
- **Permissions**: read-only by default. Replace the `--tools` line as needed, and name the files Claude may change in the prompt:
  - Edit files: `--tools "Read,Grep,Glob,Edit,Write" --permission-mode acceptEdits`
  - Edit files and run commands: `--tools "Read,Grep,Glob,Edit,Write,Bash" --permission-mode auto`
- **Other directories**: add `--add-dir "<path>"`.
- **Output**: the reply goes to stdout, and a nonzero exit code means the call failed. Add `--output-format json` for usage, cost, and the actual model.
