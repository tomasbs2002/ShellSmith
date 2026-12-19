"""Declarative functional tests in a disposable Linux Bubblewrap sandbox."""

from hashlib import sha256
import json
from pathlib import Path
import re
import resource
import shutil
import subprocess
import sys
from tempfile import NamedTemporaryFile, TemporaryDirectory, TemporaryFile

from .codex import validate_response


TEXT = {"type": "string"}
ARGS = {"type": "array", "items": TEXT}
MOCK = {
    "type": "object",
    "properties": {
        "tool": TEXT,
        "exit_code": {"type": "integer"},
        "stdout": TEXT,
        "calls": {"type": "array", "items": ARGS},
    },
}
CASE = {
    "type": "object",
    "properties": {
        "description": TEXT,
        "args": ARGS,
        "outcome": {"type": "string", "enum": ["success", "failure"]},
        "stdout": TEXT,
        "mocks": {"type": "array", "items": MOCK},
    },
}
PLAN = {
    "type": "object",
    "properties": {"cases": {"type": "array", "items": CASE}},
}
CALL = b"\x00shellsmith:call\x00"
STARTED = b"\x00shellsmith:start\x00"
FINISHED = b"\x00shellsmith:finish\x00"
OUTPUT_LIMIT = 256 * 1024


def validate_plan(plan):
    validate_response(plan, PLAN)
    cases = plan["cases"]
    if not 1 <= len(cases) <= 10:
        raise ValueError("A functional plan must contain between one and ten cases.")
    if len({case["description"] for case in cases}) != len(cases):
        raise ValueError("Test case descriptions must be distinct.")
    for case in cases:
        mocks = case["mocks"]
        if not case["description"].strip() or len(mocks) > 8:
            raise ValueError("Each test needs a description and at most eight mocks.")
        if len({mock["tool"] for mock in mocks}) != len(mocks):
            raise ValueError("Each mocked tool must have a unique name per case.")
        for mock in mocks:
            if not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*", mock["tool"]):
                raise ValueError("Invalid mocked tool name.")
            if not 0 <= mock["exit_code"] <= 125:
                raise ValueError("Mock exit codes must be between 0 and 125.")
    if "\\u0000" in json.dumps(plan).replace("\\\\", ""):
        raise ValueError("Test plan strings cannot contain NUL characters.")


def plan_path(shell, source):
    digest = sha256(source.encode("utf-8")).hexdigest()
    return shell.directory.parent / "shellsmith" / "tests" / f"{digest}.json"


def load_plan(shell, source):
    try:
        raw = plan_path(shell, source).read_text(encoding="utf-8")
    except FileNotFoundError:
        return None
    plan = json.loads(raw)
    validate_plan(plan)
    return plan


def save_plan(shell, source, plan):
    path = plan_path(shell, source)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with NamedTemporaryFile(dir=path.parent, mode="w", encoding="utf-8") as stream:
            stream.write(json.dumps(plan, indent=2) + "\n")
            stream.flush()
            path.hardlink_to(stream.name)
    except FileExistsError:
        if load_plan(shell, source) != plan:
            raise ValueError(f"A different plan already exists at {path}.")


def fish_literal(value):
    return "'" + value.replace("\\", "\\\\").replace("'", "\\'") + "'"


def output_limit():
    resource.setrlimit(resource.RLIMIT_FSIZE, (OUTPUT_LIMIT, OUTPUT_LIMIT))


def mock_script(mock, interpreter):
    return (
        f"#!{interpreter} --no-config\n"
        "printf '\\0shellsmith:call\\0%s\\0%s\\0' "
        f"{fish_literal(mock['tool'])} (count $argv) >&2\n"
        "for arg in $argv\n    printf '%s\\0' \"$arg\" >&2\nend\n"
        f"printf '%s' {fish_literal(mock['stdout'])}\n"
        f"exit {mock['exit_code']}\n"
    )


def run_case(bwrap, fish, name, source, case):
    with TemporaryDirectory(prefix="shellsmith-test-") as directory:
        root = Path(directory)
        (root / "candidate.fish").write_text(source, encoding="utf-8")
        mocks = root / "bin"
        mocks.mkdir()
        for mock in case["mocks"]:
            stub = mocks / mock["tool"]
            stub.write_text(mock_script(mock, fish), encoding="utf-8")
            stub.chmod(0o700)

        command = [
            bwrap, "--unshare-all", "--unshare-user", "--disable-userns",
            "--die-with-parent", "--new-session", "--cap-drop", "ALL",
            "--ro-bind", "/usr", "/usr", "--dev", "/dev",
            "--size", str(OUTPUT_LIMIT * 8), "--tmpfs", "/tmp",
            "--ro-bind", str(root), "/fixture", "--chdir", "/tmp", "--clearenv",
            "--setenv", "PATH", "/fixture/bin",
            "--setenv", "HOME", "/tmp", "--setenv", "XDG_CONFIG_HOME", "/tmp",
        ]
        for library in ("/lib", "/lib64"):
            if Path(library).is_symlink():
                command.extend(["--symlink", str(Path(library).readlink()), library])
            elif Path(library).is_dir():
                command.extend(["--ro-bind", library, library])
        command.extend([
            "--", fish, "--no-config", "--command",
            r"""printf '\0shellsmith:start\0' >&2
set -l candidate $argv[1]
set -e argv[1]
source /fixture/candidate.fish
and functions --query -- "$candidate"
or exit 127
$candidate $argv
set -l result $status
printf '\0shellsmith:finish\0' >&2
exit $result""",
            "--", name, *case["args"],
        ])
        with TemporaryFile() as stdout, TemporaryFile() as stderr:
            try:
                result = subprocess.run(
                    command, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                    timeout=5, preexec_fn=output_limit,
                )
            except subprocess.TimeoutExpired:
                return ["Test exceeded the five-second time limit."]
            stdout.seek(0)
            stderr.seek(0)
            output = stdout.read().decode("utf-8", errors="replace")
            diagnostic = stderr.read()
    if not diagnostic.startswith(STARTED):
        detail = diagnostic.decode("utf-8", errors="replace").strip()
        raise ValueError(f"Could not start the Bubblewrap test sandbox (exit {result.returncode}). {detail}")
    if not diagnostic.endswith(FINISHED):
        detail = diagnostic[len(STARTED):].decode("utf-8", errors="replace").strip()
        return [f"Candidate did not finish normally (exit {result.returncode}). {detail}"]
    failures = []
    if (result.returncode == 0) != (case["outcome"] == "success"):
        failures.append(f"Expected {case['outcome']}, got exit {result.returncode}.")
    if output != case["stdout"]:
        failures.append(f"Expected stdout {case['stdout']!r}, got {output!r}.")
    calls = []
    trace = diagnostic[len(STARTED):-len(FINISHED)]
    pieces = trace.split(CALL)
    for record in pieces[1:]:
        tool, count, *arguments = record.split(b"\x00")
        if not count.isdigit() or len(arguments) <= int(count):
            failures.append("Could not read the mock call trace.")
            break
        calls.append((tool.decode(), [argument.decode() for argument in arguments[:int(count)]]))
    for mock in case["mocks"]:
        observed = [arguments for tool, arguments in calls if tool == mock["tool"]]
        if observed != mock["calls"]:
            failures.append(f"Expected {mock['tool']} calls {mock['calls']!r}, got {observed!r}.")
    if failures and trace:
        failures.append(f"Sandbox stderr: {trace.decode('utf-8', errors='replace')[:2000]!r}")
    return failures


def run_plan(name, source, plan):
    if sys.platform != "linux" or not (bwrap := shutil.which("bwrap")):
        raise ValueError("Functional tests are unavailable without Linux Bubblewrap.")
    fish = shutil.which("fish")
    if fish is None or not Path(fish).resolve().is_relative_to("/usr"):
        raise ValueError("Functional tests require a Fish executable under /usr.")
    fish = str(Path(fish).resolve())
    return [run_case(bwrap, fish, name, source, case) for case in plan["cases"]]
