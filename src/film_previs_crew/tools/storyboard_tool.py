from typing import Any, Type, Optional
from pydantic import BaseModel, Field
from crewai.tools import BaseTool
import json


class StoryboardInput(BaseModel):
    """Input schema for storyboard generation."""
    creative_brief: str = Field(..., description="The creative brief from the director")
    num_shots: int = Field(default=5, description="Target number of shots to generate")


class StoryboardGeneratorTool(BaseTool):
    name: str = "Storyboard Generator"
    description: str = (
        "Generates structured storyboard template in JSON format. "
        "Input: creative_brief (string), num_shots (integer, default 5). "
        "Returns JSON template for storyboard."
    )
    
    def _run(
        self, 
        creative_brief: str = "", 
        num_shots: int = 5
    ) -> str:
        """Generate storyboard structure template."""
        
        # Handle if agent passes empty or invalid input
        if not creative_brief:
            creative_brief = "Scene description from brief"
        
        if not isinstance(num_shots, int) or num_shots < 1:
            num_shots = 5
            
        template = {
            "storyboard": [
                {
                    "shot_number": f"{str(i+1).zfill(3)}",
                    "shot_type": "Wide Shot",
                    "framing_description": "Describe composition here",
                    "action_description": "Describe what happens in this shot",
                    "camera_movement": "Static",
                    "duration_seconds": 5,
                    "visual_notes": "Lighting and mood notes"
                }
                for i in range(num_shots)
            ],
            "metadata": {
                "total_shots": num_shots,
                "scene_description": creative_brief[:100]
            }
        }
        
        return json.dumps(template, indent=2)