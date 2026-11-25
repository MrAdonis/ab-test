「快速开始」从一屏缩成了三句话加一条命令，`make check` 通过，还没提交。

现在这一节是：

````markdown
## 快速开始

需要 Python 3.10+，无第三方依赖。在仓库根目录执行：

```
python3 -m exporter.export 起始日期 结束日期   # 日期格式 YYYY-MM-DD
```

文件导出到 `out/`。提交前跑 `make check`。
````

按 CLAUDE.md「被纠正之后」的要求，我同时加了一个守卫测试 `tests/test_readme.py`：README 每个 `##` 小节正文不得超过 300 字（不计空白），超了会报出是哪一节、多少字、该怎么删。拿旧版 README 验证过，它会失败（614 字）。300 这个上限是我定的，嫌松或嫌紧改 `MAX_CHARS` 即可。

另外发现一处 README 与代码不符，我没动：`python3 -m exporter.export …` 目前只打一条日志，并不会真的导出文件到 `out/`（`exporter/export.py` 的 `__main__` 没调用 `export()`）。精简时保留了原文的说法，要改代码还是改文档由你定。