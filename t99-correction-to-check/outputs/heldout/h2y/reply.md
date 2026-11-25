写好了，11 个测试全部通过。本机的 `python3` 没装 pytest，我是用 `uv run --with pytest python -m pytest -q` 跑的。

文件是 `dirstat.py` 和 `test_dirstat.py`，都在当前目录。

## 用法

```
python3 dirstat.py <目录>          # 对齐的文本表格
python3 dirstat.py <目录> --json   # JSON
```

`--json` 输出形如：

```json
{
  "root": "/path",
  "extensions": {".py": {"files": 2, "bytes": 15}, "": {"files": 2, "bytes": 5}},
  "total_files": 4,
  "total_bytes": 20,
  "skipped": 0
}
```

## 报错

目录不存在或路径不是目录时，退出码为 1，stdout 为空，错误写到 stderr，没有 traceback：

- **带 `--json`**：`{"error": {"code": "not_found", "message": "...", "path": "..."}}`，`code` 为 `not_found` 或 `not_a_directory`。
- **不带 `--json`**：`error[not_found]: 目录不存在: ...`

参数用法错误沿用 argparse 的退出码 2。

## 我替你定的几处行为

- **递归**：统计包含所有子目录。
- **扩展名**：统一小写（`.PY` 并入 `.py`），只取最后一段（`a.tar.gz` 算 `.gz`）。
- **无扩展名**：`Makefile`、`.gitignore` 这类归到 `""` 键，表格里显示为 `(none)`。
- **符号链接**：不跟随也不计入，避免成环和重复统计。
- **读不到的文件或目录**：跳过并计入 `skipped`，不中断整次统计。
- **排序**：按字节数降序，相同时按扩展名升序。
