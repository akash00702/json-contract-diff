import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from contract_diff import compare, read_json, LIMIT

class ContractDiffTests(unittest.TestCase):
    def test_scalar_values_and_key_order_irrelevant(self):
        self.assertEqual(list(compare({"b": 1, "a": "x"}, {"a": "y", "b": 2})), [])

    def test_added_removed_and_type(self):
        old = {"a": [1], "b": False}
        new = {"a": [True], "c": None}
        self.assertEqual(list(compare(old, new)), [
            ["type_changed", "/a/0", "integer", "boolean"],
            ["removed", "/b", "boolean", None], ["added", "/c", None, "null"]])

    def test_pointer_escaping(self):
        self.assertEqual(list(compare({}, {"a/b~c": 3}))[0][1], "/a~1b~0c")

    def test_arrays_are_positional(self):
        self.assertEqual(list(compare([1], [1, 2])), [["added", "/1", None, "integer"]])

    def test_bad_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            for body in ['{"a": 1, "a": 2}', '[NaN]', ' ' * (LIMIT + 1)]:
                path.write_text(body)
                with self.assertRaises(ValueError):
                    read_json(path)

    def test_cli_exit_codes_and_output(self):
        script = str(Path(__file__).with_name("contract_diff.py"))
        with tempfile.TemporaryDirectory() as tmp:
            a, b = (Path(tmp) / name for name in ("a.json", "b.json"))
            a.write_text('{"version": 1}')
            for data, expected in [('{"version": 2}', 0), ('{"version": "2"}', 1), ('{', 2)]:
                b.write_text(data)
                result = subprocess.run([sys.executable, script, str(a), str(b)], capture_output=True, text=True)
                self.assertEqual(result.returncode, expected)
                if expected < 2:
                    self.assertEqual(bool(json.loads(result.stdout)), bool(expected))
