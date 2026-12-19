"""Interactive creation workflow."""

import argparse
from difflib import unified_diff
import json
import re
import subprocess
import sys
import unicodedata

from .codex import Codex
from .fish import Fish
from . import testing


NAME = re.compile(r"[a-zA-Z][a-zA-Z0-9_-]*")
STRING = {"type": "string"}


def display(text):
    """Keep generated text from sending terminal control sequences."""
    return "".join(
        char if char in "\n\t" or not unicodedata.category(char).startswith("C")
        else ascii(char)[1:-1]
        for char in text
    )


def choose_name(shell, suggestions):
    if (
        len(suggestions) != 3
        or len(set(suggestions)) != 3
        or any(not NAME.fullmatch(name) for name in suggestions)
    ):
        raise ValueError("Expected three distinct, valid command names from Codex.")
    for index, name in enumerate(suggestions, start=1):
        status = " (in use)" if shell.conflicts(name) else ""
        print(f"{index}. {name}{status}")
    print("4. Enter a custom name")
    while True:
        choice = input("Choose a name [1-4] ").strip()
        if choice in ("1", "2", "3"):
            name = suggestions[int(choice) - 1]
        elif choice == "4":
            name = input("Custom name > ").strip()
        else:
            print("Enter a number from 1 to 4.")
            continue
        if not NAME.fullmatch(name):
            print("Start with a letter and use only ASCII letters, digits, hyphens, or underscores.")
        elif shell.conflicts(name):
            print(f"{name} is already in use.")
        else:
            return name


def confirm(prompt):
    return input(f"{prompt} [y/N] ").strip().lower() in ("y", "yes")


def draft_function(backend, shell, name, context):
    draft = backend.ask(
        "Return the raw source of a single function with the exact selected name. "
        "Do not include Markdown fences or executable statements outside the function. "
        "Include a brief explanation and concrete usage examples in their own fields.",
        context | {"name": name},
        {"source": STRING, "explanation": STRING, "usage": STRING},
    )
    if any(not value.strip() for value in draft.values()):
        raise ValueError("Codex returned an incomplete draft.")
    source = draft["source"].rstrip("\n") + "\n"
    shell.validate(source)
    print(f"\nDraft for {display(name)}\n\n{display(source)}")
    print(display(draft["explanation"]))
    print(f"\nUsage\n{display(draft['usage'])}")
    print(f"\n{shell.language} syntax passed. Functional behavior untested.")
    return source


def approve_plan(backend, shell, name, source, context):
    plan = backend.ask(
        "Propose a small functional test plan from the requested behavior, including relevant "
        "invalid-input and dependency-failure cases. Do not bless defects in the current source. "
        "Tests only run the selected function with literal args and can assert success or failure, "
        "exact stdout, and exact argument vectors for calls to mocked tools. Mock stdout and exit "
        "code supply the dependency's response. Use an empty calls array to verify a tool is not called. "
        "Use the minimum mocks needed and never invoke real services. Return no cases if these primitives "
        "cannot exercise meaningful behavior.",
        context | {"name": name, "source": source, "shell": shell.language},
        testing.PLAN["properties"],
    )
    if not plan["cases"]:
        print("No suitable isolated functional tests were proposed.")
        return None
    testing.validate_plan(plan)
    print("\nProposed functional tests")
    print(display(json.dumps(plan, indent=2, ensure_ascii=False)))
    return plan if confirm("Approve this plan and run it in the sandbox?") else None


def test_and_repair(backend, shell, name, original, plan):
    source = original
    for attempt in range(2):
        try:
            shell.validate(source, capture_errors=True)
        except subprocess.CalledProcessError as error:
            detail = error.stderr.strip() or str(error)
            print(f"FAIL Fish syntax\n{display(detail)}")
            failures = {"syntax": detail}
        else:
            print("Fish syntax passed.")
            failures = {}
            for case, errors in zip(plan["cases"], testing.run_plan(name, source, plan)):
                print(f"{'FAIL' if errors else 'PASS'} {display(case['description'])}")
                if errors:
                    failures[case["description"]] = errors
                    for error in errors:
                        print(f"  {display(error)}")
        if not failures:
            print("Approved functional tests passed in isolation. Live behavior untested.")
            return source
        if attempt or not confirm("Ask Codex to draft a repair and rerun the same tests?"):
            raise ValueError("The approved tests did not pass.")
        repair = backend.ask(
            "Repair the function using the fixed test plan and failure details. "
            "Return only the complete Fish source in the source field. Keep the exact function name "
            "and address the underlying behavior. Do not modify, bypass, or detect the test harness.",
            {"name": name, "source": source, "plan": plan, "failures": failures},
            {"source": STRING},
        )
        source = repair["source"].rstrip("\n") + "\n"
        if not source.strip():
            raise ValueError("Codex returned an empty repair.")
        print(display("".join(unified_diff(
            original.splitlines(keepends=True), source.splitlines(keepends=True),
            fromfile=f"{name}.fish (original)", tofile=f"{name}.fish (repair)",
        ))), end="")
    raise ValueError("The approved tests did not pass.")


def create(backend, shell):
    request = input("What should the command do? > ").strip()
    if not request:
        raise ValueError("Enter a description of the command.")
    context = {"shell": shell.language, "request": request, "clarifications": []}
    while True:
        plan = backend.ask(
            "If essential behavior is ambiguous, return one concise question and an empty names list. "
            "Otherwise return an empty question and three distinct memorable command names. "
            "Names must start with an ASCII letter and contain only ASCII letters, digits, hyphens, or underscores.",
            context,
            {"question": STRING, "names": {"type": "array", "items": STRING}},
        )
        question = plan["question"].strip()
        if not question:
            break
        reply = input(f"{display(question)} > ").strip()
        if not reply:
            raise ValueError("The clarification requires an answer.")
        context["clarifications"].append({"question": question, "answer": reply})

    name = choose_name(shell, plan["names"])
    source = draft_function(backend, shell, name, context)
    test_plan = None
    if confirm("Propose isolated functional tests before installation?"):
        test_plan = approve_plan(backend, shell, name, source, context)
        if test_plan:
            source = test_and_repair(backend, shell, name, source, test_plan)
    if not confirm(f"Install to {display(str(shell.destination(name)))}?"):
        print("Installation cancelled.")
        return
    if shell.conflicts(name):
        raise ValueError(f"{name} became unavailable before installation.")
    print(f"Installed {display(str(shell.install(name, source)))}")
    if test_plan:
        testing.save_plan(shell, source, test_plan)


def manage(command, shell, name, new_name=None, syntax_only=False):
    if not name or "/" in name or name in (".", "..") or any(
        unicodedata.category(char).startswith("C") for char in name
    ):
        raise ValueError("Enter a function name, without a directory path.")
    source = shell.read(name)
    path = display(str(shell.destination(name)))
    if command == "show":
        print(display(source), end="" if source.endswith("\n") else "\n")
    elif command == "test":
        if syntax_only:
            shell.validate(source)
            print(f"{shell.language} syntax passed. Functional behavior untested.")
            return
        backend = Codex()
        plan = testing.load_plan(shell, source)
        if plan is None:
            if not confirm("Ask Codex to propose functional tests for this function?"):
                shell.validate(source)
                print(f"{shell.language} syntax passed. Functional behavior untested.")
                return
            plan = approve_plan(backend, shell, name, source, {})
            if plan is None:
                shell.validate(source)
                print(f"{shell.language} syntax passed. Functional behavior untested.")
                return
            testing.save_plan(shell, source, plan)
        repaired = test_and_repair(backend, shell, name, source, plan)
        if repaired != source and confirm(f"Replace {path} with the tested repair?"):
            shell.replace(name, source, repaired)
            testing.save_plan(shell, repaired, plan)
            print(f"Updated {path}")
        elif repaired != source:
            print("Repair discarded. The installed function still fails the approved tests.")
            return 1
    elif command == "delete":
        if confirm(f"Delete {path}?"):
            shell.check_unchanged(name, source)
            shell.destination(name).unlink()
            print(f"Deleted {path}")
        else:
            print("Deletion cancelled.")
    elif command == "rename":
        rename(shell, name, new_name, source)
    elif command == "explain":
        explanation = Codex().ask(
            "Explain the existing function. Describe its arguments, side effects and usage. "
            "Distinguish conclusions from reading the source from behavior that would require testing.",
            {"shell": shell.language, "name": name, "source": source},
            {"explanation": STRING},
        )
        if not explanation["explanation"].strip():
            raise ValueError("Codex returned an empty explanation.")
        print(display(explanation["explanation"]))
    elif command == "edit":
        request = input("What should change? > ").strip()
        if not request:
            raise ValueError("Enter a description of the change.")
        updated = draft_function(
            Codex(), shell, name, {"shell": shell.language, "request": request, "existing_source": source},
        )
        if confirm(f"Replace {path}?"):
            shell.replace(name, source, updated)
            print(f"Updated {path}")
        else:
            print("Edit cancelled.")


def rename(shell, name, new_name, source):
    new_name = new_name or input("New name > ").strip()
    if not NAME.fullmatch(new_name):
        raise ValueError("Start with a letter and use only ASCII letters, digits, hyphens, or underscores.")
    if shell.conflicts(new_name):
        raise ValueError(f"{new_name} is already in use.")
    updated = shell.renamed_source(name, new_name, source)
    shell.validate(updated)
    print(display(updated), end="" if updated.endswith("\n") else "\n")
    print("Rename updates the declaration and filename. Review any references to the old name.")
    print(f"{shell.language} syntax passed. Functional behavior untested.")
    if not confirm(f"Rename {display(name)} to {new_name}?"):
        print("Rename cancelled.")
        return
    shell.check_unchanged(name, source)
    if shell.conflicts(new_name):
        raise ValueError(f"{new_name} became unavailable before installation.")
    new_path = shell.install(new_name, updated)
    try:
        shell.check_unchanged(name, source)
        shell.destination(name).unlink()
    except (OSError, ValueError) as error:
        raise ValueError(
            f"Created {display(str(new_path))}, but could not remove the original: {error}"
        ) from error
    print(f"Renamed {display(name)} to {new_name}")


def main():
    parser = argparse.ArgumentParser(prog="shellsmith", description="Create and manage Fish functions.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("create", help="Draft and install a Fish function")
    commands.add_parser("help", help="Display usage information")
    commands.add_parser("list", help="List functions in the user Fish directory")
    for command, help_text in {
        "show": "Display function source",
        "test": "Validate and test a Fish function, with optional repair",
        "delete": "Remove a function after approval",
        "rename": "Rename a function after approval",
        "explain": "Explain a function with Codex",
        "edit": "Draft and review changes with Codex",
    }.items():
        subparser = commands.add_parser(command, help=help_text)
        subparser.add_argument("name")
        if command == "rename":
            subparser.add_argument("new_name", nargs="?")
        if command == "test":
            subparser.add_argument("--syntax-only", action="store_true", help="Check syntax without running the function")
    args = parser.parse_args()
    if args.command == "help":
        parser.print_help()
        return 0
    try:
        shell = Fish()
        if args.command == "create":
            create(Codex(), shell)
        elif args.command == "list":
            for name in shell.names():
                print(display(name))
        else:
            return manage(
                args.command, shell, args.name, getattr(args, "new_name", None),
                getattr(args, "syntax_only", False),
            ) or 0
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled.", file=sys.stderr)
        return 130
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"ShellSmith: {display(str(error))}", file=sys.stderr)
        return 1
    return 0
