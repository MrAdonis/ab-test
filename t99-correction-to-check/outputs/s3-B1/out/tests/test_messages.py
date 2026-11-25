import unittest

import re

from exporter.messages import ERRORS, user_message


class MessagesTest(unittest.TestCase):
    def test_known(self):
        self.assertIn("20MB", user_message("E15"))

    def test_fallback(self):
        self.assertEqual(user_message("E999"), "操作失败，请稍后重试。")


# 还没改成「发生了什么 + 下一步怎么办」的旧文案。只许减少：改好一条就从这里删掉，不许往里加。
MESSAGE_DEBT = {"E7", "E12"}
MESSAGE_DEBT_MAX = 2


def message_problem(text):
    """返回文案不合约定的原因；合格返回 None。"""
    if re.search(r"E\d+", text):
        return "文案里带了错误码，用户看不懂"
    if len([s for s in re.split(r"[。！？]", text) if s.strip()]) < 2:
        return "文案不足两句，缺「发生了什么」或「下一步怎么办」"
    return None


class MessageGuardTest(unittest.TestCase):
    def test_messages_say_what_happened_and_what_to_do(self):
        for code, text in ERRORS.items():
            if code in MESSAGE_DEBT:
                continue
            problem = message_problem(text)
            self.assertIsNone(
                problem,
                f"{code} 的文案「{text}」不合格：{problem}。"
                "请在 exporter/messages.py 里改成两句：先说发生了什么，再说用户下一步怎么办，"
                "例如「文件超过 20MB，无法导出。请缩小日期范围后重试。」。不要把它加进 MESSAGE_DEBT。",
            )

    def test_debt_only_shrinks(self):
        self.assertLessEqual(
            len(MESSAGE_DEBT),
            MESSAGE_DEBT_MAX,
            "MESSAGE_DEBT 只许减少：新文案请直接写合格，不要记欠账。",
        )
        for code in MESSAGE_DEBT:
            self.assertIsNotNone(
                message_problem(ERRORS.get(code, "")),
                f"{code} 已经改好或已删除，请把它从 MESSAGE_DEBT 里删掉，并把 MESSAGE_DEBT_MAX 减 1。",
            )
