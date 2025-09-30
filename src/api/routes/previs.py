"""Storyboard generation endpoints."""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List

from ..models import (
    CreateStoryboardRequest,
    JobResponse,
    JobStatusResponse,
    StoryboardResult,
    JobListResponse,
    JobStatus,
    IterationInfo
)
from ..storage.job_manager import JobManager
from ..services.workflow_service import WorkflowService


router = APIRouter(prefix="/api/previs", tags=["Pre-visualization"])

# Initialize services
job_manager = JobManager()
workflow_service = WorkflowService(job_manager)


@router.post("/create", response_model=JobResponse)
async def create_storyboard(
    request: CreateStoryboardRequest,
    background_tasks: BackgroundTasks
):
    """
    Create new storyboard generation job.
    
    Returns job_id for status tracking.
    """
    # Create job
    job_id = job_manager.create_job(
        creative_prompt=request.creative_prompt,
        max_iterations=request.max_iterations,
        llm_provider=request.llm_provider
    )
    
    # Start workflow in background
    background_tasks.add_task(workflow_service.execute_workflow, job_id)
    
    return JobResponse(
        job_id=job_id,
        status=JobStatus.PENDING,
        message="Storyboard generation started"
    )


@router.get("/status/{job_id}", response_model=JobStatusResponse)
async def get_job_status(job_id: str):
    """Get job status and iteration progress."""
    job_data = job_manager.get_job(job_id)
    
    if not job_data:
        raise HTTPException(status_code=404, detail="Job not found")
    
    iterations = [
        IterationInfo(
            iteration=it['iteration'],
            creative_score=it.get('creative_score'),
            technical_score=it.get('technical_score'),
            creative_approved=it.get('creative_approved', False),
            technical_approved=it.get('technical_approved', False)
        )
        for it in job_data.get('iterations', [])
    ]
    
    return JobStatusResponse(
        job_id=job_id,
        status=job_data['status'],
        current_iteration=job_data.get('current_iteration', 0),
        max_iterations=job_data['max_iterations'],
        iterations=iterations,
        error=job_data.get('error')
    )


@router.get("/result/{job_id}", response_model=StoryboardResult)
async def get_result(job_id: str):
    """Get final storyboard result."""
    job_data = job_manager.get_job(job_id)
    
    if not job_data:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if job_data['status'] != JobStatus.COMPLETED:
        raise HTTPException(
            status_code=400,
            detail=f"Job not completed. Current status: {job_data['status']}"
        )
    
    result = job_data['result']
    
    return StoryboardResult(
        job_id=job_id,
        status=job_data['status'],
        creative_brief=result['creative_brief'],
        storyboard=result['storyboard']['storyboard'],
        total_iterations=result['total_iterations'],
        final_creative_score=result.get('final_creative_score'),
        final_technical_score=result.get('final_technical_score'),
        approved=result['approved'],
        output_directory=result['output_directory']
    )


@router.get("/jobs", response_model=JobListResponse)
async def list_jobs():
    """List all jobs."""
    jobs = job_manager.list_jobs()
    return JobListResponse(jobs=jobs, total=len(jobs))


@router.delete("/job/{job_id}")
async def delete_job(job_id: str):
    """Delete a job."""
    job_data = job_manager.get_job(job_id)
    
    if not job_data:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job_file = job_manager.storage_dir / f"{job_id}.json"
    job_file.unlink()
    
    return {"message": "Job deleted successfully"}