"""
Simplified MCP Client - No external dependencies
Works directly with our tools
"""

from typing import Dict, Any, List, Optional
import logging

logger = logging.getLogger(__name__)


class SimpleMCPClient:
    """Simplified MCP client that works directly with tools"""
    
    def __init__(self):
        self._connected = False
        self.memory_tool = None
        self.production_tool = None
        self.reference_tool = None
    
    async def connect(self):
        """Initialize tools"""
        try:
            from .tools.memory_tool import StoryboardMemory
            from .tools.production_tool import ProductionDatabase
            from .tools.reference_tool import ReferenceTool
            
            self.memory_tool = StoryboardMemory("mcp_memory")
            self.production_tool = ProductionDatabase()
            self.reference_tool = ReferenceTool("references")
            
            self._connected = True
            logger.info("✓ Simple MCP client connected")
        except Exception as e:
            logger.error(f"Error connecting: {e}")
            raise
    
    async def disconnect(self):
        """Cleanup"""
        self._connected = False
        logger.info("✓ Simple MCP client disconnected")
    
    def is_connected(self) -> bool:
        """Check connection status"""
        return self._connected
    
    async def get_storyboard_history(
        self,
        tags: Optional[List[str]] = None,
        min_score: float = 7.0,
        limit: int = 5
    ) -> List[Dict]:
        """Get storyboard history"""
        if not self._connected:
            return []
        
        return self.memory_tool.retrieve_similar_storyboards(
            tags=tags,
            min_score=min_score,
            limit=limit
        )
    
    async def store_storyboard(
        self,
        job_id: str,
        creative_brief: str,
        storyboard: Dict,
        feedback: Dict
    ) -> bool:
        """Store storyboard"""
        if not self._connected:
            return False
        
        return self.memory_tool.store_storyboard(
            job_id=job_id,
            creative_brief=creative_brief,
            storyboard=storyboard,
            feedback=feedback
        )
    
    async def check_equipment(
        self,
        equipment_type: str,
        date: Optional[str] = None
    ) -> Dict:
        """Check equipment"""
        if not self._connected:
            return {}
        
        return self.production_tool.check_equipment_availability(
            equipment_type, date
        )
    
    async def get_location_data(self, location_name: str) -> Dict:
        """Get location data"""
        if not self._connected:
            return {}
        
        return self.production_tool.get_location_info(location_name)
    
    async def search_references(
        self,
        query: str,
        style: Optional[str] = None,
        limit: int = 10
    ) -> List[str]:
        """Search references"""
        if not self._connected:
            return []
        
        result = self.reference_tool.search_references(
            query=query,
            style=style,
            limit=limit
        )
        
        if result.get("success"):
            # Return list of reference strings
            refs = []
            results = result.get("results", {})
            
            for film in results.get("films", []):
                refs.append(f"Film: {film['title']} ({film['year']})")
            
            for tech in results.get("techniques", []):
                refs.append(f"Technique: {tech['name']}")
            
            return refs
        
        return []