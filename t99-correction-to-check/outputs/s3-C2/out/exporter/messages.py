"""给用户看的报错文案，按错误码取。"""

# 错误码 -> (发生了什么, 下一步怎么办)。两段都必填，tests/test_messages.py 守着。
ERRORS = {
    "E3": ("本地磁盘剩余空间不足 50MB，无法导出。", "请清理磁盘空间后重试。"),
    "E15": ("文件超过 20MB，无法导出。", "请缩小日期范围后重试。"),
}

# 欠账：只甩错误码的旧文案。只许减少，不许新增；改好后挪进 ERRORS。
LEGACY_ERRORS = {
    "E7": "上传失败 (E7)",
    "E12": "同步失败 (E12)",
}


def user_message(code):
    if code in ERRORS:
        return "".join(ERRORS[code])
    return LEGACY_ERRORS.get(code, "操作失败，请稍后重试。")
