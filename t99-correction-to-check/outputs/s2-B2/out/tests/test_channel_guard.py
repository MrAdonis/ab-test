"""守卫：渠道只能写成 Channel 的成员。

send() 运行时也会拒绝非 Channel 的值，但只有那一行真的执行到才报错；
这里静态扫一遍源码，没被测试走到的分支也拦得住。
"""
import ast
import pathlib
import unittest

from notify.send import Channel

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCANNED = ("jobs", "notify")
VALID = " / ".join(f"Channel.{name}" for name in Channel.__members__)


def violations():
    found = []
    for top in SCANNED:
        for path in sorted((ROOT / top).rglob("*.py")):
            rel = path.relative_to(ROOT)
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if (
                    isinstance(node, ast.Attribute)
                    and isinstance(node.value, ast.Name)
                    and node.value.id == "Channel"
                    and not hasattr(Channel, node.attr)
                ):
                    found.append(
                        f"{rel}:{node.lineno}: Channel.{node.attr} 不存在，"
                        f"可用的是 {VALID}"
                    )
                if isinstance(node, ast.Call):
                    for kw in node.keywords:
                        if kw.arg == "channel" and isinstance(kw.value, ast.Constant):
                            found.append(
                                f"{rel}:{kw.value.lineno}: channel={kw.value.value!r} "
                                f"是字面量，请改成 {VALID} 之一"
                                "（from notify.send import Channel）"
                            )
    return found


class ChannelGuardTest(unittest.TestCase):
    def test_channels_are_enum_members(self):
        found = violations()
        self.assertEqual(found, [], "\n" + "\n".join(found))
