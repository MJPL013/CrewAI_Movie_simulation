# Film Pre-Visualization with MCP Integration

Multi-agent AI system for automated storyboard generation with Model Context Protocol (MCP) support for enhanced context, persistent memory, and real-time production data.

---

## 🆕 What's New with MCP?

### **Before MCP:**
- ❌ No memory of past storyboards
- ❌ No real-time equipment/location data
- ❌ Agents generate in isolation
- ❌ No learning from successful patterns

### **After MCP:**
- ✅ **Persistent Memory**: Retrieves similar past storyboards
- ✅ **Production Database**: Real-time equipment availability
- ✅ **Location Intelligence**: Weather, permits, facility details
- ✅ **Reference Materials**: Automated visual reference search
- ✅ **Context Enrichment**: Agents make informed decisions

---

## 📋 Prerequisites

- **Python 3.10+**
- **pip** package manager
- **Google Gemini API key** OR **Ollama** (local LLM)
- **Git** for cloning

---

## 🚀 Quick Start

### **Step 1: Clone Repository**

```bash
git clone https://github.com/mjpl013/crewai_movie_simulation.git
cd crewai_movie_simulation
git checkout feature/api-integration
```

### **Step 2: Create Virtual Environment**

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### **Step 3: Install Dependencies**

```bash
pip install -r requirements.txt
```

### **Step 4: Create Directories**

```bash
# Windows
mkdir logs, outputs, jobs, mcp_memory

# macOS/Linux
mkdir -p logs outputs jobs mcp_memory
```

### **Step 5: Configure Environment**

```bash
cp .env.example .env
```

Edit `.env`:
```bash
# Minimum required configuration
GEMINI_API_KEY=your_actual_api_key_here
MCP_ENABLED=true
MCP_MOCK_MODE=true
```

Get API key: [Google AI Studio](https://makersuite.google.com/app/apikey)

### **Step 6: Run the System**

#### **Option A: Direct Workflow (CLI)**
```bash
python -m src.film_previs_crew.main
```

#### **Option B: FastAPI Server (Web UI)**
```bash
python run_api.py
```

Then open: http://127.0.0.1:8000

---

## 🎯 Usage Examples

### **Example 1: Basic Storyboard Generation**

**Via Web UI:**
1. Navigate to http://127.0.0.1:8000
2. Enter creative prompt:
   ```
   Create a tense noir interrogation scene. Detective vs suspect.
   High contrast lighting. Build psychological tension.
   ```
3. Click "Generate Storyboard"
4. Watch real-time iteration progress
5. Download final storyboard

**Via API:**
```bash
curl -X POST http://127.0.0.1:8000/api/previs/create \
  -H "Content-Type: application/json" \
  -d '{
    "creative_prompt": "Two characters in cafe. Intimate dialogue. Natural lighting.",
    "max_iterations": 5,
    "llm_provider": "gemini",
    "mcp_enabled": true
  }'
```

### **Example 2: Check MCP Memory**

```bash
# Get similar storyboards
curl "http://127.0.0.1:8000/api/mcp/history?tags=noir,interrogation&min_score=7.0"
```

