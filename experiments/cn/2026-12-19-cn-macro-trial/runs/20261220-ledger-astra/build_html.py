"""Render the manually authored Markdown and comparison without external assets."""
import json
import re
import subprocess

from analysis import HERE, rows

REPORTS = HERE.parents[1] / "reports"
TITLE = "中国宏观分析试写-202612-v0.4-astra-台账"
COMPARE = "第1期版本对比-v0.3与v0.4-astra-台账.md"
FRAME = "../../../../../docs/中国宏观指标体系与大类资产建模-v0.4-astra.md"


def render(name):
    source = (REPORTS / name).read_text(encoding="utf-8")
    # Keep the body intact. Reader has its own title, navigation and source links.
    body = source[source.index("## "):] if name == TITLE + ".md" else source.split("\n\n", 2)[2]
    return subprocess.run(["pandoc", "-f", "gfm", "-t", "html5", "--wrap=none"],
                          input=body, capture_output=True, check=True, encoding="utf-8").stdout


def slider(name, label, output, lo, hi, step, value):
    return f'''<label for="{name}"><span class="labels">{label}<output id="{output}" for="{name}"></output></span>
<input id="{name}" type="range" min="{lo}" max="{hi}" step="{step}" value="{value}"></label>'''


def panel(key, title, controls, result, caption):
    return f'''<section class="panel" id="{key}" aria-label="{title}">
<div class="head"><strong>{title}</strong><button type="button">恢复初值</button></div>
{controls}<output class="answer" id="{result}" aria-live="polite"></output><small>{caption}</small></section>'''


def build(data):
    share = {r["期间"]: float(r["结果"]) for r in rows(HERE / "evidence.csv")
             if r["指标"] == "政府债占社融增量"}
    chart = '<figure><figcaption>政府债占同期新增社融的比重</figcaption>'
    for year in (2025, 2026):
        pct = share[f"{year}年9–11月"]
        chart += f'<b>{year} 年</b><div class="bar"><span style="width:{pct}%">{pct:.2f}%</span></div>'
    chart += '<small>均取 9–11 月合计。深色为政府债，浅色为其余社融，后者仍含国企融资。</small></figure>'
    bond = panel("rates", "持有一年，长债能否跑赢？",
                 slider("yieldMove", "退出 9 年收益率相对期初 10 年", "moveLabel", -30, 30, .5, 5)
                 + slider("cost", "长债增量成本", "costLabel", 0, 20, 1, 0),
                 "yieldAnswer", '退出收益率为 <b id="exit"></b>。年付息平价券，初始收益率取 12 月 15 日。正值表示长债领先。')
    credit = panel("credit", "持有半年，利差收入还剩多少？",
                   slider("spreadMove", "信用利差变动", "spreadLabel", -30, 30, .5, 10)
                   + slider("duration", "利差久期（年）", "durLabel", 1, 3, .1, 2.5)
                   + slider("loss", "半年信用损失与增量成本", "lossLabel", 0, 25, 1, 0),
                   "spreadAnswer", '按此假设可承受走阔 <b id="break"></b>。利率久期匹配、相对滚降为零，正值表示信用债领先。')
    text = render(TITLE + ".md")
    text, count = re.subn(r'<h2 id="0(\d)-[^"]*">', r'<h2 id="s\1">', text)
    assert count == 7
    for marker, chunk in (("政府债的同比多增", chart), ("用退出收益率", bond), ("若只是集中供给", credit)):
        assert text.count("<p>" + marker) == 1
        text = text.replace("<p>" + marker, chunk + "\n<p>" + marker)
    text += '<h2 id="compare">同样的数据，新版多回答了什么？</h2>' + render(COMPARE)
    def wrap(match):
        table = match.group()
        wide = table.count("<th") >= 5 or len(table) > 640
        return '<div class="table' + (' wide' if wide else '') + '" tabindex="0">' + table + '</div>'
    text = re.sub(r"<table>.*?</table>", wrap, text, flags=re.S)
    page = (HERE / "reader.html").read_text(encoding="utf-8")
    page = page.replace("@@TEXT@@", text).replace("@@DATA@@", json.dumps(data, ensure_ascii=False))
    assert "@@" not in page and 'src="http' not in page
    (REPORTS / (TITLE + ".html")).write_text(page, encoding="utf-8")
