"""
Project Context Manager
Maintains shared state across all agents during the workflow.
"""

from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import json


@dataclass
class FeedbackRecord:
    """Record of feedback from a single iteration."""
    iteration: int
    timestamp: str
    creative_review: Dict[str, Any]
    technical_review: Dict[str, Any]
    storyboard_version: Dict[str, Any]


@dataclass
class ProjectContext:
    """
    Maintains all shared state for the pre-visualization workflow.
    
    Attributes:
        creative_brief: The director's creative brief
        current_storyboard: Latest storyboard version
        feedback_history: Complete history of all feedback iterations
        iteration_count: Current iteration number
        is_approved: Whether the workflow has been approved
        max_iterations: Maximum allowed iterations
    """
    
    creative_brief: Optional[str] = None
    current_storyboard: Optional[Dict[str, Any]] = None
    feedback_history: List[FeedbackRecord] = field(default_factory=list)
    iteration_count: int = 0
    is_approved: bool = False
    max_iterations: int = 5
    
    def update_brief(self, brief: str) -> None:
        """Update the creative brief."""
        self.creative_brief = brief
    
    def update_storyboard(self, storyboard: Dict[str, Any]) -> None:
        """Update the current storyboard version."""
        self.current_storyboard = storyboard
        self.iteration_count += 1
    
    def add_feedback(
        self, 
        creative_review: Dict[str, Any], 
        technical_review: Dict[str, Any]
    ) -> None:
        """Add feedback record to history."""
        record = FeedbackRecord(
            iteration=self.iteration_count,
            timestamp=datetime.now().isoformat(),
            creative_review=creative_review,
            technical_review=technical_review,
            storyboard_version=self.current_storyboard
        )
        self.feedback_history.append(record)
    
    def check_approval(
        self, 
        creative_review: Dict[str, Any], 
        technical_review: Dict[str, Any]
    ) -> bool:
        """
        Check if approval criteria are met.
        
        Criteria:
        - Both agents explicitly approve OR
        - Creative score >= 7 AND Technical score >= 7 AND no critical blockers
        """
        both_approved = (
            creative_review.get('approved', False) and 
            technical_review.get('approved', False)
        )
        
        scores_sufficient = (
            creative_review.get('creative_score', 0) >= 7 and 
            technical_review.get('feasibility_score', 0) >= 7
        )
        
        critical_blockers = technical_review.get('constraints_flagged', [])
        has_blockers = any(
            'critical' in str(blocker).lower() 
            for blocker in critical_blockers
        )
        
        approved = both_approved or (scores_sufficient and not has_blockers)
        self.is_approved = approved
        
        return approved
    
    def has_reached_max_iterations(self) -> bool:
        """Check if maximum iterations reached."""
        return self.iteration_count >= self.max_iterations
    
    def export_summary(self) -> Dict[str, Any]:
        """Export complete project summary."""
        return {
            'project_metadata': {
                'total_iterations': self.iteration_count,
                'approved': self.is_approved,
                'max_iterations': self.max_iterations,
                'completion_timestamp': datetime.now().isoformat()
            },
            'creative_brief': self.creative_brief,
            'final_storyboard': self.current_storyboard,
            'feedback_history': [
                {
                    'iteration': record.iteration,
                    'timestamp': record.timestamp,
                    'creative_score': record.creative_review.get('creative_score'),
                    'feasibility_score': record.technical_review.get('feasibility_score'),
                    'creative_approved': record.creative_review.get('approved'),
                    'technical_approved': record.technical_review.get('approved')
                }
                for record in self.feedback_history
            ]
        }