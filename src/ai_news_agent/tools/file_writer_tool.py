from typing import Type
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
import os
from datetime import datetime


class FileWriterInput(BaseModel):
    """Input schema for FileWriterTool."""
    filename: str = Field(..., description="Name of the file to write.")
    content: str = Field(..., description="Content to write to the file.")
    directory: str = Field("outputs", description="Directory to write the file to.")


class FileWriterTool(BaseTool):
    name: str = "file_writer"
    description: str = (
        "Write content to a file in the specified directory. "
        "Creates the directory if it doesn't exist."
    )
    args_schema: Type[BaseModel] = FileWriterInput

    def _run(self, filename: str, content: str, directory: str = "outputs") -> str:
        """Write content to a file."""
        try:
            # Create directory if it doesn't exist
            os.makedirs(directory, exist_ok=True)
            
            # Don't add timestamp to avoid path issues
            filepath = os.path.join(directory, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return f"Successfully wrote content to {filepath}"
            
        except Exception as e:
            return f"Error writing file: {str(e)}"
