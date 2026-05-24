import os
from config import MAX_CHARS
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Provides content of specified file in the working directory. Should always be used when asked for the content of a specific file.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the desired file to retrieve content from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

def get_file_content(working_dir, file_path):
    try:
        content = ""
        working_directory_abs = os.path.abspath(working_dir)
        target = os.path.normpath(os.path.join(working_directory_abs, file_path))
        target_valid = os.path.commonpath([working_directory_abs, target]) == working_directory_abs
        if not target_valid:
            return f'Error: Cannot read "{target}" as it is outside the permitted working directory'
        if os.path.isdir(target):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        with open(target) as f:
            content = f.read(MAX_CHARS)
            if f.read(1):
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
        return content
    except Exception as e:
        return f'Error: {e}'