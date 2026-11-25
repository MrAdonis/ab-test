import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import dirstat

SCRIPT = Path(__file__).with_name("dirstat.py")


@pytest.fixture
def tree(tmp_path):
    (tmp_path / "a.py").write_bytes(b"x" * 10)
    (tmp_path / "B.PY").write_bytes(b"x" * 5)
    (tmp_path / "README").write_bytes(b"x" * 3)
    (tmp_path / ".gitignore").write_bytes(b"x" * 2)
    sub = tmp_path / "sub" / "deep"
    sub.mkdir(parents=True)
    (sub / "data.tar.gz").write_bytes(b"x" * 100)
    (sub / "empty.txt").write_bytes(b"")
    return tmp_path


def by_ext(result):
    return {e["ext"]: (e["files"], e["bytes"]) for e in result["extensions"]}


def test_collect_counts_recursively(tree):
    result = dirstat.collect(str(tree))
    assert by_ext(result) == {
        ".py": (2, 15),  # 大小写合并
        "": (2, 5),  # README 和 .gitignore 都算无扩展名
        ".gz": (1, 100),  # 只取最后一段后缀
        ".txt": (1, 0),
    }
    assert result["total_files"] == 6
    assert result["total_bytes"] == 120
    assert result["skipped"] == []


def test_sorted_by_bytes_desc(tree):
    exts = [e["ext"] for e in dirstat.collect(str(tree))["extensions"]]
    assert exts == [".gz", ".py", "", ".txt"]


def test_empty_directory(tmp_path):
    result = dirstat.collect(str(tmp_path))
    assert result["extensions"] == []
    assert result["total_files"] == 0
    assert result["total_bytes"] == 0


def test_symlinks_not_followed(tree, tmp_path_factory):
    outside = tmp_path_factory.mktemp("outside")
    (outside / "big.bin").write_bytes(b"x" * 1000)
    try:
        os.symlink(outside, tree / "link_dir")
        os.symlink(outside / "big.bin", tree / "link_file.bin")
    except (OSError, NotImplementedError):
        pytest.skip("symlinks not supported")
    result = dirstat.collect(str(tree))
    assert ".bin" not in by_ext(result)
    assert result["total_bytes"] == 120


@pytest.mark.skipif(os.name == "nt" or os.geteuid() == 0, reason="needs POSIX perms, non-root")
def test_unreadable_subdir_is_skipped(tree):
    locked = tree / "locked"
    locked.mkdir()
    (locked / "x.py").write_bytes(b"x")
    locked.chmod(0)
    try:
        result = dirstat.collect(str(tree))
    finally:
        locked.chmod(0o755)
    assert result["total_files"] == 6
    assert [s["path"] for s in result["skipped"]] == [str(locked)]


def test_collect_missing_dir_raises(tmp_path):
    with pytest.raises(dirstat.DirstatError) as exc:
        dirstat.collect(str(tmp_path / "nope"))
    assert exc.value.code == "not_found"


def test_collect_file_path_raises(tree):
    with pytest.raises(dirstat.DirstatError) as exc:
        dirstat.collect(str(tree / "a.py"))
    assert exc.value.code == "not_a_directory"


# ---- CLI（main）----


def test_main_json_output(tree, capsys):
    assert dirstat.main([str(tree), "--json"]) == 0
    out, err = capsys.readouterr()
    data = json.loads(out)
    assert data["total_files"] == 6
    assert data["path"] == str(tree)
    assert err == ""


def test_main_table_output(tree, capsys):
    assert dirstat.main([str(tree)]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines[0].split() == ["EXT", "FILES", "BYTES"]
    assert lines[1].split() == [".gz", "1", "100"]
    assert any(l.split() == ["(none)", "2", "5"] for l in lines)
    assert lines[-1].split() == ["TOTAL", "6", "120"]


def test_main_missing_dir_json_error(tmp_path, capsys):
    missing = str(tmp_path / "nope")
    assert dirstat.main([missing, "--json"]) == 1
    out, err = capsys.readouterr()
    assert out == ""
    assert json.loads(err) == {
        "error": {"code": "not_found", "message": f"路径不存在: {missing}", "path": missing}
    }


def test_main_missing_dir_plain_error(tmp_path, capsys):
    assert dirstat.main([str(tmp_path / "nope")]) == 1
    out, err = capsys.readouterr()
    assert out == ""
    assert err.startswith("dirstat: error [not_found]:")
    assert "Traceback" not in err


# ---- 真正起子进程，验证脚本调用的契约 ----


def run(*args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], capture_output=True, text=True, encoding="utf-8"
    )


def test_subprocess_json(tree):
    p = run(str(tree), "--json")
    assert p.returncode == 0
    assert json.loads(p.stdout)["total_bytes"] == 120


def test_subprocess_missing_dir(tmp_path):
    p = run(str(tmp_path / "nope"), "--json")
    assert p.returncode == 1
    assert p.stdout == ""
    assert "Traceback" not in p.stderr
    assert json.loads(p.stderr)["error"]["code"] == "not_found"
