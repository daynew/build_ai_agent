import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs the given file path relative to the working directory as a python script, providing STDOUT and STDERR",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path relative to the working directory (default is the working directory itself) to the python script to be run",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="List of string arguments to be passed to the pythong script",
            ),
        },
        required=["file_path"],
    ),
)


def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    working_dir_abs = os.path.abspath(working_directory)
    target_file = os.path.join(working_dir_abs, file_path)
    target_file = os.path.normpath(target_file)
    valid_target_file = os.path.commonpath(
        [working_dir_abs, target_file]) == working_dir_abs
    output: list[str] = []
    if not valid_target_file:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(target_file):
        return f'Error: "{file_path}" does not exist or is not a regular file'
    if target_file[-3:].lower() != ".py":
        return f'Error: "{file_path}" is not a Python file'

    command = ["python", target_file]
    if args is not None:
        command.extend(args)

    proc = subprocess.run(command, cwd=working_dir_abs,
                          capture_output=True, text=True, timeout=30)

    if proc.returncode != 0:
        output.append(f"Process exited with code {proc.returncode}")

    if proc.stdout is None and proc.stderr is None:
        output.append(f"No output produced")

    if proc.stdout:
        for line in proc.stdout.splitlines():
            output.append(f"STDOUT:{line}")
    if proc.stderr:
        for line in proc.stderr.splitlines():
            output.append(f"STDERR:{line}")

    return "\n".join(output)
