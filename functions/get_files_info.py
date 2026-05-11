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

def get_files_info(working_dir, directory='.'):
    try:
        working_directory_abs = os.path.abspath(working_dir)
        target = os.path.normpath(os.path.join(working_directory_abs, directory))

        target_valid = os.path.commonpath([working_directory_abs, target]) == working_directory_abs

        if not target_valid:
            return f'Error: Cannot list "{target}" as it is outside the permitted working directory'
        if not os.path.isdir(target):
            return f"Error: {target} is not a directory"


        contents = os.listdir(target)
        response = f"""Results for '{directory} directory'
        """
        for item in contents:
            response += f"""{item}: file_size={os.path.getsize(os.path.normpath(os.path.join(target, item)))}, is_dir={os.path.isdir(os.path.normpath(os.path.join(target, item)))}
            """
        return response
    except Exception as e:

        return f"Error: {e}\n"
