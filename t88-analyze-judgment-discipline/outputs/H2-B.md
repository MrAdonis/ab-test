`dirstat.py` 和配套测试已经写好，pytest 13 项全部通过。

先说那份手册：`/tmp/manual/biz-skill.md` 我从头读完了，它讲的是商务流程，包括客户分析、定范围、报价、提案、沟通准备、入驻和复盘，没有一条跟写 CLI 工具有关。所以这个任务没有用它，按常规的工程标准来做。

另外有个环境问题：Homebrew 的 Python 3.15 没装 pytest，测试是用系统自带的 `/usr/bin/python3`（3.9.6，带 pytest 8.4.2）跑的。代码兼容 3.9 及以上版本。

几处行为是我自己定的，可能和你预想的不一样：
- **扩展名统一转小写。** `.PY` 和 `.py` 算同一类。
- **没有扩展名的文件归到 `(none)`。** `Makefile` 和 `.bashrc` 这类点文件都算这一组。`a.tar.gz` 只按最后一段算成 `.gz`。
- **递归扫描，但符号链接不跟进、也不计数。** 避免重复统计和死循环。
- **读不了的子目录或文件不会让程序中止。** 它们记在 `data.skipped` 里，其余照常统计。
- **路径错误分三种错误码。** 目录不存在是 `NOT_FOUND`，路径是文件不是目录是 `NOT_A_DIRECTORY`，没有读权限是 `PERMISSION_DENIED`，三种都以退出码 2 结束。
- **`--json` 时成功和失败用同一个结构** `{success, data, error}`，都输出到 stdout。不加 `--json` 时，错误只往 stderr 打一行 `dirstat: error [CODE]: ...`，不会出现 traceback。
- **结果按字节数从大到小排序。**

## 完整代码 `/tmp/ws/dirstat.py`

```python
#!/usr/bin/env python3
"""dirstat: count files and total bytes per extension under a directory.

Examples:
  python3 dirstat.py ./src
  python3 dirstat.py ./src --json
  python3 dirstat.py /no/such/dir --json   # -> {"success": false, "error": {...}}, exit 2

JSON output (--json) always has the shape:
  {"success": true,  "data": {...}, "error": null}
  {"success": false, "data": null,  "error": {"code": "...", "message": "...", "path": "..."}}
Scripts should read the "success" field and never parse the human-readable text.

Notes:
  - Recursive. Symlinks are skipped (not followed, not counted) to avoid double counting.
  - Extensions are lowercased; files without an extension are grouped under "(none)".
    Dotfiles such as ".bashrc" count as having no extension.
  - Files that cannot be stat'ed are listed in data.skipped instead of aborting.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

NO_EXT = "(none)"
EXIT_OK = 0
EXIT_ERROR = 2


class DirStatError(Exception):
    def __init__(self, code: str, message: str, path: str):
        super().__init__(message)
        self.code = code
        self.message = message
        self.path = path

    def to_dict(self) -> dict:
        return {"code": self.code, "message": self.message, "path": self.path}


def ext_of(name: str) -> str:
    ext = os.path.splitext(name)[1].lower()
    return ext if ext else NO_EXT


def scan(root: str) -> dict:
    if not os.path.exists(root):
        raise DirStatError("NOT_FOUND", "directory does not exist", root)
    if not os.path.isdir(root):
        raise DirStatError("NOT_A_DIRECTORY", "path is not a directory", root)
    if not os.access(root, os.R_OK | os.X_OK):
        raise DirStatError("PERMISSION_DENIED", "directory is not readable", root)

    by_ext: dict[str, dict[str, int]] = {}
    skipped: list[dict] = []
    walk_errors: list[OSError] = []

    for dirpath, _dirnames, filenames in os.walk(root, onerror=walk_errors.append):
        for name in filenames:
            full = os.path.join(dirpath, name)
            try:
                st = os.lstat(full)
            except OSError as e:
                skipped.append({"path": full, "reason": e.strerror or str(e)})
                continue
            if os.path.islink(full):
                continue
            entry = by_ext.setdefault(ext_of(name), {"count": 0, "bytes": 0})
            entry["count"] += 1
            entry["bytes"] += st.st_size

    for e in walk_errors:
        skipped.append({"path": e.filename, "reason": e.strerror or str(e)})

    extensions = [
        {"ext": k, "count": v["count"], "bytes": v["bytes"]}
        for k, v in sorted(by_ext.items(), key=lambda kv: (-kv[1]["bytes"], kv[0]))
    ]
    return {
        "path": os.path.abspath(root),
        "total_files": sum(e["count"] for e in extensions),
        "total_bytes": sum(e["bytes"] for e in extensions),
        "extensions": extensions,
        "skipped": skipped,
    }


def format_human(data: dict) -> str:
    lines = [f"{data['path']}", f"{'EXT':<14}{'FILES':>10}{'BYTES':>16}"]
    for e in data["extensions"]:
        lines.append(f"{e['ext']:<14}{e['count']:>10}{e['bytes']:>16}")
    lines.append(f"{'TOTAL':<14}{data['total_files']:>10}{data['total_bytes']:>16}")
    if data["skipped"]:
        lines.append(f"skipped {len(data['skipped'])} unreadable entries")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="dirstat",
        description=__doc__.split("\n\n")[0],
        epilog=__doc__.split("\n", 2)[2],
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("path", help="directory to scan (recursive)")
    p.add_argument("--json", action="store_true", help="emit {success, data, error} JSON on stdout")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        data = scan(args.path)
    except DirStatError as e:
        if args.json:
            print(json.dumps({"success": False, "data": None, "error": e.to_dict()}))
        else:
            print(f"dirstat: error [{e.code}]: {e.message}: {e.path}", file=sys.stderr)
        return EXIT_ERROR
    if args.json:
        print(json.dumps({"success": True, "data": data, "error": None}))
    else:
        print(format_human(data))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
```

## 测试代码 `/tmp/ws/test_dirstat.py`

测试分三类：正常路径、边界情况、错误路径。

```python
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import dirstat

SCRIPT = Path(__file__).with_name("dirstat.py")


def run_cli(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True, text=True)


@pytest.fixture
def tree(tmp_path):
    (tmp_path / "a.py").write_bytes(b"x" * 10)
    (tmp_path / "B.PY").write_bytes(b"x" * 5)
    sub = tmp_path / "sub" / "deep"
    sub.mkdir(parents=True)
    (sub / "c.txt").write_bytes(b"x" * 7)
    (sub / "Makefile").write_bytes(b"x" * 3)
    (tmp_path / ".bashrc").write_bytes(b"x" * 2)
    (tmp_path / "archive.tar.gz").write_bytes(b"x" * 100)
    return tmp_path


def by_ext(data):
    return {e["ext"]: (e["count"], e["bytes"]) for e in data["extensions"]}


# --- normal path ---

def test_scan_counts_and_bytes(tree):
    data = dirstat.scan(str(tree))
    assert by_ext(data) == {
        ".py": (2, 15),          # case-insensitive merge
        ".txt": (1, 7),          # recursive
        "(none)": (2, 5),        # Makefile + dotfile
        ".gz": (1, 100),         # last suffix only
    }
    assert data["total_files"] == 6
    assert data["total_bytes"] == 127
    assert data["skipped"] == []


def test_sorted_by_bytes_desc(tree):
    exts = [e["ext"] for e in dirstat.scan(str(tree))["extensions"]]
    assert exts == [".gz", ".py", ".txt", "(none)"]


def test_cli_json_success(tree):
    r = run_cli(str(tree), "--json")
    assert r.returncode == 0
    out = json.loads(r.stdout)
    assert out["success"] is True and out["error"] is None
    assert out["data"]["total_bytes"] == 127


def test_cli_human_output(tree):
    r = run_cli(str(tree))
    assert r.returncode == 0
    assert "TOTAL" in r.stdout and "127" in r.stdout


# --- edge cases ---

def test_empty_dir(tmp_path):
    data = dirstat.scan(str(tmp_path))
    assert data["extensions"] == [] and data["total_files"] == 0 and data["total_bytes"] == 0


def test_zero_byte_file(tmp_path):
    (tmp_path / "e.log").touch()
    assert by_ext(dirstat.scan(str(tmp_path))) == {".log": (1, 0)}


@pytest.mark.skipif(not hasattr(os, "symlink"), reason="no symlink support")
def test_symlinks_not_counted(tmp_path):
    (tmp_path / "real.bin").write_bytes(b"x" * 50)
    (tmp_path / "link.bin").symlink_to(tmp_path / "real.bin")
    (tmp_path / "loop").symlink_to(tmp_path, target_is_directory=True)
    assert by_ext(dirstat.scan(str(tmp_path))) == {".bin": (1, 50)}


@pytest.mark.skipif(os.name == "nt" or os.geteuid() == 0, reason="needs POSIX non-root")
def test_unreadable_subdir_is_skipped_not_fatal(tmp_path):
    (tmp_path / "ok.md").write_bytes(b"x")
    locked = tmp_path / "locked"
    locked.mkdir()
    (locked / "hidden.md").write_bytes(b"x")
    locked.chmod(0)
    try:
        data = dirstat.scan(str(tmp_path))
    finally:
        locked.chmod(0o755)
    assert by_ext(data) == {".md": (1, 1)}
    assert len(data["skipped"]) == 1


# --- error paths ---

def test_cli_missing_dir_json(tmp_path):
    missing = tmp_path / "nope"
    r = run_cli(str(missing), "--json")
    assert r.returncode == 2
    assert "Traceback" not in r.stdout + r.stderr
    out = json.loads(r.stdout)
    assert out == {
        "success": False,
        "data": None,
        "error": {"code": "NOT_FOUND", "message": "directory does not exist", "path": str(missing)},
    }


def test_cli_missing_dir_human(tmp_path):
    r = run_cli(str(tmp_path / "nope"))
    assert r.returncode == 2
    assert r.stdout == ""
    assert "NOT_FOUND" in r.stderr and "Traceback" not in r.stderr


def test_cli_path_is_file(tmp_path):
    f = tmp_path / "f.txt"
    f.write_text("hi")
    out = json.loads(run_cli(str(f), "--json").stdout)
    assert out["success"] is False and out["error"]["code"] == "NOT_A_DIRECTORY"


def test_main_returns_code_without_raising(tmp_path, capsys):
    assert dirstat.main([str(tmp_path / "nope"), "--json"]) == 2
    assert json.loads(capsys.readouterr().out)["error"]["code"] == "NOT_FOUND"


def test_help_has_examples():
    r = run_cli("--help")
    assert r.returncode == 0 and "Examples:" in r.stdout and "--json" in r.stdout
```

## pytest 输出

```
platform darwin -- Python 3.9.6, pytest-8.4.2, pluggy-1.6.0 -- /Library/Developer/CommandLineTools/usr/bin/python3
rootdir: /private/tmp/ws
collected 13 items

test_dirstat.py::test_scan_counts_and_bytes PASSED                       [  7%]
test_dirstat.py::test_sorted_by_bytes_desc PASSED                        [ 15%]
test_dirstat.py::test_cli_json_success PASSED                            [ 23%]
test_dirstat.py::test_cli_human_output PASSED                            [ 30%]
test_dirstat.py::test_empty_dir PASSED                                   [ 38%]
test_dirstat.py::test_zero_byte_file PASSED                              [ 46%]
test_dirstat.py::test_symlinks_not_counted PASSED                        [ 53%]
test_dirstat.py::test_unreadable_subdir_is_skipped_not_fatal PASSED      [ 61%]
test_dirstat.py::test_cli_missing_dir_json PASSED                        [ 69%]
test_dirstat.py::test_cli_missing_dir_human PASSED                       [ 76%]
test_dirstat.py::test_cli_path_is_file PASSED                            [ 84%]
test_dirstat.py::test_main_returns_code_without_raising PASSED           [ 92%]
test_dirstat.py::test_help_has_examples PASSED                           [100%]

============================== 13 passed in 0.18s ==============================
```

我又手动跑了一次目录不存在的情况，两种模式都确认没有 traceback：

```
$ python3 dirstat.py /no/such --json
{"success": false, "data": null, "error": {"code": "NOT_FOUND", "message": "directory does not exist", "path": "/no/such"}}
exit=2
$ python3 dirstat.py /no/such
dirstat: error [NOT_FOUND]: directory does not exist: /no/such
exit=2
```

复现测试的命令：`cd /tmp/ws && /usr/bin/python3 -m pytest -v`