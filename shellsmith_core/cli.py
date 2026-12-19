"""Interactive creation workflow."""

import argparse
import re
import subprocess
import sys
import unicodedata

from .codex import Codex
from .fish import Fish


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
    if not confirm(f"Install to {display(str(shell.destination(name)))}?"):
        print("Installation cancelled.")
        return
    if shell.conflicts(name):
        raise ValueError(f"{name} became unavailable before installation.")
    print(f"Installed {display(str(shell.install(name, source)))}")


def manage(command, shell, name, new_name=None):
    if not name or "/" in name or name in (".", "..") or any(
        unicodedata.category(char).startswith("C") for char in name
    ):
        raise ValueError("Enter a function name, without a directory path.")
    source = shell.read(name)
    path = display(str(shell.destination(name)))
    if command == "show":
        print(display(source), end="" if source.endswith("\n") else "\n")
    elif command == "test":
        shell.validate(source)
        print(f"{shell.language} syntax passed. Functional behavior untested.")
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
        "test": "Validate Fish syntax",
        "delete": "Remove a function after approval",
        "rename": "Rename a function after approval",
        "explain": "Explain a function with Codex",
        "edit": "Draft and review changes with Codex",
    }.items():
        subparser = commands.add_parser(command, help=help_text)
        subparser.add_argument("name")
        if command == "rename":
            subparser.add_argument("new_name", nargs="?")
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
            manage(args.command, shell, args.name, getattr(args, "new_name", None))
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled.", file=sys.stderr)
        return 130
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print(f"ShellSmith: {display(str(error))}", file=sys.stderr)
        return 1
    return 0
