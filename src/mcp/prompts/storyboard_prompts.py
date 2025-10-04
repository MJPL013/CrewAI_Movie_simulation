"""
MCP Prompts for Storyboard Generation
Reusable prompt templates for different scenarios
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass


@dataclass
class PromptTemplate:
    """Template for MCP prompts"""
    name: str
    description: str
    template: str
    variables: List[str]


class StoryboardPrompts:
    """Collection of storyboard prompt templates"""
    
    # ==================== Revision Prompts ====================
    
    REVISION_PROMPT = PromptTemplate(
        name="revision_prompt",
        description="Prompt for revising storyboard based on feedback",
        template="""
STORYBOARD REVISION REQUIRED

Previous Iteration Summary:
- Total Shots: {num_shots}
- Creative Score: {creative_score}/10
- Technical Score: {technical_score}/10

Creative Feedback:
{creative_feedback}

Technical Feedback:
{technical_feedback}

MCP Context Available:
{mcp_context}

Instructions:
Please revise the storyboard addressing the specific concerns above while maintaining 
the core creative vision. Use the MCP context (similar past storyboards, equipment 
availability, location constraints) to make informed decisions.

Focus on:
1. Addressing all revision notes
2. Maintaining visual coherence
3. Ensuring technical feasibility
4. Leveraging successful patterns from similar past work
""",
        variables=[
            "num_shots", "creative_score", "technical_score",
            "creative_feedback", "technical_feedback", "mcp_context"
        ]
    )
    
    # ==================== Initial Generation Prompts ====================
    
    INITIAL_BRIEF_PROMPT = PromptTemplate(
        name="initial_brief_prompt",
        description="Prompt for creating initial creative brief with MCP context",
        template="""
CREATE CREATIVE BRIEF

Scene Description:
{scene_description}

MCP Enhanced Context:
{mcp_context}

Available Resources:
- Similar successful storyboards: {num_similar}
- Equipment checked: {equipment_available}
- Location data: {location_available}

Instructions:
Create a comprehensive creative brief (300-800 words) that includes:
1. Core Narrative: What story are we telling?
2. Emotional Tone: What should the audience feel?
3. Visual Style: Color palette, lighting mood, composition
4. Pacing: Rhythm and tempo
5. Key Moments: Critical story beats
6. Reference Points: Learn from similar past work

Consider the available resources and constraints from the MCP context.
""",
        variables=[
            "scene_description", "mcp_context", "num_similar",
            "equipment_available", "location_available"
        ]
    )
    
    # ==================== Equipment-Focused Prompts ====================
    
    EQUIPMENT_CONSTRAINT_PROMPT = PromptTemplate(
        name="equipment_constraint_prompt",
        description="Prompt focusing on equipment constraints",
        template="""
EQUIPMENT-CONSTRAINED STORYBOARD

Scene Requirements:
{scene_requirements}

Available Equipment (from MCP):
{equipment_list}

Budget Constraint: ${budget_limit}/day

Instructions:
Create a storyboard that works within these equipment constraints:
1. Use only available equipment listed above
2. Stay within budget
3. Suggest alternatives if preferred equipment unavailable
4. Optimize for equipment strengths

Consider:
- Which cameras work best for this scene type?
- What lighting setup is realistic with available gear?
- Can we achieve the visual style with current resources?
""",
        variables=["scene_requirements", "equipment_list", "budget_limit"]
    )
    
    # ==================== Location-Focused Prompts ====================
    
    LOCATION_PROMPT = PromptTemplate(
        name="location_prompt",
        description="Prompt focusing on location specifics",
        template="""
LOCATION-SPECIFIC STORYBOARD

Location Details (from MCP):
Name: {location_name}
Type: {location_type}
Features: {location_features}
Restrictions: {location_restrictions}
Weather: {weather_conditions}

Scene Vision:
{scene_vision}

Instructions:
Design shots that leverage this location's strengths and work within its constraints:
1. Use location features creatively
2. Respect all restrictions
3. Plan for weather conditions
4. Maximize location value

Consider:
- How can we use the location's natural features?
- What shots work best in this space?
- Are there any permit or access limitations?
""",
        variables=[
            "location_name", "location_type", "location_features",
            "location_restrictions", "weather_conditions", "scene_vision"
        ]
    )
    
    # ==================== Style Reference Prompts ====================
    
    STYLE_REFERENCE_PROMPT = PromptTemplate(
        name="style_reference_prompt",
        description="Prompt using visual style references",
        template="""
STYLE-DRIVEN STORYBOARD

Target Style: {target_style}

Reference Materials (from MCP):
{reference_materials}

Similar Successful Storyboards:
{similar_storyboards}

Scene Description:
{scene_description}

Instructions:
Create a storyboard that captures the target visual style:
1. Study the reference materials
2. Learn from similar successful storyboards
3. Maintain style consistency across all shots
4. Balance artistic vision with technical feasibility

Consider:
- What made the reference storyboards successful?
- How can we replicate that style with available resources?
- What shot types best convey this aesthetic?
""",
        variables=[
            "target_style", "reference_materials",
            "similar_storyboards", "scene_description"
        ]
    )
    
    # ==================== Technical Review Prompts ====================
    
    TECHNICAL_REVIEW_PROMPT = PromptTemplate(
        name="technical_review_prompt",
        description="Prompt for technical feasibility review with MCP data",
        template="""
TECHNICAL FEASIBILITY REVIEW

Storyboard to Review:
{storyboard_json}

Production Context (from MCP):
Equipment Available: {equipment_summary}
Location Details: {location_summary}
Budget: ${budget}/day
Timeline: {timeline}

Similar Projects Analysis:
{similar_projects_analysis}

Instructions:
Evaluate technical feasibility considering:
1. Equipment Requirements vs Availability
2. Location Constraints
3. Budget Implications
4. Safety Concerns
5. Timeline Feasibility

Provide:
- Feasibility score (1-10)
- Specific constraints flagged
- Alternative suggestions if score < 7
- Cost estimates based on real equipment rates

Use MCP data to give accurate, data-driven assessments.
""",
        variables=[
            "storyboard_json", "equipment_summary", "location_summary",
            "budget", "timeline", "similar_projects_analysis"
        ]
    )
    
    # ==================== Helper Methods ====================
    
    @staticmethod
    def format_prompt(template: PromptTemplate, **kwargs) -> str:
        """
        Format a prompt template with provided values
        
        Args:
            template: PromptTemplate to format
            **kwargs: Values for template variables
            
        Returns:
            Formatted prompt string
        """
        # Check for missing variables
        missing = set(template.variables) - set(kwargs.keys())
        if missing:
            raise ValueError(f"Missing required variables: {missing}")
        
        return template.template.format(**kwargs)
    
    @staticmethod
    def get_revision_prompt(
        num_shots: int,
        creative_score: float,
        technical_score: float,
        creative_feedback: str,
        technical_feedback: str,
        mcp_context: str
    ) -> str:
        """Generate revision prompt"""
        return StoryboardPrompts.format_prompt(
            StoryboardPrompts.REVISION_PROMPT,
            num_shots=num_shots,
            creative_score=creative_score,
            technical_score=technical_score,
            creative_feedback=creative_feedback,
            technical_feedback=technical_feedback,
            mcp_context=mcp_context
        )
    
    @staticmethod
    def get_initial_brief_prompt(
        scene_description: str,
        mcp_context: str,
        num_similar: int = 0,
        equipment_available: bool = False,
        location_available: bool = False
    ) -> str:
        """Generate initial creative brief prompt"""
        return StoryboardPrompts.format_prompt(
            StoryboardPrompts.INITIAL_BRIEF_PROMPT,
            scene_description=scene_description,
            mcp_context=mcp_context,
            num_similar=num_similar,
            equipment_available="Yes" if equipment_available else "No",
            location_available="Yes" if location_available else "No"
        )
    
    @staticmethod
    def get_equipment_constraint_prompt(
        scene_requirements: str,
        equipment_list: str,
        budget_limit: int
    ) -> str:
        """Generate equipment-constrained prompt"""
        return StoryboardPrompts.format_prompt(
            StoryboardPrompts.EQUIPMENT_CONSTRAINT_PROMPT,
            scene_requirements=scene_requirements,
            equipment_list=equipment_list,
            budget_limit=budget_limit
        )
    
    @staticmethod
    def get_location_prompt(
        location_name: str,
        location_type: str,
        location_features: str,
        location_restrictions: str,
        weather_conditions: str,
        scene_vision: str
    ) -> str:
        """Generate location-specific prompt"""
        return StoryboardPrompts.format_prompt(
            StoryboardPrompts.LOCATION_PROMPT,
            location_name=location_name,
            location_type=location_type,
            location_features=location_features,
            location_restrictions=location_restrictions,
            weather_conditions=weather_conditions,
            scene_vision=scene_vision
        )
    
    @staticmethod
    def get_style_reference_prompt(
        target_style: str,
        reference_materials: str,
        similar_storyboards: str,
        scene_description: str
    ) -> str:
        """Generate style-driven prompt"""
        return StoryboardPrompts.format_prompt(
            StoryboardPrompts.STYLE_REFERENCE_PROMPT,
            target_style=target_style,
            reference_materials=reference_materials,
            similar_storyboards=similar_storyboards,
            scene_description=scene_description
        )
    
    @staticmethod
    def get_technical_review_prompt(
        storyboard_json: str,
        equipment_summary: str,
        location_summary: str,
        budget: int,
        timeline: str,
        similar_projects_analysis: str
    ) -> str:
        """Generate technical review prompt"""
        return StoryboardPrompts.format_prompt(
            StoryboardPrompts.TECHNICAL_REVIEW_PROMPT,
            storyboard_json=storyboard_json,
            equipment_summary=equipment_summary,
            location_summary=location_summary,
            budget=budget,
            timeline=timeline,
            similar_projects_analysis=similar_projects_analysis
        )


# Example usage functions
def create_revision_prompt_from_feedback(
    previous_storyboard: Dict,
    creative_review: Dict,
    technical_review: Dict,
    mcp_context: str
) -> str:
    """
    Create revision prompt from feedback dictionaries
    
    Args:
        previous_storyboard: Previous storyboard dict
        creative_review: Creative review dict
        technical_review: Technical review dict
        mcp_context: MCP context string
        
    Returns:
        Formatted revision prompt
    """
    num_shots = len(previous_storyboard.get('storyboard', []))
    
    # Format creative feedback
    creative_feedback = ""
    for note in creative_review.get('revision_notes', []):
        creative_feedback += f"- {note}\n"
    
    # Format technical feedback
    technical_feedback = ""
    for constraint in technical_review.get('constraints_flagged', []):
        technical_feedback += f"- {constraint}\n"
    for suggestion in technical_review.get('alternative_suggestions', []):
        technical_feedback += f"- SUGGESTION: {suggestion}\n"
    
    return StoryboardPrompts.get_revision_prompt(
        num_shots=num_shots,
        creative_score=creative_review.get('creative_score', 0),
        technical_score=technical_review.get('feasibility_score', 0),
        creative_feedback=creative_feedback,
        technical_feedback=technical_feedback,
        mcp_context=mcp_context
    )