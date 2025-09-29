"""
Film Pre-visualization Crew
Main crew orchestration using crewAI framework.
"""

import os
from pathlib import Path
from typing import Dict, Any
import yaml
from dotenv import load_dotenv

from crewai import Agent, Crew, Task, Process
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.llms import Ollama

from .tools.storyboard_tool import StoryboardGeneratorTool


class FilmPrevisCrew:
    """Film Pre-visualization Crew"""
    
    def __init__(self):
        """Initialize crew with LLM configuration."""
        load_dotenv()
        
        # Load configuration files
        config_dir = Path(__file__).parent / 'config'
        
        with open(config_dir / 'agents.yaml', 'r') as f:
            self.agents_config = yaml.safe_load(f)
        
        with open(config_dir / 'tasks.yaml', 'r') as f:
            self.tasks_config = yaml.safe_load(f)
        
        with open(config_dir / 'llms.yaml', 'r') as f:
            self.llms_config = yaml.safe_load(f)
        
        # Initialize LLM
        self.llm = self._initialize_llm()
        
    def _initialize_llm(self):
        """Initialize the appropriate LLM based on configuration."""
        provider = os.getenv('LLM_PROVIDER', 'gemini')
        api_key = os.getenv('GEMINI_API_KEY')
        
        if provider == 'gemini':
            if not api_key:
                raise ValueError("GEMINI_API_KEY not found")
            
            os.environ['GEMINI_API_KEY'] = api_key  # Set for litellm
            return "gemini/gemini-flash-lite-latest"
        
        elif provider == 'local_llm':
            return "ollama/llama3.2"
        
        else:
            raise ValueError(f"Unknown LLM provider: {provider}")
    
    def create_agents(self):
        """Create all agents."""
        return {
            'producer': Agent(
                role=self.agents_config['producer_agent']['role'],
                goal=self.agents_config['producer_agent']['goal'],
                backstory=self.agents_config['producer_agent']['backstory'],
                verbose=self.agents_config['producer_agent']['verbose'],
                allow_delegation=self.agents_config['producer_agent']['allow_delegation'],
                llm=self.llm
            ),
            'director': Agent(
                role=self.agents_config['director_agent']['role'],
                goal=self.agents_config['director_agent']['goal'],
                backstory=self.agents_config['director_agent']['backstory'],
                verbose=self.agents_config['director_agent']['verbose'],
                allow_delegation=self.agents_config['director_agent']['allow_delegation'],
                llm=self.llm
            ),
            'visualization': Agent(
                role=self.agents_config['visualization_agent']['role'],
                goal=self.agents_config['visualization_agent']['goal'],
                backstory=self.agents_config['visualization_agent']['backstory'],
                verbose=self.agents_config['visualization_agent']['verbose'],
                allow_delegation=self.agents_config['visualization_agent']['allow_delegation'],
                llm=self.llm
            ),
            'technical': Agent(
                role=self.agents_config['technical_supervisor_agent']['role'],
                goal=self.agents_config['technical_supervisor_agent']['goal'],
                backstory=self.agents_config['technical_supervisor_agent']['backstory'],
                verbose=self.agents_config['technical_supervisor_agent']['verbose'],
                allow_delegation=self.agents_config['technical_supervisor_agent']['allow_delegation'],
                llm=self.llm
            )
        }
    
    def create_tasks(self, agents):
        """Create all tasks."""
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
        """Create the crew."""
        agents = self.create_agents()
        tasks = self.create_tasks(agents)
        
        return Crew(
            agents=list(agents.values()),
            tasks=list(tasks.values()),
            process=Process.sequential,
            verbose=True
        )