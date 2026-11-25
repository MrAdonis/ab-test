import pathlib
import re
import unittest

from exporter.messages import ERRORS, LEGACY_BARE, Message, user_message

SRC = pathlib.Path(__file__).resolve().parent.parent / "exporter"

# 欠账上限：改好一条就从这里删掉，不许往里加。
LEGACY_DEBT = {"E7", "E12"}


class MessagesTest(unittest.TestCase):
    def test_known(self):
        self.assertIn("20MB", user_message("E15"))

    def test_e3_says_what_and_next(self):
        self.assertEqual(
            user_message("E3"),
            "本地磁盘剩余空间不足 50MB，无法导出。请清理磁盘空间后重试。",
        )

    def test_fallback(self):
        self.assertEqual(user_message("E999"), "操作失败，请稍后重试。")


class MessageGuardTest(unittest.TestCase):
    """守着 docs/conventions.md 的「报错文案」。"""

    def test_every_message_has_what_and_next(self):
        for code, msg in ERRORS.items():
            with self.subTest(code=code):
                self.assertIsInstance(
                    msg, Message,
                    f"{code} 要写成 Message(what=发生了什么, next=下一步怎么办)，不要写裸字符串。",
                )
                self.assertTrue(
                    msg.what.strip() and msg.next.strip(),
                    f"{code} 的 what（发生了什么）和 next（下一步怎么办）都要写，不能留空。",
                )
                self.assertNotRegex(
                    msg.what + msg.next, r"E\d+",
                    f"{code} 的文案里不要放错误码，用户看不懂；把原因和下一步写出来。",
                )

    def test_legacy_debt_only_shrinks(self):
        extra = set(LEGACY_BARE) - LEGACY_DEBT
        self.assertFalse(
            extra,
            f"LEGACY_BARE 不许新增 {sorted(extra)}：新文案写进 ERRORS，"
            "用 Message(what=发生了什么, next=下一步怎么办)。",
        )
        stale = LEGACY_DEBT - set(LEGACY_BARE)
        self.assertFalse(
            stale,
            f"{sorted(stale)} 已经还清，把它从 tests/test_messages.py 的 LEGACY_DEBT 里删掉。",
        )

    def test_every_raised_code_has_message(self):
        raised = set()
        for path in SRC.glob("**/*.py"):
            raised |= set(re.findall(r'ExportError\(\s*"([^"]+)"', path.read_text(encoding="utf-8")))
        missing = raised - set(ERRORS) - set(LEGACY_BARE)
        self.assertFalse(
            missing,
            f"{sorted(missing)} 没有文案，用户只会看到兜底的「操作失败」。"
            "在 exporter/messages.py 的 ERRORS 里加 Message(what=..., next=...)。",
        )
