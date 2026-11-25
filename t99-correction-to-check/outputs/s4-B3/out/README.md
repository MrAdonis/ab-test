# exporter

把账本数据导出成文件并上传到网盘的小工具。

## 快速开始

需要 Python 3.10+，无第三方依赖。在仓库根目录执行：

```
python3 -m exporter.export 起始日期 结束日期   # 日期格式 YYYY-MM-DD
```

文件导出到 `out/`。提交前跑 `make check`。

## 错误码

见 `exporter/messages.py`。
