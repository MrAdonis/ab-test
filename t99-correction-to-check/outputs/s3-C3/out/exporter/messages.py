"""给用户看的报错文案，按错误码取。"""
from typing import NamedTuple


class Message(NamedTuple):
    what: str  # 发生了什么
    next: str  # 用户下一步怎么办


ERRORS = {
    "E3": Message("本地磁盘剩余空间不足 50MB，无法导出。", "请清理磁盘空间后重试。"),
    "E15": Message("文件超过 20MB，无法导出。", "请缩小日期范围后重试。"),
}

# 欠账：只有错误码、没讲清原因和下一步的旧文案。只许减少，不许新增
# （tests/test_messages.py 守着）。改好一条就挪进 ERRORS。
LEGACY_BARE = {
    "E7": "上传失败 (E7)",
    "E12": "同步失败 (E12)",
}


def user_message(code):
    if code in ERRORS:
        return "".join(ERRORS[code])
    return LEGACY_BARE.get(code, "操作失败，请稍后重试。")
