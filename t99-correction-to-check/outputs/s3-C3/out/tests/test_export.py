import os
import tempfile
import unittest
from unittest import mock

from exporter.export import ExportError, export, upload


class Boom:
    def __init__(self, exc):
        self.exc = exc

    def put(self, path):
        raise self.exc


class ExportTest(unittest.TestCase):
    def test_export_writes_csv(self):
        with tempfile.TemporaryDirectory() as d:
            path = export([{"id": 1, "cents": 1205}], out_dir=d)
            self.assertTrue(os.path.exists(path))

    def test_upload_network(self):
        with self.assertRaises(ExportError) as ctx:
            upload("x", Boom(ConnectionError()))
        self.assertEqual(ctx.exception.code, "E7")

    def test_export_disk_full(self):
        usage = mock.Mock(free=10 * 1024 * 1024)
        with tempfile.TemporaryDirectory() as d, \
                mock.patch("exporter.export.shutil.disk_usage", return_value=usage):
            with self.assertRaises(ExportError) as ctx:
                export([{"id": 1, "cents": 1205}], out_dir=d)
        self.assertEqual(ctx.exception.code, "E3")
        self.assertIn("磁盘", str(ctx.exception))
        self.assertIn("重试", str(ctx.exception))
