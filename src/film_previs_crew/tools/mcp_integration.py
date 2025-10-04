"""
MCP Integration Tool for CrewAI Agents
Provides a wrapper to easily use MCP features within CrewAI tasks
"""

from typing import Any, Dict, List, Optional
from crewai.tools import BaseTool
from pydantic import BaseModel, Field
import asyncio
import logging

logger = logging.getLogger(__name__)


class MCPQueryInput(BaseModel):
    """Input schema for MCP queries"""
    query_type: str = Field(
        ..., 
        description="Type of MCP query: 'memory', 'equipment', 'location', or 'reference'"
    )
    query_params: Dict[str, Any] = Field(
        default_factory=dict,
        description="Parameters for the query"
    )


class MCPIntegrationTool(BaseTool):
    """
    Tool that integrates MCP capabilities into CrewAI workflows.
    Allows agents to query MCP server for context, equipment, locations, etc.
    """
    
    name: str = "MCP Integration Tool"
    description: str = (
        "Query the Model Context Protocol (MCP) server for additional context. "
        "Supports: 'memory' (past storyboards), 'equipment' (availability), "
        "'location' (facility info), 'reference' (visual references). "
        "Input: query_type and query_params as JSON."
    )
    
    mcp_client: Any = None  # Will be set during initialization
    
    def __init__(self, mcp_client=None, **kwargs):
        """
        Initialize with MCP client
        
        Args:
            mcp_client: FilmPrevisMCPClient instance
        """
        super().__init__(**kwargs)
        self.mcp_client = mcp_client
    
    def _run(
        self, 
        query_type: str,
        query_params: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Execute MCP query synchronously (wrapper for async)
        
        Args:
            query_type: Type of query ('memory', 'equipment', 'location', 'reference')
            query_params: Query parameters
            
        Returns:
            Query results as formatted string
        """
        if not self.mcp_client or not self.mcp_client.is_connected():
            return "MCP client not available or not connected."
        
        query_params = query_params or {}
        
        # Run async query in sync context
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        result = loop.run_until_complete(
            self._run_async(query_type, query_params)
        )
        
        return result
    
    async def _run_async(
        self,
        query_type: str,
        query_params: Dict[str, Any]
    ) -> str:
        """
        Execute MCP query asynchronously
        
        Args:
            query_type: Type of query
            query_params: Query parameters
            
        Returns:
            Formatted query results
        """
        try:
            if query_type == "memory":
                return await self._query_memory(query_params)
            
            elif query_type == "equipment":
                return await self._query_equipment(query_params)
            
            elif query_type == "location":
                return await self._query_location(query_params)
            
            elif query_type == "reference":
                return await self._query_references(query_params)
            
            else:
                return f"Unknown query type: {query_type}"
                
        except Exception as e:
            logger.error(f"MCP query error: {e}")
            return f"Error executing MCP query: {str(e)}"
    
    async def _query_memory(self, params: Dict[str, Any]) -> str:
        """Query storyboard memory"""
        tags = params.get('tags', [])
        min_score = params.get('min_score', 7.0)
        limit = params.get('limit', 5)
        
        results = await self.mcp_client.get_storyboard_history(
            tags=tags,
            min_score=min_score,
            limit=limit
        )
        
        if not results:
            return "No similar storyboards found in memory."
        
        output = f"Found {len(results)} similar storyboard(s):\n\n"
        
        for i, sb in enumerate(results, 1):
            entry = sb.get('entry', {})
            output += f"{i}. {entry.get('creative_brief_summary', 'N/A')}\n"
            output += f"   Scores: Creative {entry.get('creative_score', 'N/A')}/10, "
            output += f"Technical {entry.get('technical_score', 'N/A')}/10\n"
            output += f"   Tags: {', '.join(entry.get('tags', []))}\n"
            output += f"   Shots: {entry.get('num_shots', 0)}\n\n"
        
        return output
    
    async def _query_equipment(self, params: Dict[str, Any]) -> str:
        """Query equipment availability"""
        equipment_type = params.get('equipment_type', 'camera')
        date = params.get('date')
        
        result = await self.mcp_client.check_equipment(
            equipment_type=equipment_type,
            date=date
        )
        
        if not result.get('results'):
            return f"No equipment found for '{equipment_type}'."
        
        output = f"Equipment: {equipment_type}\n"
        output += f"Category: {result.get('category', 'N/A')}\n\n"
        
        for name, specs in list(result.get('results', {}).items())[:5]:
            available = "✓ Available" if specs.get('available') else "✗ Unavailable"
            output += f"{name}\n"
            output += f"  Status: {available}\n"
            output += f"  Daily Rate: ${specs.get('daily_rate', 'N/A')}\n"
            
            suitable = specs.get('suitable_for', [])
            if suitable:
                output += f"  Suitable for: {', '.join(suitable[:3])}\n"
            
            output += "\n"
        
        # Add recommendations
        recommendations = result.get('recommendations', [])
        if recommendations:
            output += "Recommendations:\n"
            for rec in recommendations[:3]:
                output += f"  • {rec.get('name')}: {rec.get('reason')}\n"
        
        return output
    
    async def _query_location(self, params: Dict[str, Any]) -> str:
        """Query location information"""
        location_name = params.get('location_name', '')
        
        if not location_name:
            return "Error: location_name parameter required."
        
        result = await self.mcp_client.get_location_data(location_name)
        
        if 'error' in result:
            return f"Location not found: {result['error']}"
        
        output = f"Location: {result.get('name', 'N/A')}\n"
        output += f"Type: {result.get('type', 'N/A')}\n"
        output += f"Size: {result.get('size', 'N/A')}\n"
        output += f"Daily Rate: ${result.get('daily_rate', 'N/A')}\n"
        output += f"Permits Required: {'Yes' if result.get('permits_required') else 'No'}\n\n"
        
        # Features
        features = result.get('features', [])
        if features:
            output += "Features:\n"
            for feature in features[:5]:
                output += f"  • {feature}\n"
            output += "\n"
        
        # Weather
        weather = result.get('weather', {})
        if weather:
            output += "Weather:\n"
            output += f"  Current: {weather.get('current', 'N/A')}\n"
            output += f"  Temperature: {weather.get('temperature', 'N/A')}\n"
            output += f"  Forecast: {weather.get('forecast_3day', 'N/A')}\n"
            output += f"  Golden Hour: {weather.get('golden_hour', 'N/A')}\n\n"
        
        # Restrictions
        restrictions = result.get('restrictions', [])
        if restrictions:
            output += "Restrictions:\n"
            for restriction in restrictions:
                output += f"  • {restriction}\n"
        
        return output
    
    async def _query_references(self, params: Dict[str, Any]) -> str:
        """Query reference materials"""
        query = params.get('query', '')
        style = params.get('style')
        limit = params.get('limit', 10)
        
        if not query:
            return "Error: query parameter required."
        
        results = await self.mcp_client.search_references(
            query=query,
            style=style,
            limit=limit
        )
        
        if not results:
            return f"No reference materials found for '{query}'."
        
        output = f"Reference Materials for '{query}'"
        if style:
            output += f" (Style: {style})"
        output += f":\n\n"
        
        for i, ref in enumerate(results, 1):
            output += f"{i}. {ref}\n"
        
        return output


class MCPContextTool(BaseTool):
    """
    Tool to retrieve enriched context from MCP for the current scene.
    Simplified interface for agents.
    """
    
    name: str = "Get MCP Context"
    description: str = (
        "Retrieve enriched context from MCP including similar past storyboards, "
        "equipment availability, and production constraints. "
        "Input: scene_description (string)"
    )
    
    mcp_client: Any = None
    
    def __init__(self, mcp_client=None, **kwargs):
        super().__init__(**kwargs)
        self.mcp_client = mcp_client
    
    def _run(self, scene_description: str) -> str:
        """
        Get comprehensive MCP context for a scene
        
        Args:
            scene_description: Description of the scene
            
        Returns:
            Formatted context information
        """
        if not self.mcp_client or not self.mcp_client.is_connected():
            return "MCP context not available."
        
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
        
        result = loop.run_until_complete(
            self._get_context_async(scene_description)
        )
        
        return result
    
    async def _get_context_async(self, scene_description: str) -> str:
        """Get context asynchronously"""
        output = "MCP ENRICHED CONTEXT:\n"
        output += "="*60 + "\n\n"
        
        # Extract tags from description
        tags = self._extract_tags(scene_description)
        
        # Get similar storyboards
        if tags:
            similar = await self.mcp_client.get_storyboard_history(
                tags=tags,
                min_score=7.0,
                limit=3
            )
            
            if similar:
                output += "SIMILAR PAST STORYBOARDS:\n"
                for i, sb in enumerate(similar, 1):
                    entry = sb.get('entry', {})
                    output += f"{i}. {entry.get('creative_brief_summary', 'N/A')}\n"
                    output += f"   Scores: {entry.get('creative_score', 'N/A')}/10, "
                    output += f"{entry.get('technical_score', 'N/A')}/10\n\n"
        
        # Get equipment info
        equipment = await self.mcp_client.check_equipment("camera")
        if equipment.get('results'):
            output += "AVAILABLE EQUIPMENT:\n"
            for name, specs in list(equipment.get('results', {}).items())[:3]:
                if specs.get('available'):
                    output += f"  • {name}: ${specs.get('daily_rate')}/day\n"
            output += "\n"
        
        # Add general recommendations
        output += "Use this context to inform your creative and technical decisions.\n"
        
        return output
    
    def _extract_tags(self, text: str) -> List[str]:
        """Extract tags from text"""
        keywords = [
            "noir", "action", "dialogue", "interrogation", "chase",
            "tension", "romantic", "comedy", "horror", "thriller"
        ]
        return [kw for kw in keywords if kw.lower() in text.lower()]


# Convenience function to create MCP tools
def create_mcp_tools(mcp_client) -> List[BaseTool]:
    """
    Create all MCP tools for CrewAI agents
    
    Args:
        mcp_client: FilmPrevisMCPClient instance
        
    Returns:
        List of MCP tools
    """
    return [
        MCPIntegrationTool(mcp_client=mcp_client),
        MCPContextTool(mcp_client=mcp_client)
    ]