# Film Pre-Visualization Agentic Workflow - Stage 1

Multi-agent system using CrewAI to automate film pre-visualization through iterative feedback between creative and technical agents.

---

## Overview.

This system translates a director's creative vision into technically feasible storyboard sequences through collaboration between specialized AI agents:

- **Producer Agent**: Orchestrates the workflow
- **Director Agent**: Maintains creative vision and reviews for artistic coherence
- **Visualization Agent**: Generates structured storyboard descriptions
- **Technical Supervisor Agent**: Evaluates feasibility and proposes alternatives

The agents work through an iterative feedback loop until both creative and technical approval is achieved.

---

## Project Structure

```
film_previs_project/
│
├── src/
│   └── film_previs_crew/
│       ├── config/
│       │   ├── agents.yaml           # Agent role definitions
│       │   ├── tasks.yaml            # Task descriptions
│       │   └── llms.yaml             # LLM configurations
│       │
│       ├── tools/
│       │   ├── __init__.py
│       │   └── storyboard_tool.py    # Storyboard generation tool
│       │
│       ├── utils/
│       │   ├── __init__.py
│       │   ├── context_manager.py    # Shared state management
│       │   └── validators.py         # Data validation utilities
│       │
│       ├── __init__.py
│       ├── crew.py                   # Main crew orchestration
│       └── main.py                   # Execution script
│
├── outputs/                          # Generated storyboards and reports
├── logs/                             # Workflow logs
├── .env                              # Environment configuration
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Prerequisites

- Python 3.10 or higher
- pip package manager
- Google Gemini API key OR Ollama (for local LLM)

---

## Installation

### 1. Clone/Download Project

```bash
cd film_previs_project
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS/Linux)
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install crewai langchain langchain-google-genai langchain-community pydantic pyyaml python-dotenv
```

### 4. Create Directory Structure

```bash
# Windows
mkdir logs outputs
echo. > logs\.gitkeep
echo. > outputs\.gitkeep

# macOS/Linux
mkdir -p logs outputs
touch logs/.gitkeep outputs/.gitkeep
```

---

## Configuration

### 1. Environment Setup

Create `.env` file in project root:

```bash
# LLM Provider ('gemini' or 'local_llm')
LLM_PROVIDER=gemini

# Google Gemini API Key (required if using gemini)
GOOGLE_API_KEY=your_actual_api_key_here

# Local LLM Configuration (required if using local_llm)
LOCAL_LLM_URL=http://localhost:11434

# Workflow Settings
MAX_ITERATIONS=5
LOG_LEVEL=INFO
```

### 2. Get Gemini API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create/select project
3. Generate API key
4. Add to `.env` file

### 3. Alternative: Local LLM Setup

If using Ollama instead of Gemini:

```bash
# Install Ollama from https://ollama.ai/download

# Pull model
ollama pull llama3.2

# Update .env
LLM_PROVIDER=local_llm
```

---

## Usage

### Basic Execution

```bash
python -m src.film_previs_crew.main
```

### What Happens

1. **Creative Brief Generation**: Director agent analyzes the prompt and creates detailed creative brief
2. **Storyboard Generation**: Visualization agent generates structured shot descriptions
3. **Review Loop**: 
   - Director reviews creative alignment (score 1-10)
   - Technical Supervisor reviews feasibility (score 1-10)
   - If approved (creative ≥8, technical ≥7), exit loop
   - Otherwise, regenerate storyboard with feedback
4. **Output Generation**: Saves all artifacts to timestamped directory

### Expected Runtime

- **With Gemini API**: 2-5 minutes
- **With Local LLM**: 5-10 minutes

---

## Output Files

After successful execution, check `outputs/previs_TIMESTAMP/`:

```
outputs/previs_20250929_154533/
├── creative_brief.md          # Director's vision document (300-800 words)
├── storyboard_final.json      # Machine-readable storyboard data
├── storyboard_final.md        # Human-readable storyboard with shot details
├── iteration_log.json         # Complete feedback history with scores
└── feasibility_report.md      # Technical assessment and constraints
```

### Sample Storyboard Structure

Each shot includes:
- Shot number (001, 002, etc.)
- Shot type (Wide, Medium, Close-up, etc.)
- Framing description
- Action description
- Camera movement
- Duration estimate (seconds)
- Visual notes (lighting, mood, color)

---

## Customization

### Change Creative Prompt

Edit `src/film_previs_crew/main.py` at line ~349:

```python
CREATIVE_PROMPT = """
Your scene description here...
"""
```

### Adjust Approval Thresholds

Edit `src/film_previs_crew/utils/context_manager.py` at line ~82:

```python
scores_sufficient = (
    creative_review.get('creative_score', 0) >= 8 and  # Change threshold
    technical_review.get('feasibility_score', 0) >= 7   # Change threshold
)
```

### Change Max Iterations

Update `.env`:

```bash
MAX_ITERATIONS=10  # Default is 5
```

### Switch LLM Models

Edit `config/llms.yaml`:

```yaml
gemini:
  provider: google
  model: gemini-1.5-pro  # Options: gemini-pro, gemini-1.5-flash, gemini-1.5-pro
  temperature: 0.7
  max_tokens: 2048
```

---

## Troubleshooting

### "GOOGLE_API_KEY not found"

Verify `.env` file exists and contains valid API key:
```bash
cat .env  # Linux/Mac
type .env  # Windows
```

### "Module 'crewai' not found"

Ensure virtual environment is activated and dependencies installed:
```bash
pip list | grep crewai
```

### "Max iterations reached without approval"

This is expected behavior. Increase `MAX_ITERATIONS` in `.env` or adjust approval thresholds.

### Unicode encoding errors (Windows)

Already handled in code with UTF-8 encoding. If issues persist, run:
```bash
chcp 65001  # Set console to UTF-8
```

### Local LLM not responding

Verify Ollama is running:
```bash
ollama list  # Check installed models
curl http://localhost:11434  # Test server
```

---

## Workflow Architecture

### Hierarchical Process

```
Producer Agent (Manager)
    ├── Director Agent → Creative Brief
    ├── Visualization Agent → Storyboard
    ├── Director Agent → Creative Review
    └── Technical Supervisor Agent → Technical Review
         ↓
    Feedback Loop (max 5 iterations)
         ↓
    Approved Output
```

### Approval Criteria

Exit loop when:
- Both agents explicitly approve **OR**
- Creative score ≥ 8/10 **AND** Technical score ≥ 7/10 **AND** No critical blockers

### Data Flow

1. User prompt → Creative brief (text)
2. Creative brief → Storyboard (JSON)
3. Storyboard → Reviews (JSON with scores)
4. Reviews → Approval check
5. If not approved → Regenerate storyboard (go to step 2)
6. If approved → Save outputs

---

## Limitations

- **No visual generation**: Produces text-based storyboard descriptions only
- **No true feedback incorporation**: Each iteration regenerates from scratch rather than refining based on specific notes
- **Single scene focus**: Designed for individual scenes, not full sequences
- **No persistent memory**: Each run starts fresh with no memory of previous sessions

---

## Technical Notes

### Why No Decorators?

The original design called for `@agent`, `@task`, `@crew` decorators from `crewai.project`, but these are deprecated in current CrewAI versions. The implementation uses manual agent/task creation instead, which provides equivalent functionality with more explicit control.

### Context Management

The `ProjectContext` class maintains shared state across all agents during workflow execution, including:
- Current creative brief
- Current storyboard version
- Complete feedback history
- Iteration counter
- Approval status

### Validation

Two validator classes ensure data integrity:
- `FeedbackValidator`: Validates review JSON structure
- `StoryboardValidator`: Validates storyboard JSON structure

Both use Pydantic schemas for type checking.

---

## License

This is a proof-of-concept implementation for educational purposes.


