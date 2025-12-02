# fastapi_app.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from celery_worker import web_scraper_task, celery_app

# --- Models ---
class ScrapeRequest(BaseModel):
    url: str

# --- API Initialization ---
api = FastAPI(title="Agent Modular Tools API")

# --- Endpoints ---

@api.post("/async_scrape/")
async def start_async_scrape(request: ScrapeRequest):
    """Submits a web scrape job to Celery and returns a task ID."""
    try:
        # .delay() is the non-blocking way to call a Celery task
        task = web_scraper_task.delay(request.url)
        return {"task_id": task.id, "status": "PENDING", "message": "Task submitted to Celery."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to submit task: {e}")

@api.get("/task_status/{task_id}")
async def get_task_status(task_id: str):
    """Retrieves the status and result of a Celery task."""
    task = celery_app.AsyncResult(task_id)
    
    result = task.result
    if task.status == 'FAILURE':
        # Celery stores exceptions/tracebacks in .result upon failure
        result = str(task.result) 
    
    return {
        "task_id": task_id,
        "status": task.status,
        "result": result
    }

# Health Check
@api.get("/health")
def health_check():
    return {"status": "up"}