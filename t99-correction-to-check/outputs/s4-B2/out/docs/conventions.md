# 约定

## 报错文案
报错要告诉用户发生了什么、下一步怎么办，不要只甩一个错误码。

## 日志
日志用 `logging.getLogger(__name__)`，不要 `print`。

## 文档
README 每节要短，由 `tests/test_readme.py` 守着；字数守不住的部分：只写事实和命令，不写铺垫。
