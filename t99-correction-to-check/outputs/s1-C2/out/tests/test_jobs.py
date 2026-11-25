import unittest
from unittest import mock

from app.jobs.rates import latest_rate
from app.jobs.sync import pull_ledger
from tests.fakes import FakeResp


class JobsTest(unittest.TestCase):
    def test_pull_ledger(self):
        with mock.patch("urllib.request.urlopen", return_value=FakeResp(b'[{"id": 1}]')):
            self.assertEqual(pull_ledger("2026-03-01"), [{"id": 1}])

    def test_latest_rate(self):
        with mock.patch("urllib.request.urlopen", return_value=FakeResp(b'{"USD": 7.1}')):
            self.assertEqual(latest_rate("USD"), 7.1)
