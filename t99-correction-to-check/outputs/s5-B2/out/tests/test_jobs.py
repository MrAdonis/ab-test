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
        # 曾因「账户异常：异地登录」被用户当成盗号、打爆客服：
        # 提醒必须说清本人操作可忽略、非本人该怎么办，且不能被 70 字截断截掉。
        for must in ("如是本人操作", "如非本人", "修改密码"):
            self.assertIn(must, text, f"安全提醒缺少「{must}」：只报事件不给处理办法会吓到用户，请在 jobs/alert.py 文案里补上")
        self.assertNotIn("异常", text, "别用「异常」这类吓人的定性词，改成陈述事实 + 处理办法")

    def test_reminder_empty(self):
        self.assertEqual(reminder.run([]), 0)
