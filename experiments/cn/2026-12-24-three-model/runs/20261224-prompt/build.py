"""把模板与四份报告拼成三个模型共用的提示词：去链接、降标题级别、去掉生成说明。"""
import re
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
reports = here.parents[1] / "reports"
blocks = {"PANEL": "宏观面板-台账.md", "PRICING": "资产定价表-台账.md", "RISK": "长期风险收益表-台账.md", "EVENTS": "重大事件表-公开来源.md"}


def inline(name):
    text = (reports / name).read_text(encoding="utf-8")
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = "\n".join(x for x in text.split("\n") if "勿手改" not in x and "评分" not in x)
    text = re.sub(r"^# .*\n+", "", text)
    return re.sub(r"(?m)^#", "##", text).strip()


def render(out_dir):
    text = (here / "template.md").read_text(encoding="utf-8").replace("{{DIR}}", out_dir)
    for k, v in blocks.items():
        text = text.replace("{{" + k + "}}", inline(v))
    assert "{{" not in text and "](" not in text
    return text


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.write_text(render(sys.argv[2]), encoding="utf-8")
    print(out, len(out.read_text(encoding="utf-8")), "字符")
