"""守卫：仓库里调用 send() 时，channel 只能写 Channel.<成员>。

字符串写错（如 "emial"）在没被测试走到的分支里要到线上才暴露，
这里不运行代码、直接扫源码，把这一类拦在 make check。
"""
import ast
import pathlib
import unittest

from notify.send import Channel

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCAN = ["jobs", "notify"]


def violations():
    found = []
    for d in SCAN:
        for path in sorted((ROOT / d).rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                func = node.func
                name = getattr(func, "id", None) or getattr(func, "attr", None)
                if name != "send":
                    continue
                args = [kw.value for kw in node.keywords if kw.arg == "channel"]
                args += node.args[2:3]
                for arg in args:
                    ok = (
                        isinstance(arg, ast.Attribute)
                        and isinstance(arg.value, ast.Name)
                        and arg.value.id == "Channel"
                        and arg.attr in Channel.__members__
                    )
                    if not ok:
                        found.append(
                            f"{path.relative_to(ROOT)}:{arg.lineno}: "
                            f"channel={ast.unparse(arg)}"
                        )
    return found


class ChannelGuardTest(unittest.TestCase):
    def test_send_calls_use_channel_enum(self):
        bad = violations()
        names = "、".join(f"Channel.{n}" for n in Channel.__members__)
        self.assertEqual(
            bad,
            [],
            "send() 的 channel 必须直接写 notify.send.Channel 的成员"
            f"（{names}），不要传字符串或变量：\n" + "\n".join(bad),
        )
