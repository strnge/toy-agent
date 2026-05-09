import os, subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute a python file in the working directory, passing arguments as required.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Path to the desired file to execute, relative to the working directory (default is the working directory itself)",
            ),
            "args" : types.Schema(
                type=types.Type.ARRAY,
                description="List of arguments to pass to specified python file when executing",
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Singular argument  string."
                )
            )
        },
    ),
)

def run_python_file(working_dir, file_path, args=None):
    try:
        working_directory_abs = os.path.abspath(working_dir)
        target = os.path.normpath(os.path.join(working_directory_abs, file_path))
        target_valid = os.path.commonpath([working_directory_abs, target]) == working_directory_abs
        if not target_valid:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target.endswith('.py'):
            return f'Error: "{file_path}" is not a Python file'
        command = ["python", target]
        if args is not None:
            command.extend(args)
        process = subprocess.run(command, text=True, timeout=30, capture_output=True, cwd=working_directory_abs)
        output = ''
        if process.returncode != 0:
            output += f'Process exited with code {process.returncode}\n'
        if process.stdout is not None:
            output += f'STDOUT: {process.stdout}\n'
        if process.stderr is not None:
            output += f'STDERR: {process.stderr}\n'
        if process.stdout is None and process.stderr is None:
            output += 'No output produced\n'
        return output
    except Exception as e:
        return f'Error: Executing python file: {e}'

