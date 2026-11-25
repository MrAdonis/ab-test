"""守卫：README 每一节都要短。"""
import os
import re
import unittest

README = os.path.join(os.path.dirname(os.path.dirname(__file__)), "README.md")
MAX_CHARS = 300  # 每个「## 」小节的非空白字符上限


def sections(text):
    parts = re.split(r"^## +(.+)$", text, flags=re.M)
    return zip(parts[1::2], parts[2::2])


class ReadmeBrevityTest(unittest.TestCase):
    def test_sections_are_short(self):
        with open(README, encoding="utf-8") as fh:
            text = fh.read()
        for title, body in sections(text):
            size = len(re.sub(r"\s", "", body))
            self.assertLessEqual(
                size,
                MAX_CHARS,
                f"README「{title}」有 {size} 字，上限 {MAX_CHARS}。"
                "只留读者必须知道的事实和命令，删掉解释与客套；"
                "确实需要展开的细节放到 docs/ 下，README 里留一句链接。",
            )
