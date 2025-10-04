"""
MCP Server for Film Pre-visualization
Exposes tools, resources, and prompts for storyboard generation
"""

# Try official MCP, fall back to mock
try:
    from mcp.server import Server
    from mcp.types import Tool, Resource, TextContent
    print("Using official MCP SDK")
except ImportError:
    from .mcp_mock import Server, TextContent
    print("Using mock MCP implementation")
    Tool = dict
    Resource = dict

from typing import Any, Dict, List
import logging
import json
from pathlib import Path

logger = logging.getLogger(__name__)


class FilmPrevisServer:
    """MCP Server exposing tools, resources, and prompts for film previs"""
    
    def __init__(self, memory_dir: str = "mcp_memory"):
        """Initialize MCP server"""
        self.server = Server("film-previs-mcp")
        self.memory_dir = Path(memory_dir)
        self.memory_dir.mkdir(exist_ok=True)
        
        self.setup_tools()
        self.setup_resources()
        self.setup_prompts()
        
        logger.info(f"FilmPrevisServer initialized with memory_dir: {memory_dir}")
    
    def setup_tools(self):
        """Register MCP tools"""
        
        @self.server.tool()
        async def store_storyboard_memory(
            job_id: str,
            creative_brief: str,
            storyboard: dict,
            feedback: dict
        ) -> Dict[str, Any]:
            """
            Store storyboard in persistent memory for future reference.
            
            Args:
                job_id: Unique job identifier
                creative_brief: Creative brief text
                storyboard: Storyboard JSON structure
                feedback: Feedback scores and notes
            
            Returns:
                Success status and storage location
            """
            try:
                from .tools.memory_tool import StoryboardMemory
                
                memory = StoryboardMemory(str(self.memory_dir))
                success = memory.store_storyboard(
                    job_id=job_id,
                    creative_brief=creative_brief,
                    storyboard=storyboard,
                    feedback=feedback
                )
                
                return {
                    "success": success,
                    "job_id": job_id,
                    "message": "Storyboard stored successfully"
                }
            except Exception as e:
                logger.error(f"Error storing storyboard: {e}")
                return {"success": False, "error": str(e)}
        
        @self.server.tool()
        async def retrieve_storyboard_history(
            user_id: str = None,
            tags: List[str] = None,
            min_score: float = 7.0,
            limit: int = 5
        ) -> Dict[str, Any]:
            """
            Retrieve past storyboards from memory.
            
            Args:
                user_id: Filter by user ID (optional)
                tags: Filter by tags like ["noir", "action"]
                min_score: Minimum average score (0-10)
                limit: Maximum number of results
            
            Returns:
                List of matching storyboards
            """
            try:
                from .tools.memory_tool import StoryboardMemory
                
                memory = StoryboardMemory(str(self.memory_dir))
                results = memory.retrieve_similar_storyboards(
                    tags=tags,
                    min_score=min_score,
                    limit=limit
                )
                
                return {
                    "success": True,
                    "count": len(results),
                    "storyboards": results
                }
            except Exception as e:
                logger.error(f"Error retrieving history: {e}")
                return {"success": False, "error": str(e), "storyboards": []}
        
        @self.server.tool()
        async def check_equipment_availability(
            equipment_type: str,
            date: str = None
        ) -> Dict[str, Any]:
            """
            Check equipment availability from production database.
            
            Args:
                equipment_type: Type of equipment (e.g., "camera", "lighting")
                date: Date in YYYY-MM-DD format
            
            Returns:
                Equipment details and availability
            """
            try:
                from .tools.production_tool import ProductionDatabase
                
                db = ProductionDatabase()
                result = db.check_equipment_availability(equipment_type, date)
                
                return {
                    "success": True,
                    **result
                }
            except Exception as e:
                logger.error(f"Error checking equipment: {e}")
                return {"success": False, "error": str(e)}
        
        @self.server.tool()
        async def get_location_info(
            location_name: str
        ) -> Dict[str, Any]:
            """
            Get detailed location information.
            
            Args:
                location_name: Name of location
            
            Returns:
                Location details, permits, weather
            """
            try:
                from .tools.production_tool import ProductionDatabase
                
                db = ProductionDatabase()
                result = db.get_location_info(location_name)
                
                return {
                    "success": True,
                    **result
                }
            except Exception as e:
                logger.error(f"Error getting location info: {e}")
                return {"success": False, "error": str(e)}
        
        @self.server.tool()
        async def search_reference_images(
            query: str,
            style: str = None,
            limit: int = 10
        ) -> Dict[str, Any]:
            """
            Search for reference images and film clips.
            
            Args:
                query: Search query
                style: Visual style filter (e.g., "noir", "documentary")
                limit: Maximum results
            
            Returns:
                List of reference materials
            """
            try:
                # Mock implementation - in production, connect to image API
                references = [
                    f"Reference: {query} - example {i+1}"
                    for i in range(min(limit, 5))
                ]
                
                return {
                    "success": True,
                    "query": query,
                    "style": style,
                    "count": len(references),
                    "references": references
                }
            except Exception as e:
                logger.error(f"Error searching references: {e}")
                return {"success": False, "error": str(e), "references": []}
    
    def setup_resources(self):
        """Register MCP resources"""
        
        @self.server.resource("storyboard://history/{job_id}")
        async def get_storyboard_history(uri: str) -> str:
            """Access historical storyboard by job ID"""
            try:
                job_id = uri.split("/")[-1]
                storyboard_file = self.memory_dir / f"{job_id}.json"
                
                if storyboard_file.exists():
                    with open(storyboard_file, 'r') as f:
                        data = json.load(f)
                    return json.dumps(data, indent=2)
                else:
                    return json.dumps({"error": "Storyboard not found"})
            except Exception as e:
                return json.dumps({"error": str(e)})
        
        @self.server.resource("equipment://catalog")
        async def get_equipment_catalog(uri: str) -> str:
            """Access complete equipment catalog"""
            try:
                from .tools.production_tool import ProductionDatabase
                db = ProductionDatabase()
                return json.dumps(db.equipment_catalog, indent=2)
            except Exception as e:
                return json.dumps({"error": str(e)})
        
        @self.server.resource("location://database")
        async def get_location_database(uri: str) -> str:
            """Access location database"""
            try:
                from .tools.production_tool import ProductionDatabase
                db = ProductionDatabase()
                return json.dumps(db.location_database, indent=2)
            except Exception as e:
                return json.dumps({"error": str(e)})
    
    def setup_prompts(self):
        """Register MCP prompts"""
        
        @self.server.prompt()
        async def storyboard_revision_prompt(
            previous_storyboard: dict,
            feedback: dict
        ) -> List[TextContent]:
            """
            Generate revision prompt with context from previous iteration.
            
            Args:
                previous_storyboard: Previous storyboard JSON
                feedback: Feedback from reviewers
            
            Returns:
                Formatted revision prompt
            """
            prompt_text = f"""
REVISION REQUIRED

Previous Storyboard Summary:
- Total shots: {len(previous_storyboard.get('storyboard', []))}

Creative Feedback (Score: {feedback.get('creative_score', 'N/A')}/10):
{chr(10).join(f"- {note}" for note in feedback.get('revision_notes', []))}

Technical Feedback (Score: {feedback.get('feasibility_score', 'N/A')}/10):
{chr(10).join(f"- {note}" for note in feedback.get('constraints_flagged', []))}

Please revise the storyboard addressing these specific concerns while maintaining the core creative vision.
"""
            
            return [TextContent(type="text", text=prompt_text)]
    
    async def run(self, transport: str = "stdio"):
        """
        Start MCP server
        
        Args:
            transport: Transport type ("stdio" or "sse")
        """
        logger.info(f"Starting FilmPrevis MCP server with {transport} transport")
        
        if transport == "stdio":
            # Run with stdio transport
            import sys
            from mcp.server.stdio import stdio_server
            
            async with stdio_server() as (read_stream, write_stream):
                await self.server.run(
                    read_stream,
                    write_stream,
                    self.server.create_initialization_options()
                )
        else:
            # Run with SSE transport
            await self.server.run()


async def main():
    """Main entry point for standalone server"""
    server = FilmPrevisServer()
    await server.run()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())