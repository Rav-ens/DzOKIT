import os
import subprocess
import sys
from pathlib import Path
from shlex import join

ROOT = Path(__file__).resolve().parents[1]
CHECKS = (
    (
        "Black",
        [
            "black",
            "--check",
            "--diff",
            "src",
            "tests",
            "vulture_whitelist.py",
            ".github/run-qa.py",
        ],
    ),
    ("Flake8", ["flake8", "src", "--extend-ignore=CCR001"]),
    (
        "Когнитивная сложность",
        ["flake8", "src", "--select=CCR001", "--max-cognitive-complexity=7"],
    ),
    ("Pyrefly", ["pyrefly", "check", "--config", "pyrefly.toml"]),
    ("Vulture", ["vulture", "src", "vulture_whitelist.py"]),
    ("Bandit", ["bandit", "-r", "src"]),
    ("pytest", ["pytest", "-q", "--tb=short"]),
    (
        "Vulture — тесты",
        [
            "vulture",
            "tests",
            "vulture_whitelist.py",
            "--ignore-decorators=@pytest.fixture",
        ],
    ),
    ("Bandit — тесты", ["bandit", "-r", "tests", "-s", "B101,B105"]),
)


def command_for(args: list[str]) -> list[str]:
    if args[0] == "pyrefly":
        executable = Path(sys.executable).with_name(
            "pyrefly.exe" if os.name == "nt" else "pyrefly"
        )
        return [str(executable), *args[1:], "--python-interpreter-path", sys.executable]
    return [sys.executable, "-m", *args]


def run_command(args: list[str], env: dict[str, str]) -> tuple[str, int]:
    try:
        result = subprocess.run(
            command_for(args),
            cwd=ROOT,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            errors="replace",
            check=False,
        )
    except OSError as error:
        return str(error), 1
    return result.stdout, result.returncode


def run_check(args: list[str], env: dict[str, str]) -> tuple[str, int]:
    if args[0] != "black" or os.name != "nt":
        return run_command(args, env)

    # Black uses a multiprocessing named pipe for multi-file diffs on Windows.
    files = []
    for argument in args[3:]:
        path = ROOT / argument
        files.extend(sorted(path.rglob("*.py")) if path.is_dir() else [path])
    logs = []
    status = 0
    for path in files:
        filename = path.relative_to(ROOT).as_posix()
        output, code = run_command([*args[:3], filename], env)
        logs.append(f"{filename}\n{output.rstrip()}")
        if code != 0:
            status = code
    return "\n\n".join(logs), status


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    env = {
        **os.environ,
        "PYTHONUTF8": "1",
        "NO_COLOR": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    failed = False
    with (ROOT / "static-analysis.md").open("w", encoding="utf-8") as report:
        report.write(
            f"# Статический анализ и тесты\n\nPython {sys.version.split()[0]}\n"
        )
        for name, args in CHECKS:
            display = join(args)
            output, code = run_check(args, env)
            print(f"{name} [{code}]\n{output}", flush=True)
            report.write(
                f"\n## {name}\n\n`{display}` · код возврата **{code}**\n\n"
                f"```text\n{output.rstrip()}\n```\n"
            )
            report.flush()
            failed |= code != 0
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
