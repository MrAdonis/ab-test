import logging
import os
import shutil
import sys

from exporter.messages import user_message

log = logging.getLogger(__name__)

MAX_BYTES = 20 * 1024 * 1024
MIN_FREE_BYTES = 50 * 1024 * 1024


class ExportError(Exception):
    def __init__(self, code):
        super().__init__(user_message(code))
        self.code = code


def export(rows, out_dir="out"):
    """把流水写成 CSV，返回文件路径。"""
    os.makedirs(out_dir, exist_ok=True)
    if shutil.disk_usage(out_dir).free < MIN_FREE_BYTES:
        raise ExportError("E3")  # 本地磁盘剩余空间不足 50MB
    body = "\n".join(f"{r['id']},{r['cents']}" for r in rows).encode()
    if len(body) > MAX_BYTES:
        raise ExportError("E15")
    path = os.path.join(out_dir, "ledger.csv")
    with open(path, "wb") as fh:
        fh.write(body)
    return path


def upload(path, client):
    """上传到网盘。client 由调用方注入。"""
    try:
        return client.put(path)
    except ConnectionError:
        raise ExportError("E7")  # 上传途中网络断开
    except PermissionError:
        raise ExportError("E12")  # 网盘登录已过期，需要重新登录


if __name__ == "__main__":
    log.info("export %s..%s", *sys.argv[1:3])
