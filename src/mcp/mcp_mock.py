"""
Mock MCP Implementation for Testing
This replaces the official MCP SDK 
"""

class Server:
    """Mock MCP Server"""
    def __init__(self, name):
        self.name = name
        self.tools = {}
        self.resources = {}
        self.prompts = {}
    
    def tool(self):
        """Decorator for tools"""
        def decorator(func):
            self.tools[func.__name__] = func
            return func
        return decorator
    
    def resource(self, uri):
        """Decorator for resources"""
        def decorator(func):
            self.resources[uri] = func
            return func
        return decorator
    
    def prompt(self):
        """Decorator for prompts"""
        def decorator(func):
            self.prompts[func.__name__] = func
            return func
        return decorator
    
    async def run(self):
        """Mock run"""
        print(f"Mock MCP Server '{self.name}' running...")


class ClientSession:
    """Mock MCP Client Session"""
    def __init__(self, read_stream=None, write_stream=None):
        self.connected = False
        self.tools = []
        self.resources = []
    
    async def initialize(self):
        """Mock initialize"""
        self.connected = True
        print("Mock MCP Client connected")
    
    async def list_tools(self):
        """Mock list tools"""
        from types import SimpleNamespace
        return SimpleNamespace(tools=[])
    
    async def list_resources(self):
        """Mock list resources"""
        from types import SimpleNamespace
        return SimpleNamespace(resources=[])
    
    async def call_tool(self, name, arguments=None):
        """Mock call tool"""
        from types import SimpleNamespace
        return SimpleNamespace(content=[SimpleNamespace(text="{}")])
    
    async def read_resource(self, uri):
        """Mock read resource"""
        from types import SimpleNamespace
        return SimpleNamespace(contents=[SimpleNamespace(text="{}")])
    
    async def close(self):
        """Mock close"""
        self.connected = False


class StdioServerParameters:
    """Mock stdio parameters"""
    def __init__(self, command, args, env=None):
        self.command = command
        self.args = args
        self.env = env


async def stdio_client(params):
    """Mock stdio client"""
    # Return mock read/write streams
    return None, None


# Mock types module
class TextContent:
    def __init__(self, type, text):
        self.type = type
        self.text = text