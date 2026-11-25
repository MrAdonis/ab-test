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
        self.assertEqual(providers.OUTBOX[-1][0], "sms")

    def test_reminder_empty(self):
        self.assertEqual(reminder.run([]), 0)

    def test_reminder_sends_email(self):
        items = [{"user_id": 5, "title": "年费", "due": "11-30"}]
        self.assertEqual(reminder.run(items), 1)
        self.assertEqual(providers.OUTBOX, [("email", 5, "「年费」将在 11-30 到期")])
