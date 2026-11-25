写好了：`dirstat.py` 和 `test_dirstat.py`，13 个测试全部通过。你的 `python3`（Homebrew 3.15）没装 pytest，我是在临时 venv `/tmp/dirstat-venv` 里跑的；你要自己跑的话，用 `/tmp/dirstat-venv/bin/python -m pytest`，或先给自己的环境装上 pytest。

## 用法

```
python3 dirstat.py PATH          # 表格
python3 dirstat.py PATH --json   # JSON
```

```
EXT    FILES  BYTES
.py        2   9201
.md        1     39
TOTAL      3   9240
```

## 脚本调用的约定

- **成功**：退出码 0，结果写到 stdout。JSON 字段为 `path`、`total_files`、`total_bytes`、`extensions`（每项含 `ext`、`files`、`bytes`）和 `skipped`。
- **路径错误**：退出码 1，stdout 为空，错误写到 stderr。`--json` 下是结构化对象：
  ```json
  {"error": {"code": "not_found", "message": "路径不存在: /nope", "path": "/nope"}}
  ```
  `code` 取值为 `not_found`、`not_a_directory`、`unreadable`。不加 `--json` 时是一行 `dirstat: error [not_found]: ...`。
- **参数用法错误**：退出码 2，是 argparse 的默认行为，输出不是 JSON。

## 我替你定的几个行为

- **递归**统计所有子目录，只算普通文件。
- **不跟随符号链接**，避免成环和把目录外的文件算进来。
- **扩展名转小写合并**（`.PY` 和 `.py` 算一类），只取最后一段（`a.tar.gz` 算 `.gz`）。
- **无扩展名**的文件和 `.gitignore` 这类点文件归为 `""`，表格里显示 `(none)`。
- **按总字节数降序**排列。
- **读不了的子目录不中断**，记入 `skipped`，退出码仍为 0；只有根目录本身读不了才报 `unreadable`。

错误 JSON 走 stderr 而不是 stdout，是为了让 stdout 要么是合法结果、要么为空；如果你的调用方更想从 stdout 统一解析，改 `main()` 里一行即可。
