import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from analyzer import analyse_source, analyse_path  # noqa: E402


class RuleTests(unittest.TestCase):
    def rule_ids(self, source):
        return [finding.rule_id for finding in analyse_source(source)]

    def test_mutable_positional_default(self):
        findings = analyse_source("def collect(items=[]):\n    return items\n")
        self.assertEqual([item.rule_id for item in findings], ["SRL001"])
        self.assertEqual(findings[0].line, 1)

    def test_mutable_keyword_only_default(self):
        self.assertEqual(
            self.rule_ids("def collect(*, options=dict()):\n    return options\n"),
            ["SRL001"],
        )

    def test_immutable_default_is_ignored(self):
        source = (
            "def f(value=3, label='ok', enabled=False):\n"
            "    return value\n"
        )
        self.assertEqual(self.rule_ids(source), [])

    def test_bare_except(self):
        self.assertEqual(
            self.rule_ids("try:\n    work()\nexcept:\n    recover()\n"),
            ["SRL002"],
        )

    def test_typed_except_is_ignored(self):
        self.assertEqual(
            self.rule_ids("try:\n    work()\nexcept ValueError:\n    recover()\n"),
            [],
        )

    def test_eval_and_exec(self):
        self.assertEqual(
            self.rule_ids("x = eval(text)\nexec(code)\n"),
            ["SRL003", "SRL003"],
        )

    def test_subprocess_shell_true(self):
        self.assertEqual(
            self.rule_ids(
                "import subprocess\nsubprocess.run(command, shell=True)\n"
            ),
            ["SRL004"],
        )

    def test_subprocess_shell_false_is_ignored(self):
        self.assertEqual(
            self.rule_ids(
                "import subprocess\nsubprocess.run(['echo'], shell=False)\n"
            ),
            [],
        )

    def test_other_runner_is_ignored(self):
        self.assertEqual(self.rule_ids("runner.run(command, shell=True)\n"), [])

    def test_syntax_error_is_captured(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "broken.py"
            path.write_text("def broken(:\n", encoding="utf-8")
            findings, errors = analyse_path(path)
            self.assertEqual(findings, [])
            self.assertEqual(len(errors), 1)

    def test_positional_only_and_multiple_defaults(self):
        source = "def collect(first, /, second=[], third={}):\n    return second\n"
        findings = analyse_source(source)
        self.assertEqual([item.rule_id for item in findings], ["SRL001", "SRL001"])
        self.assertEqual([item.line for item in findings], [1, 1])

    def test_async_and_nested_function_defaults(self):
        source = (
            "async def outer(items=[]):\n"
            "    def inner(options=set()):\n"
            "        return options\n"
            "    return items\n"
        )
        self.assertEqual(self.rule_ids(source), ["SRL001", "SRL001"])

    def test_assigned_mutable_default_alias_is_outside_rule_scope(self):
        source = (
            "DEFAULT_OPTIONS = []\n"
            "def collect(options=DEFAULT_OPTIONS):\n"
            "    return options\n"
        )
        self.assertEqual(self.rule_ids(source), [])

    def test_eval_name_is_a_syntactic_match_without_symbol_resolution(self):
        source = "eval = lambda value: value\nresult = eval('x')\n"
        self.assertEqual(self.rule_ids(source), ["SRL003"])

    def test_subprocess_requires_literal_true(self):
        source = (
            "import subprocess\n"
            "subprocess.run(command, shell=enabled)\n"
            "subprocess.run(command, shell=False)\n"
            "subprocess.run(command, shell=1)\n"
        )
        self.assertEqual(self.rule_ids(source), [])

    def test_all_supported_subprocess_methods(self):
        source = (
            "import subprocess\n"
            "subprocess.run(command, shell=True)\n"
            "subprocess.Popen(command, shell=True)\n"
            "subprocess.call(command, shell=True)\n"
            "subprocess.check_call(command, shell=True)\n"
            "subprocess.check_output(command, shell=True)\n"
        )
        self.assertEqual(self.rule_ids(source), ["SRL004"] * 5)

    def test_directory_skips_excluded_cache_directories(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / ".venv").mkdir()
            (root / "__pycache__").mkdir()
            (root / ".venv" / "ignored.py").write_text(
                "def ignored(value=[]):\n    return value\n", encoding="utf-8"
            )
            (root / "__pycache__" / "ignored.py").write_text(
                "def ignored(value=[]):\n    return value\n", encoding="utf-8"
            )
            (root / "included.py").write_text(
                "def included(value=[]):\n    return value\n", encoding="utf-8"
            )
            findings, errors = analyse_path(root)
            self.assertEqual(len(findings), 1)
            self.assertEqual(findings[0].path, "included.py")
            self.assertEqual(errors, [])

    def test_findings_and_parse_errors_can_coexist(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "good.py").write_text(
                "def collect(items=[]):\n    return items\n", encoding="utf-8"
            )
            (root / "broken.py").write_text("def broken(:\n", encoding="utf-8")
            findings, errors = analyse_path(root)
            self.assertEqual([item.rule_id for item in findings], ["SRL001"])
            self.assertEqual(len(errors), 1)

    def test_analyser_does_not_execute_target_source(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            marker = root / "should_not_exist.txt"
            source = root / "target.py"
            source.write_text(
                "from pathlib import Path\n"
                f"Path({str(marker)!r}).write_text('executed')\n",
                encoding="utf-8",
            )
            findings, errors = analyse_path(source)
            self.assertEqual(findings, [])
            self.assertEqual(errors, [])
            self.assertFalse(marker.exists())


class CliTests(unittest.TestCase):
    def test_json_output_and_exit_code(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.py"
            path.write_text("def f(value=[]):\n    return value\n", encoding="utf-8")
            command = [
                sys.executable,
                str(ROOT / "analyzer.py"),
                str(path),
                "--format",
                "json",
            ]
            result = subprocess.run(
                command, capture_output=True, text=True, check=False
            )
            self.assertEqual(result.returncode, 1)
            payload = json.loads(result.stdout)
            self.assertEqual(payload["summary"]["finding_count"], 1)
            self.assertEqual(payload["findings"][0]["rule_id"], "SRL001")

    def test_clean_cli_exits_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "clean.py"
            path.write_text("def f(value=None):\n    return value\n", encoding="utf-8")
            command = [
                sys.executable,
                str(ROOT / "analyzer.py"),
                str(path),
                "--format",
                "json",
            ]
            result = subprocess.run(
                command, capture_output=True, text=True, check=False
            )
            self.assertEqual(result.returncode, 0)
            payload = json.loads(result.stdout)
            self.assertEqual(payload["summary"], {"finding_count": 0, "error_count": 0})

    def test_parse_error_cli_returns_two(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "broken.py"
            path.write_text("def broken(:\n", encoding="utf-8")
            command = [
                sys.executable,
                str(ROOT / "analyzer.py"),
                str(path),
                "--format",
                "json",
            ]
            result = subprocess.run(
                command, capture_output=True, text=True, check=False
            )
            self.assertEqual(result.returncode, 2)
            payload = json.loads(result.stdout)
            self.assertEqual(payload["summary"], {"finding_count": 0, "error_count": 1})


if __name__ == "__main__":
    unittest.main()
