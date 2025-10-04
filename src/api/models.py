"""Pydantic models for API requests and responses."""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from enum import Enum


class JobStatus(str, Enum):
    """Job status enumeration."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class CreateStoryboardRequest(BaseModel):
    """Request to create new storyboard."""
    creative_prompt: str = Field(
        ..., 
        min_length=10,
        description="Director's creative vision for the scene"
    )
    max_iterations: Optional[int] = Field(
        default=5,
        ge=1,
        le=10,
        description="Maximum feedback iterations"
    )
    llm_provider: Optional[str] = Field(
        default="gemini",
        description="LLM provider: 'gemini' or 'local_llm'"
    )


class JobResponse(BaseModel):
    """Response with job ID."""
    job_id: str
    status: JobStatus
    message: str


class IterationInfo(BaseModel):
    """Information about a single iteration."""
    iteration: int
    creative_score: Optional[float]
    technical_score: Optional[float]
    creative_approved: bool
    technical_approved: bool


class JobStatusResponse(BaseModel):
    """Detailed job status."""
    job_id: str
    status: JobStatus
    current_iteration: int
    max_iterations: int
    iterations: List[IterationInfo]
    error: Optional[str] = None


class StoryboardShot(BaseModel):
    """Single storyboard shot."""
    shot_number: str
    shot_type: str
    framing_description: str
    action_description: str
    camera_movement: str
    duration_seconds: int
    visual_notes: str


class StoryboardResult(BaseModel):
    """Complete storyboard result."""
    job_id: str
    status: JobStatus
    creative_brief: str
    storyboard: List[StoryboardShot]
    total_iterations: int
    final_creative_score: Optional[float]
    final_technical_score: Optional[float]
    approved: bool
    output_directory: str


class JobListResponse(BaseModel):
    """List of all jobs."""
    jobs: List[Dict[str, Any]]
    total: int