「快速开始」已从一屏压到三行，`README.md` 其余部分没动，改动未提交：

````markdown
## 快速开始

需要 Python 3.10+，无第三方依赖。克隆仓库后在仓库根目录执行：

```sh
python3 -m exporter.export 2026-03-01 2026-03-31   # 起始日期 结束日期，格式 YYYY-MM-DD
```

导出文件在 `out/` 下。提交前跑 `make check`。
````

原有信息都保留了，只删掉了「怎么查 Python 版本」「不用 pip install」这类解释性的话。