"""Ruff rule annotator main module."""

import json
import sys
from pathlib import Path
from subprocess import CalledProcessError, CompletedProcess, run

from box import Box
from box.exceptions import BoxError, BoxKeyError


def only_chars(s: str) -> str:
    """Return string stripped of digits."""
    return "".join([c for c in s if not c.isdigit()])


def execute_command(command: str) -> CompletedProcess:
    """Execute a shell command and return the CompletedProcess object."""
    try:
        return run(  # noqa: S602
            command,
            shell=True,  # Use the default system shell (bash, zsh, e.t.c)
            capture_output=True,
            text=True,  # Auto decodes piped bytes into text
            check=True,  # Raises an error on non-zero return code
        )

    except CalledProcessError as e:
        error_message = f"Command failed with exit code {e.returncode}\n"
        error_message += f"stdout: {e.stdout}\n"
        error_message += f"stderr: {e.stderr}"
        raise RuntimeError(error_message) from e


def get_ignores(data: Box) -> list[str]:
    """Extract ignored rules from pyproject file."""
    return sorted(data.tool.ruff.lint.ignore)


def get_selects(data: Box) -> list[str]:
    """Extract selected rules from pyproject file."""
    return sorted(data.tool.ruff.lint.select)


def process_ignores(ignores: list[str]) -> None:
    """Process and print the list of ignored rules with annotations."""
    rule_names: dict[str, str] = {}

    for rule in ignores:
        info = json.loads(
            execute_command(f"ruff rule --output-format json {rule}").stdout,
        )
        rule_names[rule] = info["name"]

    print("ignore = [")
    for code, name in rule_names.items():
        print(f"   '{code}', # {name}")
    print("]")


def process_selects(includes: list[str]) -> None:
    """Process and print the list of included rule groups with annotations."""
    if "ALL" in includes:
        return

    all_rules = json.loads(
        execute_command("ruff rule --all --output-format json").stdout,
    )

    linter_name_map = {only_chars(r["code"]): r["linter"] for r in all_rules}

    rule_names: dict[str, str] = {}

    for rule in includes:
        rule_names[rule] = linter_name_map[only_chars(rule)]

    print("select = [")
    for code, name in rule_names.items():
        print(f"   '{code}', # {name}")
    print("]")


def main() -> None:
    """Execute Main process."""
    try:
        path = sys.argv[1]
    except IndexError:
        path = "pyproject.toml"

    pyproject_path = Path(path)

    try:
        data = Box().from_toml(filename=pyproject_path.absolute())
    except BoxError:
        print(f"{pyproject_path} file not found")
        sys.exit(1)

    try:
        includes = get_selects(data)
        process_selects(includes)
    except BoxKeyError:
        print("selects list not found in pyproject.toml file")

    try:
        ignores = get_ignores(data)
        process_ignores(ignores)
    except BoxKeyError:
        print("ignores list not found in pyproject.toml file")


if __name__ == "__main__":
    main()
