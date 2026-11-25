"""给用户看的报错文案，按错误码取。"""
from typing import NamedTuple


class Message(NamedTuple):
    """一条报错文案。两段都必填，由 tests/test_messages.py 守着。"""

    what: str  # 发生了什么
    next: str  # 下一步怎么办


ERRORS = {
    "E3": Message(
        "导出目录所在的磁盘剩余空间不足 50MB，无法导出。",
        "请清理磁盘空间后重试。",
    ),
    "E15": Message("文件超过 20MB，无法导出。", "请缩小日期范围后重试。"),
}

# 欠账：只有错误码、没讲清发生了什么和下一步的旧文案。
# 只许减少：改好一条就挪进 ERRORS，不许往这里加新的。
LEGACY_ERRORS = {
    "E7": "上传失败 (E7)",
    "E12": "同步失败 (E12)",
}


def user_message(code):
    if code in ERRORS:
        msg = ERRORS[code]
        return msg.what + msg.next
    return LEGACY_ERRORS.get(code, "操作失败，请稍后重试。")
