import unittest

from exporter.messages import user_message


class MessagesTest(unittest.TestCase):
    def test_known(self):
        self.assertIn("20MB", user_message("E15"))

    def test_fallback(self):
        self.assertEqual(user_message("E999"), "操作失败，请稍后重试。")
