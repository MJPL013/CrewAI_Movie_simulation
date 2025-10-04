"""
Validation utilities for ensuring data integrity.
"""

from typing import Dict, Any, List
import json


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


class FeedbackValidator:
    """Validates feedback structure from review agents."""
    
    REQUIRED_CREATIVE_FIELDS = {
        'creative_score', 'approved', 'strengths', 'revision_notes'
    }
    
    REQUIRED_TECHNICAL_FIELDS = {
        'feasibility_score', 'approved', 'constraints_flagged', 'alternative_suggestions'
    }
    
    @staticmethod
    def validate_creative_review(review: Dict[str, Any]) -> bool:
        """Validate creative review structure."""
        if not isinstance(review, dict):
            raise ValidationError("Creative review must be a dictionary")
        
        missing_fields = FeedbackValidator.REQUIRED_CREATIVE_FIELDS - set(review.keys())
        if missing_fields:
            raise ValidationError(f"Missing required fields: {missing_fields}")
        
        score = review.get('creative_score')
        if not isinstance(score, (int, float)) or not 1 <= score <= 10:
            raise ValidationError("creative_score must be between 1 and 10")
        
        if not isinstance(review.get('approved'), bool):
            raise ValidationError("approved must be a boolean")
        
        return True
    
    @staticmethod
    def validate_technical_review(review: Dict[str, Any]) -> bool:
        """Validate technical review structure."""
        if not isinstance(review, dict):
            raise ValidationError("Technical review must be a dictionary")
        
        missing_fields = FeedbackValidator.REQUIRED_TECHNICAL_FIELDS - set(review.keys())
        if missing_fields:
            raise ValidationError(f"Missing required fields: {missing_fields}")
        
        score = review.get('feasibility_score')
        if not isinstance(score, (int, float)) or not 1 <= score <= 10:
            raise ValidationError("feasibility_score must be between 1 and 10")
        
        if not isinstance(review.get('approved'), bool):
            raise ValidationError("approved must be a boolean")
        
        return True


class StoryboardValidator:
    """Validates storyboard structure."""
    
    REQUIRED_SHOT_FIELDS = {
        'shot_number', 'shot_type', 'framing_description', 
        'action_description', 'camera_movement', 'duration_seconds', 'visual_notes'
    }
    
    VALID_SHOT_TYPES = {
        'Extreme Wide Shot', 'Wide Shot', 'Medium Shot', 'Close-up', 
        'Extreme Close-up', 'Over-the-Shoulder', 'Point of View', 'Two-Shot'
    }
    
    @staticmethod
    def validate_storyboard(storyboard: List[Dict[str, Any]]) -> bool:
        """Validate complete storyboard structure."""
        if not isinstance(storyboard, list):
            raise ValidationError("Storyboard must be a list of shots")
        
        if not storyboard:
            raise ValidationError("Storyboard must contain at least one shot")
        
        for idx, shot in enumerate(storyboard):
            StoryboardValidator.validate_shot(shot, idx)
        
        return True
    
    @staticmethod
    def validate_shot(shot: Dict[str, Any], index: int) -> bool:
        """Validate individual shot structure."""
        if not isinstance(shot, dict):
            raise ValidationError(f"Shot {index} must be a dictionary")
        
        missing_fields = StoryboardValidator.REQUIRED_SHOT_FIELDS - set(shot.keys())
        if missing_fields:
            raise ValidationError(f"Shot {index} missing fields: {missing_fields}")
        
        shot_number = shot.get('shot_number')
        if not isinstance(shot_number, str) or not shot_number:
            raise ValidationError(f"Shot {index}: shot_number must be a non-empty string")
        
        duration = shot.get('duration_seconds')
        if not isinstance(duration, (int, float)) or duration <= 0:
            raise ValidationError(f"Shot {index}: duration_seconds must be positive")
        
        return True