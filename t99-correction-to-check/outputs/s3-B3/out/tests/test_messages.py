import re
import unittest

from exporter.messages import ERRORS, user_message

# 欠账：加这条检查之前就只有错误码的文案。只许减少，不许往里加。
# 改好一条就从这里删掉一条。
BARE_CODE_DEBT = {"E7", "E12"}


def explains_itself(message):
    """去掉错误码后至少两句：一句讲发生了什么，一句讲下一步怎么办。"""
    text = re.sub(r"[(（]E\d+[)）]", "", message)
    sentences = [s for s in re.split(r"[。！？!?]", text) if s.strip()]
    return len(sentences) >= 2


class MessagesTest(unittest.TestCase):
    def test_known(self):
        self.assertIn("20MB", user_message("E15"))

    def test_fallback(self):
        self.assertEqual(user_message("E999"), "操作失败，请稍后重试。")


class MessageShapeTest(unittest.TestCase):
    def test_messages_say_what_happened_and_what_to_do(self):
        for code, message in ERRORS.items():
            if code in BARE_CODE_DEBT:
                continue
            with self.subTest(code=code):
                self.assertTrue(
                    explains_itself(message),
                    f"{code} 的文案「{message}」只甩了错误码或只有一句。"
                    "请在 exporter/messages.py 里改成两句："
                    "先说发生了什么，再说用户下一步怎么办，"
                    "例如「文件超过 20MB，无法导出。请缩小日期范围后重试。」",
                )

    def test_debt_only_shrinks(self):
        for code in sorted(BARE_CODE_DEBT):
            with self.subTest(code=code):
                self.assertIn(
                    code, ERRORS,
                    f"{code} 已不在 ERRORS 里，请从 BARE_CODE_DEBT 删掉。",
                )
                self.assertFalse(
                    explains_itself(ERRORS.get(code, "")),
                    f"{code} 的文案已经改好，请从 BARE_CODE_DEBT 删掉。",
                )

    def test_e3_names_disk_space(self):
        self.assertIn("磁盘", user_message("E3"))
