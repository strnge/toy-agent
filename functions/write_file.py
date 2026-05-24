import os
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Execute a python file in the working directory, passing arguments as required.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the desired file to write to, relative to the working directory (default is the working directory itself)",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="Content to be written  to specified file",
            ),
        },
    ),
)

def write_file(working_dir, file_path, content):
    try:
        print(file_path)
        working_directory_abs = os.path.abspath(working_dir)
        print(working_dir)
        print(working_directory_abs)
        target = os.path.normpath(os.path.join(working_directory_abs, file_path))
        target_valid = os.path.commonpath([working_directory_abs, target]) == working_directory_abs
        if not target_valid:
            return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
        if os.path.isdir(target):
            return f'Error: Cannot write to "{file_path}" as it is a directory'
        os.makedirs(file_path, exist_ok=True)
        with open(target, "w") as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f'Error: {e}'