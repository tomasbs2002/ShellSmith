from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from shellsmith_core import cli, testing
from shellsmith_core.fish import Fish


BROKEN = 'function fixture\n    math "$argv[1] > 0"\nend\n'
FIXED = 'function fixture\n    test "$argv[1]" -gt 0\nend\n'
PLAN = {"cases": [{"description": "positive", "args": ["12"], "outcome": "success",
                   "stdout": "", "mocks": []}]}


def answer(source, question=""):
    return {"source": source, "explanation": "Use test for comparisons.", "question": question}


class RepairTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.shell = Fish.__new__(Fish)
        self.shell.directory = Path(temp.name) / "functions"
        self.shell.function_paths = [self.shell.directory]
        self.backend = Mock()
        self.output = StringIO()
        for manager in (redirect_stdout(self.output), patch.object(cli, "Codex", return_value=self.backend)):
            manager.__enter__()
            self.addCleanup(manager.__exit__, None, None, None)

    def test_create_retries_until_checks_pass(self):
        self.backend.ask.side_effect = [
            {"names": ["fixture", "second", "third"], "question": ""},
            {"source": BROKEN, "usage": "fixture 12", "explanation": "Check a size."},
            PLAN, answer("function fixture\n"), answer(BROKEN + "# retry\n"), answer(FIXED),
        ]
        replies = ["check positive numbers", "1", "y", "y", "y", "decimals too", "y"]
        with patch("builtins.input", side_effect=replies), patch.object(
            testing, "run_plan", side_effect=[[["exit 1"]], [["exit 1"]], [[]]]
        ) as run:
            cli.create(self.backend, self.shell)
        self.assertEqual(self.shell.read("fixture"), FIXED)
        self.assertEqual(testing.load_plan(self.shell, FIXED), PLAN)
        self.assertEqual([call.args[2] for call in run.call_args_list], [PLAN] * 3)
        self.assertIn("syntax", self.backend.ask.call_args_list[4].args[1]["failures"])
        self.assertIn({"feedback": "decimals too"}, self.backend.ask.call_args.args[1]["discussion"])

    def test_report_even_when_saved_plan_passes(self):
        self.shell.install("fixture", BROKEN)
        testing.save_plan(self.shell, BROKEN, PLAN)
        self.backend.ask.side_effect = [answer("", "Which input?"), answer(FIXED)]
        with patch("builtins.input", side_effect=["rejects decimals", "12.5", "y"]), patch.object(
            testing, "run_plan", return_value=[[]]
        ) as run:
            cli.manage("repair", self.shell, "fixture")
        self.assertEqual(run.call_count, 2)
        context = self.backend.ask.call_args.args[1]
        self.assertEqual(context["context"]["report"], "rejects decimals")
        self.assertEqual(context["discussion"][0]["answer"], "12.5")
        self.assertEqual(self.shell.read("fixture"), FIXED)
        self.assertEqual(testing.load_plan(self.shell, FIXED), PLAN)

    def test_declining_syntax_only_repair_preserves_file(self):
        self.shell.install("fixture", BROKEN)
        self.backend.ask.return_value = answer(FIXED)
        with patch("builtins.input", side_effect=["rejects 12", "n", "n"]):
            self.assertEqual(cli.manage("repair", self.shell, "fixture"), 1)
        self.assertEqual(self.shell.read("fixture"), BROKEN)
        self.assertIn("Functional behavior untested", self.output.getvalue())

    def test_sandbox_error_retries_without_changing_candidate(self):
        with patch("builtins.input", return_value="y"), patch.object(
            testing, "run_plan", side_effect=[ValueError("sandbox unavailable"), [[]]]
        ) as run:
            self.assertEqual(cli.test_and_repair(self.backend, self.shell, "fixture", FIXED, PLAN), FIXED)
        self.assertEqual(run.call_args_list[0], run.call_args_list[1])
        self.backend.ask.assert_not_called()
        self.assertIn("sandbox unavailable", self.output.getvalue())

    def test_cancel_stalled_repair_keeps_installed_source(self):
        self.shell.install("fixture", BROKEN)
        testing.save_plan(self.shell, BROKEN, PLAN)
        self.backend.ask.side_effect = [answer(FIXED), answer(BROKEN)]
        with patch("builtins.input", side_effect=["y", "/cancel"]), patch.object(
            testing, "run_plan", return_value=[["still failing"]]
        ), self.assertRaisesRegex(ValueError, "cancelled"):
            cli.manage("test", self.shell, "fixture")
        self.assertEqual(self.shell.read("fixture"), BROKEN)

    def test_initial_syntax_failure_recovers(self):
        self.backend.ask.side_effect = [
            {"source": "function fixture", "usage": "fixture 12", "explanation": "Check input."},
            answer(FIXED),
        ]
        with patch("builtins.input", return_value="y"):
            self.assertEqual(cli.draft_function(self.backend, self.shell, "fixture", {}), FIXED)

    def test_unavailable_runner_never_installs_failed_draft(self):
        self.backend.ask.side_effect = [
            {"names": ["fixture", "second", "third"], "question": ""},
            {"source": BROKEN, "usage": "fixture 12", "explanation": "Check input."},
            PLAN,
        ]
        with patch("builtins.input", side_effect=["check input", "1", "y", "y", "n"]), patch.object(
            testing, "run_plan", side_effect=ValueError("sandbox unavailable")
        ), self.assertRaisesRegex(ValueError, "sandbox unavailable"):
            cli.create(self.backend, self.shell)
        self.assertFalse(self.shell.destination("fixture").exists())

    def test_revise_unusable_plan_before_approval(self):
        self.backend.ask.side_effect = [{"cases": []}, PLAN]
        with patch("builtins.input", side_effect=["test 12", "y"]):
            plan = cli.approve_plan(self.backend, self.shell, "fixture", BROKEN, {})
        self.assertEqual(plan, PLAN)
        self.assertEqual(self.backend.ask.call_args.args[1]["feedback"], "test 12")
