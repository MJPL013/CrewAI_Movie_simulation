"""
Project Context Manager with MCP Support
Maintains shared state across all agents during the workflow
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
    Maintains all shared state for the pre-visualization workflow with MCP support.
    
    Attributes:
        creative_brief: The director's creative brief
        current_storyboard: Latest storyboard version
        feedback_history: Complete history of all feedback iterations
        iteration_count: Current iteration number
        is_approved: Whether the workflow has been approved
        max_iterations: Maximum allowed iterations
        
        MCP-specific attributes:
        mcp_enabled: Whether MCP features are enabled
        similar_storyboards: Similar past storyboards from MCP memory
        equipment_data: Equipment availability from production DB
        location_data: Location information from production DB
        reference_materials: Reference images/videos from MCP
        mcp_metadata: Additional MCP-related metadata
    """
    
    creative_brief: Optional[str] = None
    current_storyboard: Optional[Dict[str, Any]] = None
    feedback_history: List[FeedbackRecord] = field(default_factory=list)
    iteration_count: int = 0
    is_approved: bool = False
    max_iterations: int = 5
    
    # MCP-related fields
    mcp_enabled: bool = False
    similar_storyboards: List[Dict] = field(default_factory=list)
    equipment_data: Optional[Dict] = None
    location_data: Optional[Dict] = None
    reference_materials: List[str] = field(default_factory=list)
    mcp_metadata: Dict[str, Any] = field(default_factory=dict)
    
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
        - Creative score >= 8 AND Technical score >= 7 AND no critical blockers
        """
        both_approved = (
            creative_review.get('approved', False) and 
            technical_review.get('approved', False)
        )
        
        scores_sufficient = (
            creative_review.get('creative_score', 0) >= 8 and 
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
    
    # ==================== MCP Context Methods ====================
    
    def add_mcp_context(
        self,
        similar_storyboards: Optional[List[Dict]] = None,
        equipment_data: Optional[Dict] = None,
        location_data: Optional[Dict] = None,
        references: Optional[List[str]] = None,
        metadata: Optional[Dict] = None
    ):
        """
        Add MCP-retrieved context to the project.
        
        Args:
            similar_storyboards: List of similar past storyboards
            equipment_data: Equipment availability information
            location_data: Location details and constraints
            references: Reference materials (images/videos)
            metadata: Additional metadata
        """
        if similar_storyboards:
            self.similar_storyboards = similar_storyboards
        
        if equipment_data:
            self.equipment_data = equipment_data
        
        if location_data:
            self.location_data = location_data
        
        if references:
            self.reference_materials = references
        
        if metadata:
            self.mcp_metadata.update(metadata)
    
    def get_enriched_context(self) -> str:
        """
        Get context enriched with MCP data for agent prompts.
        
        Returns:
            Formatted context string with all MCP data
        """
        context_parts = [f"# Creative Brief\n{self.creative_brief}\n"]
        
        if not self.mcp_enabled:
            return "\n".join(context_parts)
        
        # Add similar storyboards
        if self.similar_storyboards:
            context_parts.append("\n# Similar Past Storyboards (for reference)")
            for i, sb in enumerate(self.similar_storyboards[:3], 1):
                entry = sb.get('entry', {})
                context_parts.append(
                    f"\n## Reference {i}:\n"
                    f"- Brief: {entry.get('creative_brief_summary', 'N/A')}\n"
                    f"- Shots: {entry.get('num_shots', 0)}\n"
                    f"- Scores: Creative {entry.get('creative_score', 0)}/10, "
                    f"Technical {entry.get('technical_score', 0)}/10\n"
                    f"- Tags: {', '.join(entry.get('tags', []))}"
                )
        
        # Add equipment data
        if self.equipment_data:
            context_parts.append("\n# Available Equipment")
            results = self.equipment_data.get('results', {})
            
            if results:
                context_parts.append("\n## Equipment Found:")
                for name, specs in list(results.items())[:3]:
                    available = "✓ Available" if specs.get('available') else "✗ Unavailable"
                    rate = specs.get('daily_rate', 'N/A')
                    context_parts.append(
                        f"\n### {name}\n"
                        f"- Status: {available}\n"
                        f"- Daily Rate: ${rate}\n"
                        f"- Suitable for: {', '.join(specs.get('suitable_for', []))}"
                    )
            
            # Add recommendations
            recommendations = self.equipment_data.get('recommendations', [])
            if recommendations:
                context_parts.append("\n## Recommendations:")
                for rec in recommendations[:2]:
                    context_parts.append(
                        f"- {rec.get('name')}: {rec.get('reason')}"
                    )
        
        # Add location data
        if self.location_data:
            context_parts.append("\n# Location Information")
            
            if 'error' not in self.location_data:
                loc_name = self.location_data.get('name', 'Unknown')
                loc_type = self.location_data.get('type', 'N/A')
                rate = self.location_data.get('daily_rate', 'N/A')
                
                context_parts.append(
                    f"\n## {loc_name}\n"
                    f"- Type: {loc_type}\n"
                    f"- Daily Rate: ${rate}\n"
                    f"- Permits Required: {'Yes' if self.location_data.get('permits_required') else 'No'}"
                )
                
                # Weather info
                weather = self.location_data.get('weather', {})
                if weather:
                    context_parts.append(
                        f"\n### Weather:\n"
                        f"- Current: {weather.get('current', 'N/A')}\n"
                        f"- Temperature: {weather.get('temperature', 'N/A')}\n"
                        f"- Forecast: {weather.get('forecast_3day', 'N/A')}\n"
                        f"- Golden Hour: {weather.get('golden_hour', 'N/A')}"
                    )
                
                # Features
                features = self.location_data.get('features', [])
                if features:
                    context_parts.append(
                        f"\n### Features:\n" + 
                        "\n".join(f"- {f}" for f in features[:5])
                    )
        
        # Add reference materials
        if self.reference_materials:
            context_parts.append(
                f"\n# Reference Materials\n"
                f"Found {len(self.reference_materials)} reference images/videos for inspiration."
            )
        
        return "\n".join(context_parts)
    
    def get_mcp_summary(self) -> Dict[str, Any]:
        """
        Get summary of MCP data used in generation.
        
        Returns:
            Dict with MCP usage statistics
        """
        return {
            "mcp_enabled": self.mcp_enabled,
            "similar_storyboards_count": len(self.similar_storyboards),
            "equipment_data_available": self.equipment_data is not None,
            "location_data_available": self.location_data is not None,
            "reference_materials_count": len(self.reference_materials),
            "metadata": self.mcp_metadata
        }
    
    # ==================== Export Methods ====================
    
    def export_summary(self) -> Dict[str, Any]:
        """Export complete project summary including MCP data."""
        summary = {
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
        
        # Add MCP data if enabled
        if self.mcp_enabled:
            summary['mcp_context'] = self.get_mcp_summary()
        
        return summary
    
    def export_mcp_context_file(self) -> Dict[str, Any]:
        """
        Export MCP context as separate file.
        
        Returns:
            Dict containing all MCP context data
        """
        return {
            "mcp_enabled": self.mcp_enabled,
            "timestamp": datetime.now().isoformat(),
            "similar_storyboards": [
                {
                    "job_id": sb.get('entry', {}).get('job_id'),
                    "summary": sb.get('entry', {}).get('creative_brief_summary'),
                    "scores": {
                        "creative": sb.get('entry', {}).get('creative_score'),
                        "technical": sb.get('entry', {}).get('technical_score')
                    },
                    "tags": sb.get('entry', {}).get('tags', [])
                }
                for sb in self.similar_storyboards
            ],
            "equipment_data": self.equipment_data,
            "location_data": self.location_data,
            "reference_materials": self.reference_materials,
            "metadata": self.mcp_metadata
        }