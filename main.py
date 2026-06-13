import os
import sys
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.run_python_file import schema_run_python_file, run_python_file
from functions.write_file import schema_write_file, write_file
from collections.abc import Callable

load_dotenv()
api_key = os.environ.get("PAID_GEMINI_API_KEY")
if api_key is None:
    raise RuntimeError("Add GEMINI_API_KEY to .env")


def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true",
                        help="Enable verbose output")
    args = parser.parse_args()
    client = genai.Client(api_key=api_key)
    model = "gemini-2.5-flash"
    messages: list[types.Content] = [
        types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
    ]
    system_prompt = """
You are a helpful AI coding agent.

When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
"""
    available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info,
            schema_get_file_content,
            schema_run_python_file,
            schema_write_file,
        ],
    )
    content_config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        tools=[available_functions],
    )
    for _ in range(20):
        response = client.models.generate_content(
            model=model, contents=messages, config=content_config)
        if response.candidates is not None:
            # Add the model responses to the conversation history
            messages.extend(
                list(map(lambda c: c.content, response.candidates)))
        if response.usage_metadata is None:
            raise RuntimeError(
                f"The LLM API responded with an error:\n{response.text}")
        if args.verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {
                  response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {
                  response.usage_metadata.candidates_token_count}")

        # make the requested function calls
        if response.function_calls is not None:
            parts = []
            for function_call in response.function_calls:
                content = call_function(function_call, args.verbose)
                if content.parts is None or len(content.parts) == 0:
                    raise Exception("parts shouldn't be empty or None")
                if content.parts[0].function_response is None:
                    raise Exception("function_response should not be None")
                if content.parts[0].function_response.response is None:
                    raise Exception("response should no be None")
                parts.append(content.parts[0])
                if args.verbose:
                    print(
                        f"-> {content.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=parts))
        else:
            # LLM doesn't need us to do any more work, so stop looping
            print(response.text)
            sys.exit(0)
    # Timed out. Return error
    sys.exit(1)


function_map: dict[str, Callable[..., str]] = {
    "get_file_content": get_file_content,
    "get_files_info": get_files_info,
    "write_file": write_file,
    "run_python_file": run_python_file,
}


def call_function(
        function_call: types.FunctionCall, verbose: bool = False
) -> types.Content:
    if verbose:
        print(f"Calling function: {function_call.name}({function_call.args})")
    else:
        print(f" - Calling function: {function_call.name}")

    if function_call.name not in function_map:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call.name,
                    response={"error": f"Unknown function: {
                        function_call.name}"},
                )
            ],
        )
    args = dict(function_call.args) if function_call.args else {}
    args["working_directory"] = "./calculator"
    function_result = function_map[function_call.name](**args)
    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_call.name,
                response={"result": function_result},
            )
        ],
    )


if __name__ == "__main__":
    main()
