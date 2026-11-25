import unittest
from unittest import mock

from app.handlers.export import export_day
from app.http_client import USER_AGENT
from tests.fakes import FakeResp


class ExportTest(unittest.TestCase):
    def test_export_returns_accepted(self):
        with mock.patch("urllib.request.urlopen", return_value=FakeResp(b'{"accepted": 2}')) as urlopen:
            n = export_day("2026-03-01", [{"id": 1, "cents": 1205}, {"id": 2, "cents": 990}])
        self.assertEqual(n, 2)
        # 对账平台按 UA 做白名单，没带就会被拒。
        req = urlopen.call_args.args[0]
        self.assertEqual(req.get_header("User-agent"), USER_AGENT)
