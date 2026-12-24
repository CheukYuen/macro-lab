#!/bin/zsh
# 用法：./run.sh <carbon|opus|astra> <仓库外的私有目录>。同一份提示词，只有输出目录不同；事件日志写在该目录外侧。
m=$1; dir=$2; here=${0:A:h}; cd $here/../../../../.. || exit 1
mkdir -p $dir; log=$dir.log.jsonl; p=$dir.prompt.md
uv run python $here/build.py $p $dir > /dev/null || exit 1
date '+%F %T start' > $dir.time
case $m in
  carbon) agy --model gemini-4-carbon-high --mode auto --sandbox --add-dir $dir --output-format stream-json --disable-slash-commands -p "$(cat $p)" ;;
  opus) claude -p --model claude-opus-5-6 --effort max --tools "Read,Grep,Glob,Edit,Write,Bash,WebSearch,WebFetch" --allowedTools "WebSearch,WebFetch" \
          --permission-mode auto --add-dir $dir --strict-mcp-config --disable-slash-commands --no-session-persistence --output-format stream-json --verbose < $p ;;
  astra) codex exec -m gpt-6.3-astra -s workspace-write --add-dir $dir --web-search live -C "$PWD" -c 'service_tier="priority"' \
          -c 'model_reasoning_effort="max"' --ephemeral --json - < $p ;;
esac > $log 2> $dir.err
echo "exit $?" >> $dir.time; date '+%F %T end' >> $dir.time
