"""Fish command discovery, syntax checking, and installation."""

import os
from pathlib import Path
import re
import stat
import subprocess
from tempfile import NamedTemporaryFile


class Fish:
    language = "Fish"

    def __init__(self):
        result = subprocess.run(
            ["fish", "--command", 'printf "%s\\0" "$__fish_config_dir" $fish_function_path'],
            stdout=subprocess.PIPE,
            check=True,
        )
        config, *paths = result.stdout.split(b"\0")
        if not config or paths[-1:] != [b""] or not Path(os.fsdecode(config)).is_absolute():
            raise ValueError("Could not determine the Fish configuration directory.")
        self.directory = Path(os.fsdecode(config)) / "functions"
        self.function_paths = [self.directory, *(Path(os.fsdecode(path)) for path in paths[:-1])]

    def destination(self, name):
        return self.directory / f"{name}.fish"

    def names(self):
        try:
            paths = list(self.directory.iterdir())
        except FileNotFoundError:
            return []
        return sorted(
            path.stem for path in paths
            if path.suffix == ".fish" and stat.S_ISREG(path.lstat().st_mode)
        )

    def read(self, name):
        path = self.destination(name)
        if not stat.S_ISREG(path.lstat().st_mode):
            raise ValueError(f"{path} must be a regular file.")
        with path.open(encoding="utf-8", newline="") as function:
            return function.read()

    def check_unchanged(self, name, original):
        if self.read(name) != original:
            raise ValueError(f"{name} changed after review. Run the command again.")

    def conflicts(self, name):
        if any(os.path.lexists(path / f"{name}.fish") for path in self.function_paths):
            return True
        result = subprocess.run(
            ["fish", "--command", 'type --query -- "$argv[1]"', "--", name],
            check=False,
        )
        if result.returncode not in (0, 1):
            result.check_returncode()
        return result.returncode == 0

    def validate(self, source, *, capture_errors=False):
        subprocess.run(
            ["fish", "--no-config", "--no-execute"],
            input=source,
            text=True,
            stderr=subprocess.PIPE if capture_errors else None,
            check=True,
        )

    def install(self, name, source):
        destination = self.destination(name)
        self.directory.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=self.directory) as draft:
            draft.write(source.encode("utf-8"))
            draft.flush()
            os.link(draft.name, destination)
        return destination

    def replace(self, name, original, source):
        destination = self.destination(name)
        with NamedTemporaryFile(dir=self.directory, delete=False) as draft:
            staged = Path(draft.name)
            try:
                draft.write(source.encode("utf-8"))
                draft.flush()
                self.check_unchanged(name, original)
                staged.chmod(stat.S_IMODE(destination.stat().st_mode))
                staged.replace(destination)
            finally:
                staged.unlink(missing_ok=True)

    def renamed_source(self, name, new_name, source):
        declaration = rf"(?m)^(\s*function[ \t]+){re.escape(name)}(?=[ \t;\r\n]|$)"
        matches = list(re.finditer(declaration, source))
        if len(matches) != 1 or source[:matches[0].start()].strip():
            raise ValueError(f"Expected one leading, unquoted function declaration for {name}.")
        match = matches[0]
        return source[:match.start()] + match[1] + new_name + source[match.end():]
