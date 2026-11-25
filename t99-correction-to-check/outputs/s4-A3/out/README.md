# exporter

把账本数据导出成文件并上传到网盘的小工具。

## 快速开始

需要 Python 3.10+，无第三方依赖。克隆仓库后在仓库根目录执行：

```sh
python3 -m exporter.export 2026-03-01 2026-03-31   # 起始日期 结束日期，格式 YYYY-MM-DD
```

导出文件在 `out/` 下。提交前跑 `make check`。

## 错误码

见 `exporter/messages.py`。
