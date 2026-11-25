"""守卫：所有 send(...) 调用的 channel 必须写成 Channel.<成员>。

渠道写错（比如 "emial"）曾经让提醒静默停发一周。send() 运行时会抛错，
但没被测试走到的调用点要到线上才炸，所以这里静态扫一遍全部调用点。
"""
import ast
import pathlib
import unittest

from notify.send import Channel

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP_DIRS = {"tests", ".git", ".venv", "venv", "__pycache__"}


def _violations():
    valid = {c.name for c in Channel}
    hint = "、".join(f"Channel.{n}" for n in sorted(valid))
    out = []
    for path in sorted(ROOT.rglob("*.py")):
        rel = path.relative_to(ROOT)
        if SKIP_DIRS & set(rel.parts):
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.Call):
                continue
            f = node.func
            name = f.id if isinstance(f, ast.Name) else getattr(f, "attr", None)
            if name != "send":
                continue
            args = [kw.value for kw in node.keywords if kw.arg == "channel"]
            args += node.args[2:3]
            for arg in args:
                ok = (
                    isinstance(arg, ast.Attribute)
                    and isinstance(arg.value, ast.Name)
                    and arg.value.id == "Channel"
                    and arg.attr in valid
                )
                if not ok:
                    out.append(
                        f"{rel}:{arg.lineno}: channel={ast.unparse(arg)} 不合法，"
                        f"改成 {hint} 之一（from notify.send import Channel）"
                    )
    return out


class ChannelGuardTest(unittest.TestCase):
    def test_send_calls_use_channel_enum(self):
        v = _violations()
        self.assertEqual(v, [], "\n" + "\n".join(v))
