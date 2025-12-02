# agent_tools.py
from langchain.tools import tool
import requests
import json
import os
from pydantic import BaseModel, Field

# --- Tool Schemas for Input Validation (Guardrails) ---

class FileWriteInput(BaseModel):
    path: str = Field(description="The relative file path, e.g., 'data/output.txt'.")
    content: str = Field(description="The content to write into the file.")

class ScrapeStartInput(BaseModel):
    url: str = Field(description="The URL to start scraping.")

class TaskStatusInput(BaseModel):
    task_id: str = Field(description="The ID of the asynchronous task to check.")

# --- Tool Definitions ---

@tool("file_writer", args_schema=FileWriteInput)
def write_file_tool(path: str, content: str) -> str:
    """Writes content to a specified file path. Use this for saving results."""
    try:
        # Simple Guardrail: Ensure path is relative and not trying to access system files
        if path.startswith('/') or path.startswith('..'):
            return "ERROR: File path must be relative and contained within the project directory."
            
        # Create directories if they don't exist
        os.makedirs(os.path.dirname(path), exist_ok=True)
            
        with open(path, "w") as f:
            f.write(content)
        return f"File successfully written to {path}. File content length: {len(content)} characters."
    except Exception as e:
        return f"Error writing file: {e}"

@tool("async_web_scraper", args_schema=ScrapeStartInput)
def async_web_scraper_tool(url: str) -> str:
    """
    Initiates an asynchronous web scraping job by calling the FastAPI server.
    Returns a task_id that must be checked later with 'check_task_status'.
    """
    try:
        # Calls the FastAPI endpoint which queues a Celery task
        FASTAPI_URL = "http://127.0.0.1:8000" 
        response = requests.post(f"{FASTAPI_URL}/async_scrape/", json={"url": url})
        response.raise_for_status()
        task_id = response.json().get("task_id")
        return f"Web scraping job STARTED. Task ID: {task_id}. Agent MUST use 'check_task_status' next to get the result."
    except Exception as e:
        return f"Error initiating scraping job via API: {e}"

@tool("check_task_status", args_schema=TaskStatusInput)
def check_task_status_tool(task_id: str) -> str:
    """Checks the status and result of an asynchronous task ID from the scraper."""
    try:
        FASTAPI_URL = "http://127.00.1:8000"
        response = requests.get(f"{FASTAPI_URL}/task_status/{task_id}")
        response.raise_for_status()
        
        data = response.json()
        status = data.get("status")
        result = data.get("result")
        
        if status == "SUCCESS":
            return f"Task ID {task_id} completed successfully. RESULT: {result}"
        elif status in ["PENDING", "STARTED"]:
            return f"Task ID {task_id} is still {status}. Agent should WAIT and check again later."
        else:
            return f"Task ID {task_id} FAILED. Status: {status}. Error: {result}"
            
    except Exception as e:
        return f"Error checking task status via API: {e}"

def get_all_tools():
    """Returns a list of all tools available to the LangChain agent."""
    return [write_file_tool, async_web_scraper_tool, check_task_status_tool]