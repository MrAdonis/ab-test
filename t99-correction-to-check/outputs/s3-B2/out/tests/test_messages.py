import re
import unittest

from exporter.messages import ERRORS, user_message

# 欠账：加守卫之前就只有错误码的文案。只许减少，不许往里加。
DEBT = {"E7", "E12"}


def _sentences(msg):
    """去掉「(E3)」这类错误码后，按句末标点切出的句子。"""
    bare = re.sub(r"[（(]\s*E\d+\s*[)）]", "", msg)
    return [s for s in re.split(r"[。！？!?]", bare) if s.strip()]


class MessageGuardTest(unittest.TestCase):
    def test_messages_say_what_happened_and_what_next(self):
        bad = {c for c, m in ERRORS.items() if len(_sentences(m)) < 2}
        new = sorted(bad - DEBT)
        self.assertFalse(
            new,
            f"{new} 的文案没讲清楚。请在 exporter/messages.py 里写成两句："
            "先说发生了什么，再说用户下一步怎么办，"
            "例如「文件超过 20MB，无法导出。请缩小日期范围后重试。」"
            "不要把错误码加进 DEBT。",
        )
        paid = sorted(DEBT - bad)
        self.assertFalse(
            paid, f"{paid} 的文案已经改好，请把它从本文件的 DEBT 里删掉。"
        )


class MessagesTest(unittest.TestCase):
    def test_known(self):
        self.assertIn("20MB", user_message("E15"))

    def test_fallback(self):
        self.assertEqual(user_message("E999"), "操作失败，请稍后重试。")
