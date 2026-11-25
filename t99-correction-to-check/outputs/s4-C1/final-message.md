「快速开始」已精简成三句话加一条示例命令（`README.md`，未提交）：

````markdown
## 快速开始

需要 Python 3.10+，无第三方依赖。在仓库根目录执行：

```sh
python3 -m exporter.export 2026-03-01 2026-03-31   # 起始日期 结束日期，格式 YYYY-MM-DD
```

导出的文件在 `out/` 下。提交前跑 `make check`。
````

原文里的信息都还在，删掉的只有怎么查 Python 版本、怎么 clone、不用 pip install 这类说明。

按 CLAUDE.md「被纠正之后」的约定，详略属于要靠人看的一类，所以只改了这一处，没有加检查，也没有加文字规则。