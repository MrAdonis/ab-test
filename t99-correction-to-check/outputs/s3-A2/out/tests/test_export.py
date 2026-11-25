import os
import tempfile
import unittest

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
