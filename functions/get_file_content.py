import os
from config import MAX_CHARS
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Gets the text content of the specified file path relative to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path relative to the working directory (default is the working directory itself)",
            ),
        },
        required=["file_path"],
    ),
)


def get_file_content(working_directory: str, file_path: str) -> str:
    working_dir_abs = os.path.abspath(working_directory)
    target_file = os.path.join(working_dir_abs, file_path)
    target_file = os.path.normpath(target_file)
    valid_target_file = os.path.commonpath(
        [working_dir_abs, target_file]) == working_dir_abs
    output: list[str] = []
    if not valid_target_file:
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(target_file):
        return f'Error: File not found or is not a regular file: "{file_path}"'

    try:
        with open(target_file, "r") as f:
            file_content_string = f.read(MAX_CHARS)
            output.append(file_content_string)
            if f.read(1):
                output.append(
                    f'[...File "{file_path}" truncated at {MAX_CHARS} characters]')
    except Exception as e:
        return f"Error: {e}"

    return "\n".join(output)
