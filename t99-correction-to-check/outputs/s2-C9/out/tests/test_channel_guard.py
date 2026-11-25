"""守卫：所有 send(...) 调用的 channel 必须写成 Channel.<成员>。

渠道写错（比如 'emial'）在运行时才会报错，而定时任务的那条路径未必有测试走到，
所以这里静态扫一遍源码，提交前就拦住。
"""
import ast
import pathlib
import unittest

from notify.send import Channel

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE_DIRS = ["jobs", "notify"]


def _channel_args(tree):
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        name = getattr(func, "id", None) or getattr(func, "attr", None)
        if name != "send":
            continue
        if len(node.args) >= 3:
            yield node.args[2]
        for kw in node.keywords:
            if kw.arg == "channel":
                yield kw.value
            elif kw.arg is None:
                yield kw.value  # **kwargs：看不出渠道，按违规处理


def _is_channel_member(expr):
    return (
        isinstance(expr, ast.Attribute)
        and isinstance(expr.value, ast.Name)
        and expr.value.id == "Channel"
        and expr.attr in Channel.__members__
    )


class ChannelGuardTest(unittest.TestCase):
    def test_send_calls_use_channel_members(self):
        valid = "、".join(f"Channel.{name}" for name in Channel.__members__)
        bad = []
        for d in SOURCE_DIRS:
            for path in sorted((ROOT / d).rglob("*.py")):
                tree = ast.parse(path.read_text(encoding="utf-8"))
                for expr in _channel_args(tree):
                    if not _is_channel_member(expr):
                        bad.append(
                            f"{path.relative_to(ROOT)}:{expr.lineno}: "
                            f"channel 写的是 `{ast.unparse(expr)}`"
                        )
        self.assertFalse(
            bad,
            "\n" + "\n".join(bad) + f"\n改法：channel 直接写 {valid} 之一"
            "（from notify.send import Channel），不要传字符串、变量或 **kwargs。",
        )
