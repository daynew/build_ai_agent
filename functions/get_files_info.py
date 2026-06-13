import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)


def get_files_info(working_directory: str, directory: str = ".") -> str:
    working_dir_abs = os.path.abspath(working_directory)
    target_dir = os.path.join(working_dir_abs, directory)
    target_dir = os.path.normpath(target_dir)
    valid_target_dir = os.path.commonpath(
        [working_dir_abs, target_dir]) == working_dir_abs
    output: list[str] = []
    if directory == ".":
        output.append("Result for current directory:")
    else:
        output.append(f"Result for '{directory}' directory:")
    if not valid_target_dir:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    if not os.path.isdir(target_dir):
        return f'Error: "{directory}" is not a directory'

    file_infos: list[tuple[str, int, bool]] = []
    for file in os.listdir(target_dir):
        path = os.path.join(target_dir, file)
        name = file
        size = os.path.getsize(path)
        is_dir = os.path.isdir(path)
        file_infos.append((name, size, is_dir))
    output.append("\n".join(map(
        lambda info: f"  - {info[0]}: file_size={info[1]} bytes, is_dir={info[2]}", file_infos)))
    return "\n".join(output)
