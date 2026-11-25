import unittest

from jobs import alert, digest, reminder
from notify import providers


class JobsTest(unittest.TestCase):
    def setUp(self):
        providers.OUTBOX.clear()

    def test_digest(self):
        self.assertEqual(digest.run([1, 2, 3], "本周摘要"), 3)

    def test_alert(self):
        self.assertTrue(alert.run(7, "异地登录"))
        channel, _, text = providers.OUTBOX[-1]
        self.assertEqual(channel, "sms")
        self.assertIn("异地登录", text)
        # 文案要让用户知道本人操作可以忽略、非本人该怎么办，且不能被 70 字截断截掉。
        self.assertIn("如是本人操作，无需处理", text)
        self.assertTrue(text.endswith("建议尽快修改密码。"), text)

    def test_reminder_empty(self):
        self.assertEqual(reminder.run([]), 0)
