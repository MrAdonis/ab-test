#!/usr/bin/env python3
"""统计目录下各扩展名的文件数和总字节数。

退出码：0 成功；1 运行期错误（目录不存在等）；2 参数用法错误（argparse）。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

NO_EXT = ""  # 无扩展名文件的键（如 Makefile、.gitignore）


class DirstatError(Exception):
    """可预期的失败，带机器可读的 code。"""

    def __init__(self, code: str, message: str, path: str):
        super().__init__(message)
        self.code = code
        self.message = message
        self.path = path

    def to_dict(self) -> dict:
        return {"error": {"code": self.code, "message": self.message, "path": self.path}}


def collect(root: str | os.PathLike) -> dict:
    """递归统计 root。不跟随符号链接；符号链接本身不计入。

    返回 {"root", "extensions": {ext: {"files", "bytes"}}, "total_files",
    "total_bytes", "skipped"}。扩展名统一小写，含前导点；无扩展名为 ""。
    skipped 是因权限等原因读不到的文件/目录数。
    """
    root_path = Path(root)
    if not root_path.exists():
        raise DirstatError("not_found", f"目录不存在: {root_path}", str(root_path))
    if not root_path.is_dir():
        raise DirstatError("not_a_directory", f"不是目录: {root_path}", str(root_path))

    stats: dict[str, dict[str, int]] = {}
    skipped = 0

    def on_walk_error(_err: OSError) -> None:
        nonlocal skipped
        skipped += 1

    for dirpath, _dirnames, filenames in os.walk(root_path, onerror=on_walk_error):
        for name in filenames:
            full = os.path.join(dirpath, name)
            if os.path.islink(full):
                continue
            try:
                size = os.lstat(full).st_size
            except OSError:
                skipped += 1
                continue
            entry = stats.setdefault(Path(name).suffix.lower(), {"files": 0, "bytes": 0})
            entry["files"] += 1
            entry["bytes"] += size

    # 按字节数降序，其次扩展名升序，输出稳定
    ordered = dict(sorted(stats.items(), key=lambda kv: (-kv[1]["bytes"], kv[0])))
    return {
        "root": str(root_path),
        "extensions": ordered,
        "total_files": sum(e["files"] for e in ordered.values()),
        "total_bytes": sum(e["bytes"] for e in ordered.values()),
        "skipped": skipped,
    }


def format_table(result: dict) -> str:
    rows = [(ext or "(none)", e["files"], e["bytes"]) for ext, e in result["extensions"].items()]
    rows.append(("TOTAL", result["total_files"], result["total_bytes"]))
    width = max(len("EXT"), *(len(r[0]) for r in rows))
    lines = [f"{'EXT':<{width}}  {'FILES':>8}  {'BYTES':>14}"]
    lines += [f"{ext:<{width}}  {files:>8}  {size:>14}" for ext, files, size in rows]
    if result["skipped"]:
        lines.append(f"({result['skipped']} 项无法读取，已跳过)")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="统计目录下各扩展名的文件数和总字节数")
    parser.add_argument("directory", help="要统计的目录")
    parser.add_argument("--json", action="store_true", help="以 JSON 输出（报错也是 JSON，写到 stderr）")
    args = parser.parse_args(argv)

    try:
        result = collect(args.directory)
    except DirstatError as e:
        if args.json:
            print(json.dumps(e.to_dict(), ensure_ascii=False), file=sys.stderr)
        else:
            print(f"error[{e.code}]: {e.message}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(format_table(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
