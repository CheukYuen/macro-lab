#!/bin/zsh
# 用法：./consult.sh <题目>   读 <题目>-prompt.md，并行问 codex 和 agy。日志在 out/，不入库。沿用 cn/2026-12-24-three-model 的写法。
d=${0:A:h}; t=$1; cd $d/../../../../.. || exit 1
codex exec -m gpt-6.3-astra -s read-only -C "$PWD" -c 'service_tier="priority"' -c "model_reasoning_effort=\"${2:-high}\"" \
  --ephemeral -o $d/$t-codex.md - < $d/$t-prompt.md > /dev/null 2> $d/out/$t-codex.err &
a=$!
agy --model gemini-4-neon-${3:-high} --output-format text --disable-slash-commands -p "$(cat $d/$t-prompt.md)" > $d/$t-agy.md 2> $d/out/$t-agy.err &
b=$!
wait $a; echo "$t codex exit $?"; wait $b; echo "$t agy exit $?"; wc -c $d/$t-{codex,agy}.md
