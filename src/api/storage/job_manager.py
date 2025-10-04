"""Manages job state and storage."""

import json
import uuid
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional, List
from ..models import JobStatus


class JobManager:
    """Manages workflow jobs and their state."""
    
    def __init__(self, storage_dir: str = "jobs"):
        """Initialize job manager."""
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
    
    def create_job(self, creative_prompt: str, max_iterations: int, llm_provider: str) -> str:
        """Create new job and return ID."""
        job_id = str(uuid.uuid4())
        
        job_data = {
            "job_id": job_id,
            "status": JobStatus.PENDING,
            "creative_prompt": creative_prompt,
            "max_iterations": max_iterations,
            "llm_provider": llm_provider,
            "created_at": datetime.now().isoformat(),
            "current_iteration": 0,
            "iterations": [],
            "result": None,
            "error": None
        }
        
        self._save_job(job_id, job_data)
        return job_id
    
    def get_job(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get job data by ID."""
        job_file = self.storage_dir / f"{job_id}.json"
        
        if not job_file.exists():
            return None
        
        with open(job_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def update_job(self, job_id: str, updates: Dict[str, Any]) -> None:
        """Update job data."""
        job_data = self.get_job(job_id)
        if not job_data:
            raise ValueError(f"Job {job_id} not found")
        
        job_data.update(updates)
        job_data["updated_at"] = datetime.now().isoformat()
        self._save_job(job_id, job_data)
    
    def update_status(self, job_id: str, status: JobStatus) -> None:
        """Update job status."""
        self.update_job(job_id, {"status": status})
    
    def add_iteration(self, job_id: str, iteration_data: Dict[str, Any]) -> None:
        """Add iteration feedback to job."""
        job_data = self.get_job(job_id)
        if not job_data:
            raise ValueError(f"Job {job_id} not found")
        
        job_data["iterations"].append(iteration_data)
        job_data["current_iteration"] = len(job_data["iterations"])
        self._save_job(job_id, job_data)
    
    def set_result(self, job_id: str, result: Dict[str, Any]) -> None:
        """Set final job result."""
        self.update_job(job_id, {"result": result, "status": JobStatus.COMPLETED})
    
    def set_error(self, job_id: str, error: str) -> None:
        """Set job error."""
        self.update_job(job_id, {"error": error, "status": JobStatus.FAILED})
    
    def list_jobs(self) -> List[Dict[str, Any]]:
        """List all jobs."""
        jobs = []
        for job_file in self.storage_dir.glob("*.json"):
            with open(job_file, 'r', encoding='utf-8') as f:
                jobs.append(json.load(f))
        
        # Sort by created_at descending
        jobs.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return jobs
    
    def _save_job(self, job_id: str, job_data: Dict[str, Any]) -> None:
        """Save job data to file."""
        job_file = self.storage_dir / f"{job_id}.json"
        with open(job_file, 'w', encoding='utf-8') as f:
            json.dump(job_data, f, indent=2)