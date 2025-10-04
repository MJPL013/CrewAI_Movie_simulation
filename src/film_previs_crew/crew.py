"""
Film Pre-visualization Crew with MCP Integration
Main crew orchestration using crewAI framework
"""

import os
from pathlib import Path
from typing import Dict, Any, Optional
import yaml
from dotenv import load_dotenv
import logging

from crewai import Agent, Crew, Task, Process

# MCP imports
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
try:
    from src.mcp.client import FilmPrevisMCPClient
except ImportError:
    from src.mcp.simple_client import SimpleMCPClient as FilmPrevisMCPClient

logger = logging.getLogger(__name__)


class FilmPrevisCrew:
    """Film Pre-visualization Crew with MCP support"""
    
    def __init__(self):
        """Initialize crew with LLM and MCP configuration."""
        load_dotenv()
        
        # Load configuration files
        config_dir = Path(__file__).parent / 'config'
        
        with open(config_dir / 'agents.yaml', 'r') as f:
            self.agents_config = yaml.safe_load(f)
        
        with open(config_dir / 'tasks.yaml', 'r') as f:
            self.tasks_config = yaml.safe_load(f)
        
        with open(config_dir / 'llms.yaml', 'r') as f:
            self.llms_config = yaml.safe_load(f)
        
        # Load MCP configuration
        try:
            with open(config_dir / 'mcp.yaml', 'r') as f:
                self.mcp_config = yaml.safe_load(f)
        except FileNotFoundError:
            logger.warning("MCP config not found, using defaults")
            self.mcp_config = {"tools": {"memory": {"enabled": False}}}
        
        # Initialize LLM
        self.llm = self._initialize_llm()
        
        # Initialize MCP client
        self.mcp_client: Optional[FilmPrevisMCPClient] = None
        self.mcp_enabled = os.getenv('MCP_ENABLED', 'true').lower() == 'true'
        
        if self.mcp_enabled:
            self.mcp_client = FilmPrevisMCPClient()
            logger.info("MCP client initialized (not yet connected)")
        else:
            logger.info("MCP disabled by configuration")
    
    def _initialize_llm(self):
        """Initialize the appropriate LLM based on configuration."""
        provider = os.getenv('LLM_PROVIDER', 'gemini')
        api_key = os.getenv('GEMINI_API_KEY')
        
        if provider == 'gemini':
            if not api_key:
                raise ValueError("GEMINI_API_KEY not found in environment")
            
            os.environ['GEMINI_API_KEY'] = api_key
            return "gemini/gemini-flash-lite-latest"
        
        elif provider == 'local_llm':
            return "ollama/llama3.2"
        
        else:
            raise ValueError(f"Unknown LLM provider: {provider}")
    
    async def connect_mcp(self):
        """Connect to MCP server"""
        if self.mcp_client and not self.mcp_client.is_connected():
            try:
                await self.mcp_client.connect()
                logger.info("✓ MCP client connected to server")
            except Exception as e:
                logger.error(f"Failed to connect MCP client: {e}")
                self.mcp_enabled = False
    
    async def disconnect_mcp(self):
        """Disconnect from MCP server"""
        if self.mcp_client and self.mcp_client.is_connected():
            try:
                await self.mcp_client.disconnect()
                logger.info("✓ MCP client disconnected")
            except Exception as e:
                logger.error(f"Error disconnecting MCP: {e}")
    
    def create_agents(self):
        """Create all agents with MCP context"""
        
        # Build MCP context string for agent backstories
        mcp_context = ""
        if self.mcp_enabled and self.mcp_client:
            mcp_context = """
            
            IMPORTANT: You have access to MCP (Model Context Protocol) tools:
            
            Memory Tools:
            - retrieve_storyboard_history: Get similar past storyboards for reference
            - store_storyboard_memory: Save successful storyboards for future use
            
            Production Tools:
            - check_equipment_availability: Verify camera/lighting availability and specs
            - get_location_info: Get location details, permits, and weather
            - search_reference_images: Find reference materials and inspiration
            
            Use these tools to make informed, data-driven decisions based on 
            real production constraints and past successful work.
            """
        
        return {
            'producer': Agent(
                role=self.agents_config['producer_agent']['role'],
                goal=self.agents_config['producer_agent']['goal'],
                backstory=self.agents_config['producer_agent']['backstory'] + mcp_context,
                verbose=self.agents_config['producer_agent']['verbose'],
                allow_delegation=self.agents_config['producer_agent']['allow_delegation'],
                llm=self.llm
            ),
            'director': Agent(
                role=self.agents_config['director_agent']['role'],
                goal=self.agents_config['director_agent']['goal'],
                backstory=self.agents_config['director_agent']['backstory'] + mcp_context,
                verbose=self.agents_config['director_agent']['verbose'],
                allow_delegation=self.agents_config['director_agent']['allow_delegation'],
                llm=self.llm
            ),
            'visualization': Agent(
                role=self.agents_config['visualization_agent']['role'],
                goal=self.agents_config['visualization_agent']['goal'],
                backstory=self.agents_config['visualization_agent']['backstory'] + mcp_context,
                verbose=self.agents_config['visualization_agent']['verbose'],
                allow_delegation=self.agents_config['visualization_agent']['allow_delegation'],
                llm=self.llm
            ),
            'technical': Agent(
                role=self.agents_config['technical_supervisor_agent']['role'],
                goal=self.agents_config['technical_supervisor_agent']['goal'],
                backstory=self.agents_config['technical_supervisor_agent']['backstory'] + mcp_context,
                verbose=self.agents_config['technical_supervisor_agent']['verbose'],
                allow_delegation=self.agents_config['technical_supervisor_agent']['allow_delegation'],
                llm=self.llm
            )
        }
    
    def create_tasks(self, agents):
        """Create all tasks"""
        return {
            'brief': Task(
                description=self.tasks_config['creative_brief_task']['description'],
                expected_output=self.tasks_config['creative_brief_task']['expected_output'],
                agent=agents['director']
            ),
            'storyboard': Task(
                description=self.tasks_config['storyboard_generation_task']['description'],
                expected_output=self.tasks_config['storyboard_generation_task']['expected_output'],
                agent=agents['visualization']
            ),
            'creative_review': Task(
                description=self.tasks_config['creative_review_task']['description'],
                expected_output=self.tasks_config['creative_review_task']['expected_output'],
                agent=agents['director']
            ),
            'technical_review': Task(
                description=self.tasks_config['technical_review_task']['description'],
                expected_output=self.tasks_config['technical_review_task']['expected_output'],
                agent=agents['technical']
            )
        }
    
    def create_crew(self):
        """Create the crew"""
        agents = self.create_agents()
        tasks = self.create_tasks(agents)
        
        return Crew(
            agents=list(agents.values()),
            tasks=list(tasks.values()),
            process=Process.sequential,
            verbose=True
        )