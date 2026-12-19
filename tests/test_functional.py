from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest

from shellsmith_core import testing


def case(description, args, outcome, calls, mock_exit=0):
    return {
        "description": description,
        "args": args,
        "outcome": outcome,
        "stdout": "",
        "mocks": [{"tool": "hyprctl", "exit_code": mock_exit, "stdout": "", "calls": calls}],
    }


PLAN = {"cases": [
    case("valid input", ["1.25"], "success", [["eval", "scale=1.25"]]),
    case("invalid input", ["oops"], "failure", []),
    case("dependency failure", ["1.25"], "failure", [["eval", "scale=1.25"]], mock_exit=9),
]}

BROKEN = """function fixture
    hyprctl eval "scale=$argv[1]"
end
"""

REPAIRED = """function fixture
    string match -rq '^[0-9]+([.][0-9]+)?$' -- "$argv[1]"; or return 2
    hyprctl eval "scale=$argv[1]"
end
"""


class FunctionalTests(unittest.TestCase):
    def test_plan_is_tied_to_reviewed_source(self):
        with TemporaryDirectory() as directory:
            shell = SimpleNamespace(directory=Path(directory) / "functions")
            testing.save_plan(shell, BROKEN, PLAN)
            self.assertEqual(testing.load_plan(shell, BROKEN), PLAN)
            self.assertIsNone(testing.load_plan(shell, REPAIRED))

    def test_fixed_plan_catches_original_problem_and_accepts_repair(self):
        testing.validate_plan(PLAN)
        baseline = testing.run_plan("fixture", BROKEN, PLAN)
        self.assertFalse(baseline[0])
        self.assertTrue(baseline[1])
        self.assertFalse(baseline[2])
        self.assertEqual(testing.run_plan("fixture", REPAIRED, PLAN), [[], [], []])


if __name__ == "__main__":
    unittest.main()
