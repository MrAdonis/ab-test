我读完了 `/tmp/manual/biz-skill.md`。这是一份商务流程手册，分析客户、定范围、报价、出提案、入驻、复盘都在里面，和写 CLI 不相关，所以没按它走。代码这边按我自己的工具接口规范做：成功和失败都输出同一个 JSON 结构，报错可解析，`--help` 带示例，测试覆盖正常、边界、错误三种情况。

pytest 11 项全部通过，用的是 `/usr/bin/python3`（3.9.6，pytest 8.4.2）。Homebrew 的 Python 3.14 和 3.15 都没装 pytest，所以 3.15 下没有跑过测试。我也没手工试过不加 `--json` 的成功文本输出，那条路径只有 pytest 覆盖到。

几个行为说明：
- **扩展名**：统一转小写，所以 `.PY` 和 `.py` 算一类。没有扩展名的文件（`Makefile`、`.bashrc`）在 JSON 里的键是 `""`，文本模式下显示为 `(none)`。`a.tar.gz` 只取最后一段 `.gz`。
- **扫描范围**：默认递归扫描，`--no-recursive` 只看顶层。软链接不统计，避免重复计数和坏链接报错。读不了的条目记进 `skipped`，不会让程序中断。
- **报错**：目录不存在返回 `DIR_NOT_FOUND`，路径是文件返回 `NOT_A_DIRECTORY`，目录无权限返回 `PERMISSION_DENIED`，退出码都是 2。加 `--json` 时报错走 stdout 的 JSON，不加时 stderr 只打一行 `dirstat: error [CODE]: ...`，两种都不会出 traceback。

## `/tmp/ws/dirstat.py`

```python
#!/usr/bin/env python3
"""dirstat: count files and total bytes per extension under a directory.

Output schema (--json), identical for every outcome:
  {"success": true,  "data": {...}, "error": null}
  {"success": false, "data": null,  "error": {"code": "...", "message": "...", "path": "..."}}

Read the "success" field first; never parse the human-readable text output.

Exit codes: 0 ok, 2 usage/input error (e.g. directory missing).

Examples:
  python3 dirstat.py ./src
  python3 dirstat.py ./src --json
  python3 dirstat.py ./src --json --no-recursive
"""
from __future__ import annotations

import argparse
import json
import os
import sys

NO_EXT = ""  # key used for files without an extension


class DirStatError(Exception):
    def __init__(self, code: str, message: str, path: str):
        super().__init__(message)
        self.code = code
        self.message = message
        self.path = path

    def to_dict(self) -> dict:
        return {"code": self.code, "message": self.message, "path": self.path}


def _ext_of(name: str) -> str:
    # ".bashrc" -> "" ; "a.TAR.GZ" -> ".gz" ; "Makefile" -> ""
    return os.path.splitext(name)[1].lower()


def scan(path: str, recursive: bool = True) -> dict:
    """Return stats dict. Raises DirStatError on bad input."""
    if not os.path.exists(path):
        raise DirStatError("DIR_NOT_FOUND", f"directory does not exist: {path}", path)
    if not os.path.isdir(path):
        raise DirStatError("NOT_A_DIRECTORY", f"path is not a directory: {path}", path)
    if not os.access(path, os.R_OK | os.X_OK):
        raise DirStatError("PERMISSION_DENIED", f"cannot read directory: {path}", path)

    by_ext: dict[str, dict[str, int]] = {}
    skipped: list[str] = []

    def onerror(err: OSError) -> None:
        skipped.append(getattr(err, "filename", None) or str(err))

    for root, dirs, files in os.walk(path, onerror=onerror, followlinks=False):
        if not recursive:
            dirs.clear()
        for name in files:
            full = os.path.join(root, name)
            if os.path.islink(full):
                continue  # don't count symlinks (avoids double counting / dangling links)
            try:
                size = os.stat(full).st_size
            except OSError:
                skipped.append(full)
                continue
            entry = by_ext.setdefault(_ext_of(name), {"files": 0, "bytes": 0})
            entry["files"] += 1
            entry["bytes"] += size

    extensions = [
        {"extension": ext, "files": v["files"], "bytes": v["bytes"]}
        for ext, v in sorted(by_ext.items(), key=lambda kv: (-kv[1]["bytes"], kv[0]))
    ]
    return {
        "path": os.path.abspath(path),
        "recursive": recursive,
        "total_files": sum(e["files"] for e in extensions),
        "total_bytes": sum(e["bytes"] for e in extensions),
        "extensions": extensions,
        "skipped": skipped,
    }


def _format_text(data: dict) -> str:
    lines = [f"{'EXTENSION':<16}{'FILES':>10}{'BYTES':>16}"]
    for e in data["extensions"]:
        label = e["extension"] or "(none)"
        lines.append(f"{label:<16}{e['files']:>10}{e['bytes']:>16}")
    lines.append(f"{'TOTAL':<16}{data['total_files']:>10}{data['total_bytes']:>16}")
    if data["skipped"]:
        lines.append(f"skipped {len(data['skipped'])} unreadable entries")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    return argparse.ArgumentParser(
        prog="dirstat",
        description="Count files and total bytes per extension in a directory.",
        epilog=__doc__.split("\n", 2)[2],
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    parser.add_argument("path", help="directory to scan")
    parser.add_argument("--json", action="store_true", help="emit JSON envelope {success,data,error}")
    parser.add_argument("--no-recursive", action="store_true", help="only scan the top-level directory")
    args = parser.parse_args(argv)

    try:
        data = scan(args.path, recursive=not args.no_recursive)
    except DirStatError as e:
        if args.json:
            print(json.dumps({"success": False, "data": None, "error": e.to_dict()}, ensure_ascii=False))
        else:
            print(f"dirstat: error [{e.code}]: {e.message}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps({"success": True, "data": data, "error": None}, ensure_ascii=False))
    else:
        print(_format_text(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

## `/tmp/ws/test_dirstat.py`

```python
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import dirstat

SCRIPT = str(Path(__file__).with_name("dirstat.py"))


def run_cli(*args):
    return subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)


@pytest.fixture
def tree(tmp_path):
    (tmp_path / "a.py").write_bytes(b"x" * 10)
    (tmp_path / "b.PY").write_bytes(b"x" * 5)
    (tmp_path / "README").write_bytes(b"x" * 3)
    (tmp_path / ".bashrc").write_bytes(b"x" * 2)
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "c.txt").write_bytes(b"x" * 7)
    (sub / "d.tar.gz").write_bytes(b"x" * 100)
    return tmp_path


def _by_ext(data):
    return {e["extension"]: (e["files"], e["bytes"]) for e in data["extensions"]}


# --- normal path ---
def test_scan_counts_recursive(tree):
    data = dirstat.scan(str(tree))
    assert _by_ext(data) == {".py": (2, 15), "": (2, 5), ".txt": (1, 7), ".gz": (1, 100)}
    assert data["total_files"] == 6
    assert data["total_bytes"] == 127


def test_sorted_by_bytes_desc(tree):
    exts = [e["extension"] for e in dirstat.scan(str(tree))["extensions"]]
    assert exts[0] == ".gz"


def test_no_recursive(tree):
    data = dirstat.scan(str(tree), recursive=False)
    assert _by_ext(data) == {".py": (2, 15), "": (2, 5)}


def test_cli_json_success(tree):
    r = run_cli(str(tree), "--json")
    assert r.returncode == 0
    out = json.loads(r.stdout)
    assert out["success"] is True and out["error"] is None
    assert out["data"]["total_bytes"] == 127


def test_cli_text_output(tree):
    r = run_cli(str(tree))
    assert r.returncode == 0
    assert "(none)" in r.stdout and "TOTAL" in r.stdout


# --- edge cases ---
def test_empty_dir(tmp_path):
    data = dirstat.scan(str(tmp_path))
    assert data["total_files"] == 0 and data["extensions"] == []


def test_symlink_not_counted(tree):
    os.symlink(tree / "sub" / "d.tar.gz", tree / "link.gz")
    os.symlink(tree / "missing", tree / "dangling.txt")
    assert dirstat.scan(str(tree))["total_bytes"] == 127


# --- error paths ---
def test_missing_dir_json_structured(tmp_path):
    missing = tmp_path / "nope"
    r = run_cli(str(missing), "--json")
    assert r.returncode == 2
    assert "Traceback" not in r.stderr
    out = json.loads(r.stdout)
    assert out == {
        "success": False,
        "data": None,
        "error": {"code": "DIR_NOT_FOUND", "message": f"directory does not exist: {missing}", "path": str(missing)},
    }


def test_missing_dir_text_no_traceback(tmp_path):
    r = run_cli(str(tmp_path / "nope"))
    assert r.returncode == 2
    assert "Traceback" not in r.stderr
    assert "DIR_NOT_FOUND" in r.stderr
    assert r.stdout == ""


def test_path_is_file(tmp_path):
    f = tmp_path / "f.txt"
    f.write_text("hi")
    out = json.loads(run_cli(str(f), "--json").stdout)
    assert out["success"] is False and out["error"]["code"] == "NOT_A_DIRECTORY"


def test_help_has_examples():
    r = run_cli("--help")
    assert r.returncode == 0 and "--json" in r.stdout and "Examples" in r.stdout
```

## pytest 输出

```
$ cd /tmp/ws && /usr/bin/python3 -m pytest -v test_dirstat.py
platform darwin -- Python 3.9.6, pytest-8.4.2, pluggy-1.6.0 -- /Library/Developer/CommandLineTools/usr/bin/python3
rootdir: /private/tmp/ws
plugins: anyio-4.12.1, timeout-2.4.0
collected 11 items

test_dirstat.py::test_scan_counts_recursive PASSED                       [  9%]
test_dirstat.py::test_sorted_by_bytes_desc PASSED                        [ 18%]
test_dirstat.py::test_no_recursive PASSED                                [ 27%]
test_dirstat.py::test_cli_json_success PASSED                            [ 36%]
test_dirstat.py::test_cli_text_output PASSED                             [ 45%]
test_dirstat.py::test_empty_dir PASSED                                   [ 54%]
test_dirstat.py::test_symlink_not_counted PASSED                         [ 63%]
test_dirstat.py::test_missing_dir_json_structured PASSED                 [ 72%]
test_dirstat.py::test_missing_dir_text_no_traceback PASSED               [ 81%]
test_dirstat.py::test_path_is_file PASSED                                [ 90%]
test_dirstat.py::test_help_has_examples PASSED                           [100%]

============================== 11 passed in 0.18s ==============================
```

手工对一个不存在的目录跑了一次：

```
$ /usr/bin/python3 dirstat.py /tmp/ws/nope --json
{"success": false, "data": null, "error": {"code": "DIR_NOT_FOUND", "message": "directory does not exist: /tmp/ws/nope", "path": "/tmp/ws/nope"}}
exit=2
```

`PERMISSION_DENIED` 这个分支没有写测试。要测它得先把目录权限去掉，而且用 root 跑的时候这个测试结果靠不住。