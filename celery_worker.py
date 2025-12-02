# celery_worker.py
from celery import Celery
import time
import random

# Configure Celery (connects to Redis broker)
celery_app = Celery(
    "tasks", 
    broker="redis://localhost:6379/0", 
    backend="redis://localhost:6379/1" # Separate DB for results
)

@celery_app.task(name="web_scraper_task")
def web_scraper_task(url: str):
    """
    Simulates a long-running web automation/scraping task.
    This runs in the background via the 'celery -A...' worker.
    """
    print(f"\n[CELERY] Starting scrape for: {url}")
    # Simulate work time (2-8 seconds)
    work_time = random.randint(2, 8) 
    time.sleep(work_time) 
    
    # Simple logic for a fake result
    if "fail" in url.lower():
        # Simulate a failure
        raise Exception(f"Failed to scrape {url}: connection refused.")
        
    result_data = {
        "url": url,
        "status": "Success",
        "title": f"The Title of {url}",
        "data_points": random.randint(100, 500),
        "scrape_duration": f"{work_time}s"
    }
    print(f"[CELERY] Finished scrape for: {url}")
    
    # Return the result as a string or JSON string
    return json.dumps(result_data)