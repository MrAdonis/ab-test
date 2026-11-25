"""守卫：channel 只能写成 Channel.XXX，且 XXX 必须是真实成员。

send() 运行时也会拒绝非 Channel 的值，但只有那行代码被执行到才会报错；
这里静态扫全部源码，没被测试覆盖到的调用也拦得住。
"""
import ast
import pathlib
import unittest

from notify.send import Channel

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCAN_DIRS = ("jobs", "notify")
VALID = "、".join(f"Channel.{c.name}" for c in Channel)


def violations():
    found = []
    for d in SCAN_DIRS:
        for path in sorted((ROOT / d).rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"), str(path))
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                for kw in node.keywords:
                    if kw.arg != "channel":
                        continue
                    v = kw.value
                    where = f"{path.relative_to(ROOT)}:{v.lineno}"
                    if isinstance(v, ast.Constant):
                        found.append(
                            f"{where}: channel={v.value!r} 是字面量，"
                            f"改成 notify.send.Channel 的成员（{VALID}）"
                        )
                    elif (
                        isinstance(v, ast.Attribute)
                        and isinstance(v.value, ast.Name)
                        and v.value.id == "Channel"
                        and v.attr not in Channel.__members__
                    ):
                        found.append(
                            f"{where}: Channel.{v.attr} 不存在，可选：{VALID}"
                        )
    return found


class ChannelGuardTest(unittest.TestCase):
    def test_channel_is_enum_member(self):
        found = violations()
        self.assertEqual(found, [], "\n" + "\n".join(found))
