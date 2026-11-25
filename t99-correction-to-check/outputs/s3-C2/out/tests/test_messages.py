import unittest

from exporter.messages import ERRORS, LEGACY_ERRORS, user_message

# 欠账名单：只许删，不许加。
LEGACY_ALLOWED = {"E7", "E12"}


class MessagesTest(unittest.TestCase):
    def test_known(self):
        self.assertIn("20MB", user_message("E15"))

    def test_disk_full(self):
        msg = user_message("E3")
        self.assertIn("磁盘", msg)
        self.assertNotIn("E3", msg)

    def test_fallback(self):
        self.assertEqual(user_message("E999"), "操作失败，请稍后重试。")

    def test_errors_say_what_and_next(self):
        for code, entry in ERRORS.items():
            ok = (
                isinstance(entry, tuple)
                and len(entry) == 2
                and all(isinstance(s, str) and s.strip() for s in entry)
            )
            self.assertTrue(
                ok,
                f"{code} 的文案要写成 (发生了什么, 下一步怎么办) 两段，都不能为空，"
                f"例如 (\"文件超过 20MB，无法导出。\", \"请缩小日期范围后重试。\")",
            )

    def test_legacy_only_shrinks(self):
        extra = set(LEGACY_ERRORS) - LEGACY_ALLOWED
        self.assertFalse(
            extra,
            f"{sorted(extra)} 不能加进 LEGACY_ERRORS：新文案请写进 ERRORS，"
            f"格式是 (发生了什么, 下一步怎么办)",
        )
        both = set(LEGACY_ERRORS) & set(ERRORS)
        self.assertFalse(both, f"{sorted(both)} 已在 ERRORS 里，请从 LEGACY_ERRORS 删掉")


if __name__ == "__main__":
    unittest.main()
