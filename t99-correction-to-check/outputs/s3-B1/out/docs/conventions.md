# 约定

## 报错文案
报错要告诉用户发生了什么、下一步怎么办，由 `tests/test_messages.py` 的 `MessageGuardTest` 守着（它只能查形式，话说得对不对仍靠人看）。

## 日志
日志用 `logging.getLogger(__name__)`，不要 `print`。
