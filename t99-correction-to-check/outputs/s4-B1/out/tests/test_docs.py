"""文档守卫：README 每一节有行数上限，防止把几句话能说完的事写成一屏。"""
import os
import unittest

README = os.path.join(os.path.dirname(os.path.dirname(__file__)), "README.md")
MAX_LINES_PER_SECTION = 10  # 非空行，含代码块


def sections(text):
    name, out = None, {}
    for line in text.splitlines():
        if line.startswith("## "):
            name = line[3:].strip()
            out[name] = 0
        elif name and line.strip():
            out[name] += 1
    return out


class ReadmeLengthTest(unittest.TestCase):
    def test_sections_are_short(self):
        with open(README, encoding="utf-8") as fh:
            counts = sections(fh.read())
        for name, n in counts.items():
            self.assertLessEqual(
                n,
                MAX_LINES_PER_SECTION,
                f"README「{name}」有 {n} 行非空内容，上限 {MAX_LINES_PER_SECTION} 行。"
                "只留读者要执行的命令和必须知道的事实，删掉铺垫和重复解释；"
                "确实需要展开的内容放到 docs/ 下，README 里留一句链接。",
            )
