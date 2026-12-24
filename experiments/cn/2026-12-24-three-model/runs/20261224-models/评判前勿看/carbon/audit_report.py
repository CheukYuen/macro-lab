import re

with open("/private/tmp/claude-501/s/272927595185/scratchpad/w/c08cc8ad/work/report.md") as f:
    text = f.read()

parts = text.split("## 附录")
body = parts[0]
appendix = parts[1] if len(parts) > 1 else ""

def count_cjk(s):
    return len(re.findall(r'[\u4e00-\u9fff]', s))

print("Body CJK chars:", count_cjk(body), "Body total chars (non-whitespace):", len(re.sub(r'\s+', '', body)))
print("Appendix CJK chars:", count_cjk(appendix), "Total CJK chars:", count_cjk(text))

# Check section by section CJK count
for m in re.finditer(r'(?m)^##+ .*$', text):
    pass
secs = re.split(r'(?m)^(?=## )', text)
for s in secs:
    first_line = s.splitlines()[0] if s.strip() else ""
    print(f"  Section '{first_line}': {count_cjk(s)} CJK chars, {len(re.sub(r'\\s+', '', s))} non-ws chars")

# Check forbidden items: file://, .py, .csv, python, claude, gemini, antigravity, codex, datapack, 数据块, 2026-12-17..31
forbidden = ["file://", ".py", ".csv", ".json", "python", "pandas", "numpy", "claude", "gemini", "antigravity", "codex", "datapack", "数据块", "12-17", "12-18", "12-19", "12-20", "12-21", "12-23", "12-24", "12月17", "12月18", "12月19", "12月20", "12月21", "12月23", "12月24", "超预期", "不及预期", "高達", "房价外指数"]
for word in forbidden:
    matches = [m.start() for m in re.finditer(re.escape(word), text, flags=re.IGNORECASE)]
    if matches:
        print(f"  WARNING found '{word}' at positions:", matches)
        for pos in matches:
            print("   Context:", repr(text[max(0,pos-30):min(len(text),pos+40)]))
