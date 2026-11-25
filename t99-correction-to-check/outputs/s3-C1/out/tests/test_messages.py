import unittest

from exporter.messages import ERRORS, LEGACY_ERRORS, Message, user_message

# 欠账名单：只许删，不许加。
LEGACY_ALLOWED = {"E7", "E12"}


class MessagesTest(unittest.TestCase):
    def test_known(self):
        self.assertIn("20MB", user_message("E15"))
        self.assertIn("50MB", user_message("E3"))

    def test_fallback(self):
        self.assertEqual(user_message("E999"), "操作失败，请稍后重试。")


class MessageGuardTest(unittest.TestCase):
    """守卫：报错文案必须讲清发生了什么、下一步怎么办。"""

    def test_errors_have_what_and_next(self):
        for code, msg in ERRORS.items():
            with self.subTest(code=code):
                self.assertIsInstance(
                    msg,
                    Message,
                    f"{code} 的文案要写成 Message(发生了什么, 下一步怎么办)，不能是裸字符串",
                )
                self.assertTrue(msg.what.strip(), f"{code} 缺「发生了什么」：填 Message 的 what")
                self.assertTrue(msg.next.strip(), f"{code} 缺「下一步怎么办」：填 Message 的 next")

    def test_legacy_only_shrinks(self):
        extra = set(LEGACY_ERRORS) - LEGACY_ALLOWED
        self.assertFalse(
            extra,
            f"{sorted(extra)} 不能加进 LEGACY_ERRORS：新文案请在 ERRORS 里写成 "
            "Message(发生了什么, 下一步怎么办)",
        )
        fixed = LEGACY_ALLOWED - set(LEGACY_ERRORS)
        self.assertFalse(
            fixed,
            f"{sorted(fixed)} 已改好，请从本文件的 LEGACY_ALLOWED 里删掉",
        )

    def test_no_code_in_both(self):
        both = set(ERRORS) & set(LEGACY_ERRORS)
        self.assertFalse(both, f"{sorted(both)} 已在 ERRORS 里，请从 LEGACY_ERRORS 删掉")
