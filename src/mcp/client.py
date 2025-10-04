"""
MCP Client for CrewAI Agents
Provides interface to MCP server tools and resources
"""

# Try official MCP, fall back to mock
try:
    from mcp.client import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    print("Using official MCP SDK")
except ImportError:
    from .mcp_mock import ClientSession, StdioServerParameters, stdio_client
    print("Using mock MCP implementation")

from typing import Dict, Any, List, Optional
import logging
import asyncio

logger = logging.getLogger(__name__)


class FilmPrevisMCPClient:
    """MCP Client wrapper for agents to access tools and resources"""
    
    def __init__(self, server_script: str = None):
        """
        Initialize MCP client
        
        Args:
            server_script: Path to server script (for stdio transport)
        """
        self.server_script = server_script or "python -m src.mcp.server"
        self.session: Optional[ClientSession] = None
        self.tools_cache: Dict[str, Any] = {}
        self.resources_cache: Dict[str, Any] = {}
        self._connected = False
    
    async def connect(self):
        """Connect to MCP server"""
        if self._connected:
            logger.warning("MCP client already connected")
            return
        
        try:
            # Create server parameters for stdio transport
            server_params = StdioServerParameters(
                command="python",
                args=["-m", "src.mcp.server"],
                env=None
            )
            
            # Connect via stdio
            logger.info("Connecting to MCP server via stdio...")
            
            read, write = await stdio_client(server_params)
            self.session = ClientSession(read, write)
            
            await self.session.initialize()
            
            # Load capabilities
            await self._load_capabilities()
            
            self._connected = True
            logger.info("✓ MCP client connected successfully")
            
        except Exception as e:
            logger.error(f"Failed to connect to MCP server: {e}")
            raise
    
    async def _load_capabilities(self):
        """Load available tools and resources from server"""
        if not self.session:
            return
        
        try:
            # List tools
            tools_result = await self.session.list_tools()
            self.tools_cache = {
                tool.name: tool 
                for tool in tools_result.tools
            }
            
            # List resources
            resources_result = await self.session.list_resources()
            self.resources_cache = {
                resource.uri: resource 
                for resource in resources_result.resources
            }
            
            logger.info(
                f"MCP capabilities loaded: {len(self.tools_cache)} tools, "
                f"{len(self.resources_cache)} resources"
            )
            
        except Exception as e:
            logger.error(f"Error loading capabilities: {e}")
    
    # ==================== Memory Operations ====================
    
    async def store_storyboard(
        self,
        job_id: str,
        creative_brief: str,
        storyboard: Dict,
        feedback: Dict
    ) -> bool:
        """
        Store storyboard in persistent memory
        
        Args:
            job_id: Unique job identifier
            creative_brief: Creative brief text
            storyboard: Storyboard JSON
            feedback: Feedback dict with scores
        
        Returns:
            True if stored successfully
        """
        if not self._connected:
            logger.warning("MCP client not connected")
            return False
        
        try:
            result = await self.session.call_tool(
                "store_storyboard_memory",
                arguments={
                    "job_id": job_id,
                    "creative_brief": creative_brief,
                    "storyboard": storyboard,
                    "feedback": feedback
                }
            )
            
            success = result.content[0].text if result.content else False
            logger.info(f"Storyboard stored: {job_id}")
            return bool(success)
            
        except Exception as e:
            logger.error(f"Error storing storyboard: {e}")
            return False
    
    async def get_storyboard_history(
        self,
        user_id: Optional[str] = None,
        tags: Optional[List[str]] = None,
        min_score: float = 7.0,
        limit: int = 5
    ) -> List[Dict]:
        """
        Retrieve past storyboards from memory
        
        Args:
            user_id: Filter by user
            tags: Filter by tags
            min_score: Minimum average score
            limit: Max results
        
        Returns:
            List of storyboard dicts
        """
        if not self._connected:
            logger.warning("MCP client not connected")
            return []
        
        try:
            result = await self.session.call_tool(
                "retrieve_storyboard_history",
                arguments={
                    "user_id": user_id,
                    "tags": tags or [],
                    "min_score": min_score,
                    "limit": limit
                }
            )
            
            if result.content:
                import json
                data = json.loads(result.content[0].text)
                return data.get("storyboards", [])
            
            return []
            
        except Exception as e:
            logger.error(f"Error retrieving history: {e}")
            return []
    
    # ==================== Production Data ====================
    
    async def check_equipment(
        self,
        equipment_type: str,
        date: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Check equipment availability and specs
        
        Args:
            equipment_type: Type of equipment
            date: Date in YYYY-MM-DD format
        
        Returns:
            Equipment information dict
        """
        if not self._connected:
            logger.warning("MCP client not connected")
            return {}
        
        try:
            result = await self.session.call_tool(
                "check_equipment_availability",
                arguments={
                    "equipment_type": equipment_type,
                    "date": date
                }
            )
            
            if result.content:
                import json
                return json.loads(result.content[0].text)
            
            return {}
            
        except Exception as e:
            logger.error(f"Error checking equipment: {e}")
            return {}
    
    async def get_location_data(
        self,
        location_name: str
    ) -> Dict[str, Any]:
        """
        Get location information
        
        Args:
            location_name: Name of location
        
        Returns:
            Location details dict
        """
        if not self._connected:
            logger.warning("MCP client not connected")
            return {}
        
        try:
            result = await self.session.call_tool(
                "get_location_info",
                arguments={
                    "location_name": location_name
                }
            )
            
            if result.content:
                import json
                return json.loads(result.content[0].text)
            
            return {}
            
        except Exception as e:
            logger.error(f"Error getting location data: {e}")
            return {}
    
    # ==================== Reference Materials ====================
    
    async def search_references(
        self,
        query: str,
        style: Optional[str] = None,
        limit: int = 10
    ) -> List[str]:
        """
        Search reference materials
        
        Args:
            query: Search query
            style: Visual style filter
            limit: Max results
        
        Returns:
            List of reference URLs/descriptions
        """
        if not self._connected:
            logger.warning("MCP client not connected")
            return []
        
        try:
            result = await self.session.call_tool(
                "search_reference_images",
                arguments={
                    "query": query,
                    "style": style,
                    "limit": limit
                }
            )
            
            if result.content:
                import json
                data = json.loads(result.content[0].text)
                return data.get("references", [])
            
            return []
            
        except Exception as e:
            logger.error(f"Error searching references: {e}")
            return []
    
    # ==================== Resource Access ====================
    
    async def read_resource(self, uri: str) -> str:
        """
        Read MCP resource by URI
        
        Args:
            uri: Resource URI (e.g., "storyboard://history/123")
        
        Returns:
            Resource contents as string
        """
        if not self._connected:
            logger.warning("MCP client not connected")
            return ""
        
        try:
            result = await self.session.read_resource(uri)
            
            if result.contents:
                return result.contents[0].text
            
            return ""
            
        except Exception as e:
            logger.error(f"Error reading resource: {e}")
            return ""
    
    # ==================== Lifecycle ====================
    
    async def disconnect(self):
        """Disconnect from MCP server"""
        if not self._connected:
            return
        
        try:
            if self.session:
                # Close session
                # Note: MCP SDK may handle cleanup automatically
                self.session = None
            
            self._connected = False
            logger.info("✓ MCP client disconnected")
            
        except Exception as e:
            logger.error(f"Error disconnecting: {e}")
    
    def is_connected(self) -> bool:
        """Check if client is connected"""
        return self._connected
    
    async def __aenter__(self):
        """Async context manager entry"""
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.disconnect()