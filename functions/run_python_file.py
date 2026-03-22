import os
import subprocess
from google.genai import types


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a Python file relative to the working directory with optional command-line arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the Python file to execute, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional command-line arguments to pass to the Python file",
                items=types.Schema(type=types.Type.STRING),
            ),
        },
        required=["file_path"],
    ),
)

def run_python_file(working_directory, file_path, args=None):
    try:
        absolute_path = os.path.abspath(working_directory)
        target_file = os.path.abspath(os.path.join(absolute_path, file_path))
        valid_target_file = os.path.commonpath([absolute_path, target_file]) == absolute_path
        
        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", target_file]
        if args:
            command.extend(args)
            
        result = subprocess.run(command, cwd=absolute_path, capture_output=True, text=True, timeout=30)
        
        return_string = ""
        if result.returncode != 0:
            return_string += f"Process exited with code {result.returncode}\n"
        if not result.stdout and not result.stderr:
            return_string += "No output produced\n"
        if result.stdout:
            return_string += f"STDOUT: {result.stdout}\n"
        if result.stderr:
            return_string += f"STDERR: {result.stderr}\n"
        
        return return_string
    
            
        
    except Exception as e:
        return f"Error: executing Python file:{e}"
    
    