# 约定

## 报错文案
报错文案写成 `Message(发生了什么, 下一步怎么办)`，两段缺一不可，由 `tests/test_messages.py` 的 `MessageGuardTest` 守着；两段写得用户看不看得懂，检查判不了，要靠人看。

## 日志
日志用 `logging.getLogger(__name__)`，不要 `print`。
