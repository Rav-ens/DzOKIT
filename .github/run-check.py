import subprocess
import sys
from shlex import join

name, *command = sys.argv[1:]
result = subprocess.run(
    command,
    stdout=subprocess.PIPE,
    stderr=subprocess.STDOUT,
    encoding="utf-8",
    errors="replace",
    check=False,
)
output = result.stdout.rstrip()
with open("static-analysis.md", "a", encoding="utf-8") as report:
    report.write(
        f"## {name}\n\n`{join(command)}` · код возврата **{result.returncode}**\n\n"
    )
    if output:
        report.write(f"```text\n{output}\n```\n\n")
if output:
    print(output)
sys.exit(result.returncode)
