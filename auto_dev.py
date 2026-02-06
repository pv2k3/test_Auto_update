import os
import sys
import json
import subprocess
from run_cmd import RunCmd
from llm_engine import get_improvement_commands

MAX_ITERATIONS = 8
CONFIDENCE_STOP_WORD = "NO_FURTHER_IMPROVEMENT"

ALLOWED_PREFIXES = [
    "echo",
    "python",
    "git",
    "pip install",
    "mkdir",
    "cd",
    "type",
    "cat",
    "node"
]

BLOCKED_PATTERNS = [
    "rm ",
    "del ",
    "rmdir",
    "format",
    "shutdown",
    "reboot",
    "pip uninstall",
    "auto_dev.py"
]


def is_command_allowed(command: str):
    for blocked in BLOCKED_PATTERNS:
        if blocked in command:
            return False

    for allowed in ALLOWED_PREFIXES:
        if command.startswith(allowed):
            return True

    return False


def read_project_context():
    context = ""

    EXCLUDED_DIRS = {".venv", ".git", "__pycache__"}

    for root, dirs, files in os.walk("."):
        # Remove excluded dirs from traversal
        dirs[:] = [d for d in dirs if d not in EXCLUDED_DIRS]

        for file in files:
            if file.endswith(".py") or file == ".gitignore" or file == "requirements.txt":
                try:
                    with open(os.path.join(root, file), "r", encoding="utf-8") as f:
                        context += f"\n\nFILE: {file}\n"
                        context += f.read()
                except:
                    pass

    # Add logs safely
    if os.path.exists("logs/command_logs.json"):
        try:
            with open("logs/command_logs.json", "r", encoding="utf-8") as f:
                context += "\n\nLOGS:\n"
                context += f.read()
        except:
            pass

    return context


def run_validation():
    print("\n[VALIDATION] Running main test...")

    process = subprocess.run(
        "python run_cmd.py",
        shell=True,
        capture_output=True,
        text=True
    )

    if process.returncode != 0:
        return False, process.stderr

    return True, process.stdout


def main():
    cmd = RunCmd()

    for iteration in range(MAX_ITERATIONS):
        print(f"\n===== ITERATION {iteration+1} =====")

        context = read_project_context()
        commands = get_improvement_commands(context)

        if not commands:
            print("No commands returned. Stopping.")
            break

        if CONFIDENCE_STOP_WORD in commands:
            print("Confidence threshold reached. Stopping.")
            break

        for command in commands:
            if not is_command_allowed(command):
                print(f"[BLOCKED COMMAND] {command}")
                continue

            cmd.execute(command)

        cmd.execute("git add .")
        cmd.execute(f'git commit -m "AI iteration {iteration+1}"')

        success, output = run_validation()

        if not success:
            print("[ERROR DETECTED] Feeding back to next iteration...")
            continue
        else:
            print("[VALIDATION PASSED]")

    print("\n=== AUTONOMOUS LOOP FINISHED ===")


if __name__ == "__main__":
    main()
