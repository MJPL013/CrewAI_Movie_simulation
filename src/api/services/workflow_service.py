"""Async wrapper for workflow execution."""

import asyncio
import os
from typing import Dict, Any
from concurrent.futures import ThreadPoolExecutor

from ...film_previs_crew.main import WorkflowManager
from ..storage.job_manager import JobManager
from ..models import JobStatus


class WorkflowService:
    """Service to run workflows asynchronously."""
    
    def __init__(self, job_manager: JobManager):
        """Initialize workflow service."""
        self.job_manager = job_manager
        self.executor = ThreadPoolExecutor(max_workers=3)
    
    async def execute_workflow(self, job_id: str) -> None:
        """Execute workflow asynchronously."""
        job_data = self.job_manager.get_job(job_id)
        if not job_data:
            return
        
        try:
            # Update status to running
            self.job_manager.update_status(job_id, JobStatus.RUNNING)
            
            # Run workflow in thread pool
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                self.executor,
                self._run_workflow_sync,
                job_id,
                job_data
            )
            
            # Save result
            self.job_manager.set_result(job_id, result)
            
        except Exception as e:
            self.job_manager.set_error(job_id, str(e))
    
    def _run_workflow_sync(self, job_id: str, job_data: Dict[str, Any]) -> Dict[str, Any]:
        """Run workflow synchronously (in thread)."""
        # Set environment variables
        os.environ['LLM_PROVIDER'] = job_data['llm_provider']
        os.environ['MAX_ITERATIONS'] = str(job_data['max_iterations'])
        
        # Create workflow manager with callback
        manager = WorkflowManager()
        manager.context.max_iterations = job_data['max_iterations']
        
        # Custom callback to update job on each iteration
        original_add_feedback = manager.context.add_feedback
        
        def add_feedback_with_update(creative_review, technical_review):
            original_add_feedback(creative_review, technical_review)
            
            # Update job with iteration data
            self.job_manager.add_iteration(job_id, {
                "iteration": manager.context.iteration_count,
                "creative_score": creative_review.get('creative_score'),
                "technical_score": technical_review.get('feasibility_score'),
                "creative_approved": creative_review.get('approved', False),
                "technical_approved": technical_review.get('approved', False)
            })
        
        manager.context.add_feedback = add_feedback_with_update
        
        # Execute workflow
        manager.execute_initial_brief(job_data['creative_prompt'])
        success = manager.run_feedback_loop()
        output_dir = manager.save_outputs()
        
        # Prepare result
        final_feedback = manager.context.feedback_history[-1] if manager.context.feedback_history else None
        
        return {
            "creative_brief": manager.context.creative_brief,
            "storyboard": manager.context.current_storyboard,
            "total_iterations": manager.context.iteration_count,
            "final_creative_score": final_feedback.creative_review.get('creative_score') if final_feedback else None,
            "final_technical_score": final_feedback.technical_review.get('feasibility_score') if final_feedback else None,
            "approved": manager.context.is_approved,
            "output_directory": str(output_dir)
        }