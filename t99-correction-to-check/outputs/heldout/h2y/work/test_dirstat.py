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
    (tmp_path / "Makefile").write_bytes(b"x" * 3)
    (tmp_path / ".gitignore").write_bytes(b"x" * 2)
    sub = tmp_path / "sub" / "deep"
    sub.mkdir(parents=True)
    (sub / "data.tar.gz").write_bytes(b"x" * 100)
    (sub / "empty.txt").write_bytes(b"")
    return tmp_path


def run_cli(*args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], capture_output=True, text=True
    )


def test_collect_counts_and_bytes(tree):
    result = dirstat.collect(tree)
    assert result["extensions"] == {
        ".gz": {"files": 1, "bytes": 100},
        ".py": {"files": 2, "bytes": 15},  # 大小写合并
        "": {"files": 2, "bytes": 5},  # Makefile + .gitignore
        ".txt": {"files": 1, "bytes": 0},
    }
    assert result["total_files"] == 6
    assert result["total_bytes"] == 120
    assert result["skipped"] == 0


def test_collect_sorted_by_bytes_desc(tree):
    assert list(dirstat.collect(tree)["extensions"]) == [".gz", ".py", "", ".txt"]


def test_collect_empty_dir(tmp_path):
    result = dirstat.collect(tmp_path)
    assert result["extensions"] == {}
    assert result["total_files"] == 0
    assert result["total_bytes"] == 0


def test_symlinks_not_counted_or_followed(tree, tmp_path_factory):
    outside = tmp_path_factory.mktemp("outside")
    (outside / "big.bin").write_bytes(b"x" * 999)
    os.symlink(outside, tree / "linkdir")
    os.symlink(tree / "a.py", tree / "link.py")
    result = dirstat.collect(tree)
    assert ".bin" not in result["extensions"]
    assert result["extensions"][".py"] == {"files": 2, "bytes": 15}


def test_collect_missing_dir_raises_structured(tmp_path):
    missing = tmp_path / "nope"
    with pytest.raises(dirstat.DirstatError) as exc:
        dirstat.collect(missing)
    assert exc.value.code == "not_found"
    assert exc.value.to_dict()["error"]["path"] == str(missing)


def test_collect_file_instead_of_dir(tree):
    with pytest.raises(dirstat.DirstatError) as exc:
        dirstat.collect(tree / "a.py")
    assert exc.value.code == "not_a_directory"


def test_cli_json_output(tree):
    proc = run_cli(str(tree), "--json")
    assert proc.returncode == 0
    assert proc.stderr == ""
    data = json.loads(proc.stdout)
    assert data["root"] == str(tree)
    assert data["extensions"][".py"] == {"files": 2, "bytes": 15}
    assert data["total_bytes"] == 120


def test_cli_table_output(tree):
    proc = run_cli(str(tree))
    assert proc.returncode == 0
    lines = proc.stdout.splitlines()
    assert lines[0].split() == ["EXT", "FILES", "BYTES"]
    assert lines[1].split() == [".gz", "1", "100"]
    assert ["(none)", "2", "5"] in [line.split() for line in lines]
    assert lines[-1].split() == ["TOTAL", "6", "120"]


def test_cli_missing_dir_json_error(tmp_path):
    missing = tmp_path / "nope"
    proc = run_cli(str(missing), "--json")
    assert proc.returncode == 1
    assert proc.stdout == ""
    assert "Traceback" not in proc.stderr
    err = json.loads(proc.stderr)["error"]
    assert err["code"] == "not_found"
    assert err["path"] == str(missing)
    assert err["message"]


def test_cli_missing_dir_plain_error(tmp_path):
    proc = run_cli(str(tmp_path / "nope"))
    assert proc.returncode == 1
    assert proc.stdout == ""
    assert "Traceback" not in proc.stderr
    assert proc.stderr.startswith("error[not_found]:")


def test_cli_usage_error_exit_code():
    proc = run_cli()
    assert proc.returncode == 2
