I can see the README.md has become corrupted with massive duplication. Here's the clean, complete README you should use:

```markdown
# 🤖 Sidekick - AI-Powered Personal Assistant

An intelligent AI assistant built with **LangGraph**, **Google Gemini 2.5 Flash**, and **Gradio** that can search the web, browse websites, execute Python code, and manage files.

---

## ✨ Features

- **🔍 Web Search**: Real-time internet search using DuckDuckGo (no API key needed!)
- **🌐 Web Browsing**: Headless browser automation with Playwright
- **🐍 Python Execution**: Run Python code for calculations and data processing
- **📁 File Management**: Create, read, and manage files in a sandboxed environment
- **🔗 MCP Integration**: Model Context Protocol with Playwright MCP for extensibility
- **💬 Conversational Memory**: Remembers context throughout your conversation

---

## 🏗️ Architecture

Sidekick uses a **LangGraph StateGraph** workflow:

```
(START) → Agent Node → [Needs Tools?]
             ↑              |
             |            Yes
             |              |
             |              ↓
             +-------- Tool Node
                           |
                          No
                           |
                           ↓
                        (END)
```

**Components:**
1. **Agent Node**: Gemini 2.5 Flash analyzes tasks and decides which tools to use
2. **Tool Node**: Executes selected tools (browser, search, code, files, MCP)
3. **State Management**: Maintains conversation history and context
4. **Conditional Routing**: Loops until task completion

---

## 📦 Prerequisites

**Required:**
- Python 3.12+
- Node.js 18+ (for MCP tools)
- Google API key ([Get here](https://makersuite.google.com/app/apikey))

**No other API keys needed!** DuckDuckGo search is completely free.

---

## 🚀 Installation

### 1. Create Virtual Environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 2. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 3. Install Playwright Browsers

```powershell
playwright install chromium
```

### 4. Install DuckDuckGo Search

```powershell
pip install ddgs
```

### 5. Verify Node.js

```powershell
node --version  # Should show v18+
```

### 6. Configure Environment

Create a .env file:

```ini
# Required: Google Gemini API Key
GOOGLE_API_KEY=your-gemini-api-key-here
```

Get your key from: https://makersuite.google.com/app/apikey

---

## 🎮 Usage

### Start Sidekick

**Option 1: Use the batch file**
```powershell
.\run.bat
```

**Option 2: Manual start**
```powershell
python app.py
```

### Access the UI

Open browser: **http://127.0.0.1:7860**

### Example Commands

**Web Search (DuckDuckGo):**
- "Search for the latest Call of Duty news"
- "Find top Python libraries for machine learning"
- "What's trending in technology today?"

**Python Code:**
- "Calculate the first 20 prime numbers"
- "Create code to generate Fibonacci sequence"
- "Write Python to find factors of 100"

**Web Browsing:**
- "Navigate to github.com/trending and tell me top projects"
- "Go to cnn.com and summarize the headlines"
- "Browse to python.org and find the latest version"

**File Operations:**
- "Create a file called notes.txt with today's date"
- "Save this data to a JSON file"
- "List all files in the sandbox directory"

**Complex Tasks:**
- "Search for AI trends, analyze with Python, and save results to a file"
- "Navigate to a website, extract data, and create a summary report"

---

## 🛠️ Available Tools

### DuckDuckGo Search (Free!)
- Real-time web search with news backend
- No API key required
- Returns recent articles with sources and dates

### Playwright Browser (Headless)
- Navigate to websites
- Extract text and content
- Click elements and interact with pages
- Runs in background (no visible window)

### Python REPL
- Execute Python code dynamically
- Capture output and errors
- Perfect for calculations and data processing

### File Management
- Read, write, copy, move files
- List directories
- Search for files
- All operations sandboxed to sandbox directory

### Playwright MCP
- 21+ advanced browser automation tools
- Loaded via Model Context Protocol
- No authentication required

---

## 📁 Project Structure

```
SideKick/
├── .env                      # API keys (GOOGLE_API_KEY)
├── .gitignore               # Git exclusions
├── .venv/                   # Virtual environment
├── app.py                   # Gradio UI
├── sidekick.py             # LangGraph agent
├── sidekick_tools.py       # Tool definitions
├── requirements.txt        # Dependencies
├── run.bat                 # Easy startup
├── sandbox/                # File operations
└── README.md              # This file
```

---

## 🐛 Troubleshooting

### "GOOGLE_API_KEY not found"
1. Get key from https://makersuite.google.com/app/apikey
2. Add to .env: `GOOGLE_API_KEY=your-key-here`
3. Restart Sidekick

### "Could not import ddgs"
```powershell
pip install ddgs
```

### "Could not load Playwright MCP tools"
- This is normal if Node.js isn't configured
- Core features still work (search, code, files)

### Playwright Browser Not Found
```powershell
playwright install chromium
```

### Schema Warnings on Startup
- These are harmless LangChain compatibility warnings
- Already suppressed in the code
- Don't affect functionality

---

## 📝 Tech Stack

**Core Framework:**
- LangGraph >= 0.2.0 (Workflow orchestration)
- LangChain >= 0.3.0 (LLM framework)
- Google Generative AI >= 2.0.0 (Gemini 2.5 Flash)

**UI & Tools:**
- Gradio >= 4.44.0 (Web interface)
- Playwright >= 1.45.0 (Browser automation)
- duckduckgo-search (Free web search)
- langchain-mcp-adapters (MCP integration)

**Language:**
- Python 3.12+
- Node.js 18+ (for MCP)

---

## 🔒 Security Notes

- .env file is excluded from git (contains API key)
- File operations restricted to sandbox directory
- MCP servers run locally via npx
- No external data sent except to Google (Gemini) and DuckDuckGo (search)

---

## 🎯 Quick Start Summary

```powershell
# Setup
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pip install ddgs
playwright install chromium

# Configure .env with GOOGLE_API_KEY

# Run
.\run.bat
# Or: python app.py

# Open browser to http://127.0.0.1:7860
```

---

**Built using LangGraph, Gemini 2.5 Flash, DuckDuckGo, and MCP**
```