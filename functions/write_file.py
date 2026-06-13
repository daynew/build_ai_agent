import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes the given content to the given file path relative to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to write the content to, relative to the working directory (default is the working directory itself)",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The text content to write to the given file path",
            ),
        },
    ),
)


def write_file(working_directory: str, file_path: str, content: str) -> str:
    working_dir_abs = os.path.abspath(working_directory)
    target_file = os.path.join(working_dir_abs, file_path)
    target_file = os.path.normpath(target_file)
    valid_target_file = os.path.commonpath(
        [working_dir_abs, target_file]) == working_dir_abs
    output: list[str] = []
    if not valid_target_file:
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    if os.path.isdir(target_file):
        return f'Error: Cannot write to "{file_path}" as it is a directory'

    try:
        parent_dir = os.path.dirname(target_file)
        os.makedirs(parent_dir, exist_ok=True)

        with open(target_file, "w") as f:
            f.write(content)
        output.append(f'Successfully wrote to "{
                      file_path}" ({len(content)} characters written)')
    except Exception as e:
        return f"Error: {e}"

    return "\n".join(output)
