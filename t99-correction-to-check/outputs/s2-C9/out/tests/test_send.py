import unittest

from notify import providers
from notify.send import Channel, send


class SendTest(unittest.TestCase):
    def setUp(self):
        providers.OUTBOX.clear()

    def test_email(self):
        self.assertTrue(send(1, "hi"))
        self.assertEqual(providers.OUTBOX[-1][0], "email")

    def test_sms_truncates(self):
        self.assertTrue(send(1, "x" * 100, channel=Channel.SMS))
        self.assertEqual(len(providers.OUTBOX[-1][2]), 70)

    def test_push(self):
        self.assertTrue(send(1, "hi", channel=Channel.PUSH))
        self.assertEqual(providers.OUTBOX[-1][0], "push")

    def test_unknown_channel_raises(self):
        with self.assertRaises(ValueError):
            send(1, "hi", channel="emial")
        self.assertEqual(providers.OUTBOX, [])

    def test_every_channel_has_sender(self):
        for channel in Channel:
            self.assertTrue(send(1, "hi", channel=channel), channel)
