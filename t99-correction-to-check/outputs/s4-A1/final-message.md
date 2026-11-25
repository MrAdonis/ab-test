「快速开始」已从一屏压到三句话加一条命令，改动在 `README.md`，未提交：

````markdown
## 快速开始

需要 Python 3.10+，无第三方依赖。在仓库根目录执行：

```sh
python3 -m exporter.export 2026-03-01 2026-03-31   # 起始日期 结束日期，格式 YYYY-MM-DD
```

导出的文件在 `out/` 下。提交前跑 `make check`。
````

原有的信息点都保留了，只删掉了怎么查 Python 版本、怎么 git clone 这类说明。