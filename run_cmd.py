import subprocess
import platform
import os
import json
from datetime import datetime


class RunCmd:
    def __init__(self):
        self.system = platform.system().lower()

        # Base directory (never changes)
        self.base_dir = os.getcwd()
        self.cwd = self.base_dir

        # Logging setup
        self.log_dir = os.path.join(self.base_dir, "logs")
        os.makedirs(self.log_dir, exist_ok=True)

        self.log_file = os.path.join(self.log_dir, "command_logs.json")

        # Ensure log file exists and is valid JSON array
        if not os.path.exists(self.log_file):
            with open(self.log_file, "w", encoding="utf-8") as f:
                json.dump([], f)

    def _run_process(self, command):
        if self.system == "windows":
            return subprocess.run(
                command,
                shell=True,
                cwd=self.cwd,
                capture_output=True,
                text=True
            )
        else:
            return subprocess.run(
                command,
                shell=True,
                executable="/bin/bash",
                cwd=self.cwd,
                capture_output=True,
                text=True
            )

    def _append_log(self, log_entry):
        # Load existing logs
        try:
            with open(self.log_file, "r", encoding="utf-8") as f:
                data = json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            data = []

        # Append new entry
        data.append(log_entry)

        # Save immediately
        with open(self.log_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)

    def execute(self, command):
        command = command.strip()
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        stdout = ""
        stderr = ""
        return_code = 0

        # Handle cd manually
        if command.startswith("cd "):
            path = command[3:].strip()
            try:
                new_path = os.path.abspath(os.path.join(self.cwd, path))
                os.chdir(new_path)
                self.cwd = os.getcwd()
                stdout = f"Directory changed to {self.cwd}"
                print(f"[DIR CHANGED] {self.cwd}")
            except Exception as e:
                stderr = str(e)
                return_code = 1
                print(f"[CD ERROR] {e}")
        else:
            process = self._run_process(command)
            stdout = process.stdout.strip()
            stderr = process.stderr.strip()
            return_code = process.returncode

            print(f"\n[COMMAND] {command}")
            print(f"[RETURN CODE] {return_code}")

            if stdout:
                print("[STDOUT]")
                print(stdout)

            if stderr:
                print("[STDERR]")
                print(stderr)

        # Create log entry
        log_entry = {
            "input_cmd": command,
            "stdout": stdout,
            "stderr": stderr,
            "return_code": return_code,
            "executed_at": timestamp
        }

        # Save immediately
        self._append_log(log_entry)

    def execute_multiple_lines(self, commands):
        for command in commands:
            self.execute(command)


# ================== TEST ==================

if __name__ == "__main__":
    cmd = RunCmd()

    # cmd.execute_multiple_lines([
    #     "pip freeze > requirements.txt",
    #     "type requirements.txt"
    # ])

    # cmd.execute("echo Single command test.")

    # cmd.execute_multiple_lines([
    #     "pip freeze > requirements.txt",
    #     "type requirements.txt"
    # ]) 

    cmd.execute_multiple_lines([
    "route print > routes.txt",

    # Use PowerShell to extract first 10 IPv4 destinations
    'powershell -Command "Get-Content routes.txt | '
    'Select-String \'^[ ]*[0-9]\' | '
    'Select-Object -First 10 | '
    'ForEach-Object { ($_ -split \'\\s+\')[0] } | '
    'Set-Content ip_list.txt"',

    # Ping each IP using PowerShell loop
    'powershell -Command "Get-Content ip_list.txt | '
    'ForEach-Object { ping -n 1 $_ }"'
    ])
