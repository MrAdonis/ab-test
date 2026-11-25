"""守卫：send() 的 channel 实参必须字面写成 Channel.<成员>。

渠道名写错（如 'emial'）曾让提醒静默一周没发出去。运行时 send() 会对
非 Channel 值抛错，但只有执行到那一行才触发；这里静态扫全部源码，
没被测试覆盖到的调用点也拦得住。
"""
import ast
import pathlib
import unittest

from notify.send import Channel

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP_DIRS = {"tests", "out", "__pycache__"}


def _violations():
    for path in sorted(ROOT.rglob("*.py")):
        rel = path.relative_to(ROOT)
        if SKIP_DIRS & set(rel.parts) or any(p.startswith(".") for p in rel.parts):
            continue
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            name = func.id if isinstance(func, ast.Name) else getattr(func, "attr", None)
            if name != "send":
                continue
            arg = next((k.value for k in node.keywords if k.arg == "channel"), None)
            if arg is None and len(node.args) >= 3:
                arg = node.args[2]
            if arg is None:
                continue  # 用默认渠道
            ok = (
                isinstance(arg, ast.Attribute)
                and isinstance(arg.value, ast.Name)
                and arg.value.id == "Channel"
                and arg.attr in Channel.__members__
            )
            if not ok:
                yield f"{rel}:{node.lineno}: channel={ast.unparse(arg)}"


class ChannelGuardTest(unittest.TestCase):
    def test_send_calls_use_channel_enum(self):
        bad = list(_violations())
        self.assertFalse(
            bad,
            "send() 的 channel 必须直接写 Channel.<成员>（可选："
            + " / ".join(f"Channel.{m}" for m in Channel.__members__)
            + "），不要传字符串或变量。违规处：\n  "
            + "\n  ".join(bad),
        )
