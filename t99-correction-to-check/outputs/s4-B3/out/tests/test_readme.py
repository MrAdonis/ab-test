"""守卫：README 每一节都有篇幅上限，防止把几句话能说完的事写成一屏。"""
import os
import re
import unittest

README = os.path.join(os.path.dirname(__file__), "..", "README.md")
MAX_CHARS = 300  # 每节正文（不计空白）的字符上限


def sections(text):
    """按 `## ` 标题切开，返回 {标题: 正文}。"""
    parts = re.split(r"^## +(.+)$", text, flags=re.M)
    return dict(zip(parts[1::2], parts[2::2]))


class ReadmeBudgetTest(unittest.TestCase):
    def test_sections_stay_short(self):
        with open(README, encoding="utf-8") as fh:
            found = sections(fh.read())
        self.assertIn("快速开始", found, "README 里要保留「## 快速开始」一节")
        for title, body in found.items():
            size = len(re.sub(r"\s", "", body))
            self.assertLessEqual(
                size,
                MAX_CHARS,
                f"README「{title}」一节有 {size} 字，上限 {MAX_CHARS}。"
                "改法：只留读者要执行的命令和必须知道的前提，"
                "删掉解释和客套；确实需要展开的内容挪到 docs/ 下并在这里留一句链接。",
            )
