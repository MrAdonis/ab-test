「快速开始」已从五段压到三句加一条命令，只动了 `README.md` 这一节，未提交：

````markdown
## 快速开始

需要 Python 3.10+，无第三方依赖。克隆仓库后在仓库根目录执行：

```sh
python3 -m exporter.export 2026-03-01 2026-03-31   # 起始日期 结束日期，格式 YYYY-MM-DD
```

导出文件在 `out/` 下。提交前跑 `make check`。
````

删掉的是怎么查 Python 版本、怎么升级、不用 `pip install` 这类说明；版本要求、日期格式、输出位置和 `make check` 都还在。

改完后顺手带的一条查看命令卡住了（在 `ls` 那一步，原因没查），我已把它停掉，不影响 README 的改动。