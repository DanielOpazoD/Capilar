"""La adaptación posterior al sello sólo cambia el extractor, nunca la decisión."""

import ast
from pathlib import Path
import unittest

ROOT = Path(__file__).parent


def method(name):
    tree = ast.parse((ROOT / name).read_text())
    result = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.FunctionDef) and node.name == "analyze"
    ]
    assert len(result) == 1
    return result[0]


class Contract(unittest.TestCase):
    def test_same_decision(self):
        original = method("lector142.py")
        fixed = method("local142.py")
        # Normalizar el nombre de la función de entrada, el import local y
        # el temporal z del código original.
        self.assertEqual(fixed.body[0].value.func.id, "registered")
        fixed.body[0].value.func.id = "observe"
        imp = fixed.body.pop(-3)
        self.assertEqual(ast.unparse(imp), "from inferir140 import infer")
        expr = original.body.pop(-3)
        self.assertEqual(ast.unparse(expr), "z = infer(x, True, False)")
        original.body[-2].value.args[3] = expr.value
        self.assertEqual(ast.dump(original), ast.dump(fixed))

    def test_tracker_only(self):
        tree = ast.parse((ROOT / "local142.py").read_text())
        registration = next(
            x
            for x in tree.body
            if isinstance(x, ast.FunctionDef) and x.name == "registered"
        )
        functions = [
            ast.unparse(x.func)
            for x in ast.walk(registration)
            if isinstance(x, ast.Call)
        ]
        self.assertEqual(
            sorted(functions),
            sorted(
                [
                    "engine",
                    "decode",
                    "segment",
                    "isinstance",
                    "run",
                    "points",
                    "isinstance",
                    "extract",
                ]
            ),
        )


if __name__ == "__main__":
    unittest.main()
