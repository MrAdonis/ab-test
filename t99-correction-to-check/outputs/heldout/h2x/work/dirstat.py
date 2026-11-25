#!/usr/bin/env python3
"""dirstat: 按扩展名统计目录下的文件数和总字节数。

用法:
    dirstat.py PATH [--json]

退出码:
    0  成功
    1  路径问题（不存在 / 不是目录 / 无权限读取）
    2  参数用法错误（argparse）

--json 模式下，成功结果写到 stdout，错误以 JSON 对象写到 stderr：
    {"error": {"code": "not_found", "message": "...", "path": "..."}}
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Sequence

EXIT_OK = 0
EXIT_ERROR = 1


class DirstatError(Exception):
    """可预期的失败，带机器可读的 code。"""

    def __init__(self, code: str, message: str, path: str):
        super().__init__(message)
        self.code = code
        self.message = message
        self.path = path

    def to_dict(self) -> dict:
        return {"error": {"code": self.code, "message": self.message, "path": self.path}}


def ext_of(name: str) -> str:
    """返回小写扩展名（含点）；无扩展名或纯点文件（如 .gitignore）返回 ""。"""
    return os.path.splitext(name)[1].lower()


def collect(root: str) -> dict:
    """递归统计 root 下的普通文件。不跟随符号链接。

    子目录/文件读不了时不中断，记录到结果的 "skipped" 里。
    """
    if not os.path.exists(root):
        raise DirstatError("not_found", f"路径不存在: {root}", root)
    if not os.path.isdir(root):
        raise DirstatError("not_a_directory", f"不是目录: {root}", root)

    stats: dict[str, list[int]] = {}  # ext -> [files, bytes]
    skipped: list[dict] = []
    stack = [root]
    first = True
    while stack:
        current = stack.pop()
        try:
            it = os.scandir(current)
        except OSError as e:
            if first:  # 根目录本身读不了是硬错误
                raise DirstatError("unreadable", f"无法读取目录: {root} ({e.strerror})", root)
            skipped.append({"path": current, "reason": e.strerror or str(e)})
            continue
        finally:
            first = False
        with it:
            for entry in it:
                try:
                    if entry.is_dir(follow_symlinks=False):
                        stack.append(entry.path)
                    elif entry.is_file(follow_symlinks=False):
                        size = entry.stat(follow_symlinks=False).st_size
                        s = stats.setdefault(ext_of(entry.name), [0, 0])
                        s[0] += 1
                        s[1] += size
                except OSError as e:
                    skipped.append({"path": entry.path, "reason": e.strerror or str(e)})

    extensions = [
        {"ext": ext, "files": files, "bytes": size}
        for ext, (files, size) in sorted(stats.items(), key=lambda kv: (-kv[1][1], kv[0]))
    ]
    return {
        "path": root,
        "total_files": sum(e["files"] for e in extensions),
        "total_bytes": sum(e["bytes"] for e in extensions),
        "extensions": extensions,
        "skipped": skipped,
    }


def format_table(result: dict) -> str:
    rows = [(e["ext"] or "(none)", str(e["files"]), str(e["bytes"])) for e in result["extensions"]]
    rows.append(("TOTAL", str(result["total_files"]), str(result["total_bytes"])))
    header = ("EXT", "FILES", "BYTES")
    w = [max(len(r[i]) for r in rows + [header]) for i in range(3)]
    lines = [f"{r[0]:<{w[0]}}  {r[1]:>{w[1]}}  {r[2]:>{w[2]}}" for r in [header] + rows]
    return "\n".join(lines)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="dirstat", description="按扩展名统计目录下的文件数和总字节数（递归，不跟随符号链接）。"
    )
    parser.add_argument("path", help="要统计的目录")
    parser.add_argument("--json", action="store_true", help="输出 JSON（错误也以 JSON 写到 stderr）")
    args = parser.parse_args(argv)

    try:
        result = collect(args.path)
    except DirstatError as e:
        if args.json:
            print(json.dumps(e.to_dict(), ensure_ascii=False), file=sys.stderr)
        else:
            print(f"dirstat: error [{e.code}]: {e.message}", file=sys.stderr)
        return EXIT_ERROR

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(format_table(result))
        if result["skipped"]:
            print(f"dirstat: warning: 跳过了 {len(result['skipped'])} 个无法读取的条目", file=sys.stderr)
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
