"""
System Diagnostic Script
Run this first to check if everything is set up correctly
"""

import sys
import os
from pathlib import Path
import subprocess

def print_header(text):
    """Print section header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def check_python():
    """Check Python version"""
    print_header("1. Checking Python Version")
    version = sys.version_info
    print(f"   Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 10:
        print("   ✓ Python version OK (3.10+)")
        return True
    else:
        print("   ✗ Python 3.10+ required")
        return False

def check_ollama():
    """Check if Ollama is installed and running"""
    print_header("2. Checking Ollama")
    
    # Check if ollama command exists
    try:
        result = subprocess.run(
            ["ollama", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        print(f"   ✓ Ollama installed: {result.stdout.strip()}")
    except FileNotFoundError:
        print("   ✗ Ollama not found. Install from: https://ollama.ai")
        return False
    except Exception as e:
        print(f"   ⚠ Error checking Ollama: {e}")
        return False
    
    # Check if Ollama is running
    try:
        import requests
        response = requests.get("http://localhost:11434", timeout=2)
        if response.status_code == 200:
            print("   ✓ Ollama service running")
        else:
            print("   ⚠ Ollama service not responding properly")
            return False
    except Exception as e:
        print("   ✗ Ollama service not running")
        print("   → Run: ollama serve")
        return False
    
    # Check if model is installed
    try:
        result = subprocess.run(
            ["ollama", "list"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if "llama3.2" in result.stdout:
            print("   ✓ llama3.2 model installed")
        else:
            print("   ⚠ llama3.2 model not found")
            print("   → Run: ollama pull llama3.2")
            return False
    except Exception as e:
        print(f"   ⚠ Could not check models: {e}")
    
    return True

def check_directories():
    """Check if required directories exist"""
    print_header("3. Checking Directory Structure")
    
    required_dirs = [
        "src/mcp",
        "src/mcp/tools",
        "src/mcp/resources",
        "src/mcp/prompts",
        "src/film_previs_crew",
        "mcp_memory",
        "outputs",
        "logs",
        "jobs"
    ]
    
    all_exist = True
    for dir_path in required_dirs:
        path = Path(dir_path)
        if path.exists():
            print(f"   ✓ {dir_path}")
        else:
            print(f"   ✗ {dir_path} - MISSING")
            all_exist = False
    
    return all_exist

def check_files():
    """Check if required files exist"""
    print_header("4. Checking Required Files")
    
    required_files = [
        "src/mcp/__init__.py",
        "src/mcp/server.py",
        "src/mcp/client.py",
        "src/mcp/tools/__init__.py",
        "src/mcp/tools/memory_tool.py",
        "src/mcp/tools/production_tool.py",
        "src/mcp/tools/filesystem_tool.py",
        "src/mcp/tools/reference_tool.py",
        "src/mcp/resources/__init__.py",
        "src/mcp/resources/storyboard_resources.py",
        "src/mcp/prompts/__init__.py",
        "src/mcp/prompts/storyboard_prompts.py",
        "src/film_previs_crew/tools/mcp_integration.py",
        "src/film_previs_crew/config/mcp.yaml",
        ".env"
    ]
    
    all_exist = True
    for file_path in required_files:
        path = Path(file_path)
        if path.exists():
            size = path.stat().st_size
            print(f"   ✓ {file_path} ({size} bytes)")
        else:
            print(f"   ✗ {file_path} - MISSING")
            all_exist = False
    
    return all_exist

def check_dependencies():
    """Check if Python dependencies are installed"""
    print_header("5. Checking Python Dependencies")
    
    required_packages = [
        "crewai",
        "langchain",
        "pydantic",
        "fastapi",
        "httpx",
        "aiofiles"
    ]
    
    all_installed = True
    for package in required_packages:
        try:
            __import__(package)
            print(f"   ✓ {package}")
        except ImportError:
            print(f"   ✗ {package} - NOT INSTALLED")
            all_installed = False
    
    return all_installed

def check_env():
    """Check .env configuration"""
    print_header("6. Checking .env Configuration")
    
    if not Path(".env").exists():
        print("   ✗ .env file not found")
        return False
    
    required_vars = {
        "LLM_PROVIDER": "local_llm",
        "LOCAL_LLM_URL": "http://localhost:11434",
        "LOCAL_LLM_MODEL": "llama3.2",
        "MCP_ENABLED": "true",
        "MAX_ITERATIONS": None  # Any value OK
    }
    
    from dotenv import load_dotenv
    load_dotenv()
    
    all_correct = True
    for var, expected in required_vars.items():
        value = os.getenv(var)
        if value:
            if expected and value != expected:
                print(f"   ⚠ {var}={value} (expected: {expected})")
                all_correct = False
            else:
                print(f"   ✓ {var}={value}")
        else:
            print(f"   ✗ {var} - NOT SET")
            all_correct = False
    
    return all_correct

def test_imports():
    """Test if MCP modules can be imported"""
    print_header("7. Testing Module Imports")
    
    test_imports = [
        ("src.mcp.server", "FilmPrevisServer"),
        ("src.mcp.client", "FilmPrevisMCPClient"),
        ("src.mcp.tools.memory_tool", "StoryboardMemory"),
        ("src.mcp.tools.production_tool", "ProductionDatabase"),
        ("src.mcp.tools.filesystem_tool", "FilesystemTool"),
        ("src.mcp.tools.reference_tool", "ReferenceTool"),
    ]
    
    all_success = True
    for module_name, class_name in test_imports:
        try:
            module = __import__(module_name, fromlist=[class_name])
            getattr(module, class_name)
            print(f"   ✓ {module_name}.{class_name}")
        except Exception as e:
            print(f"   ✗ {module_name}.{class_name} - {e}")
            all_success = False
    
    return all_success

def main():
    """Run all diagnostic checks"""
    print("\n" + "🔍 SYSTEM DIAGNOSTIC CHECK" + "\n")
    print("This script will verify your setup is correct.")
    
    results = {
        "Python Version": check_python(),
        "Ollama": check_ollama(),
        "Directories": check_directories(),
        "Files": check_files(),
        "Dependencies": check_dependencies(),
        "Environment": check_env(),
        "Imports": test_imports()
    }
    
    # Summary
    print_header("SUMMARY")
    
    passed = sum(results.values())
    total = len(results)
    
    for check, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"   {status} - {check}")
    
    print(f"\n   Score: {passed}/{total}")
    
    if passed == total:
        print("\n   🎉 ALL CHECKS PASSED! You're ready to test.")
        print("\n   Next step: Run individual component tests")
        print("   → python test_memory.py")
        print("   → python test_production.py")
        print("   → python test_references.py")
        print("   → python test_simple_workflow.py")
    else:
        print("\n   ⚠ Some checks failed. Please fix the issues above.")
        print("\n   Common fixes:")
        print("   1. Install Ollama: https://ollama.ai")
        print("   2. Pull model: ollama pull llama3.2")
        print("   3. Create missing directories: mkdir mcp_memory logs outputs")
        print("   4. Copy artifact files to correct locations")
        print("   5. Install dependencies: pip install -r requirements.txt")
        print("   6. Configure .env file")
    
    return 0 if passed == total else 1

if __name__ == "__main__":
    sys.exit(main())