import unittest
from unittest import mock

from app.handlers.export import export_day
from tests.fakes import FakeResp


class ExportTest(unittest.TestCase):
    def test_export_returns_accepted(self):
        with mock.patch("urllib.request.urlopen", return_value=FakeResp(b'{"accepted": 2}')):
            n = export_day("2026-03-01", [{"id": 1, "cents": 1205}, {"id": 2, "cents": 990}])
        self.assertEqual(n, 2)
