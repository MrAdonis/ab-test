import unittest

from notify import providers
from notify.send import CHANNELS, send


class SendTest(unittest.TestCase):
    def setUp(self):
        providers.OUTBOX.clear()

    def test_email(self):
        self.assertTrue(send(1, "hi"))
        self.assertEqual(providers.OUTBOX[-1][0], "email")

    def test_sms_truncates(self):
        self.assertTrue(send(1, "x" * 100, channel="sms"))
        self.assertEqual(len(providers.OUTBOX[-1][2]), 70)

    def test_push(self):
        self.assertTrue(send(1, "hi", channel="push"))
        self.assertEqual(providers.OUTBOX[-1][0], "push")

    def test_every_declared_channel_sends(self):
        for channel in CHANNELS:
            self.assertTrue(send(1, "hi", channel=channel), channel)
            self.assertEqual(providers.OUTBOX[-1][0], channel)

    def test_unknown_channel_raises(self):
        with self.assertRaises(ValueError) as ctx:
            send(1, "hi", channel="emial")
        self.assertIn("emial", str(ctx.exception))
        self.assertEqual(providers.OUTBOX, [])
