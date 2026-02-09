# A2UI Task Manager

A beginner-friendly demo showing how to build **agent-driven user interfaces** with [A2UI](https://a2ui.org) (Agent-to-User Interface).

![A2UI Task Manager Demo](https://via.placeholder.com/800x400?text=A2UI+Task+Manager+Demo)

## What is A2UI?

**A2UI** is an open-source framework by Google that lets AI agents generate **rich, interactive UIs** instead of just text responses.

### The Problem A2UI Solves

Traditional AI assistants respond with plain text:

```
User: "Show me my tasks"
AI: "Here are your tasks:
     1. Buy groceries (high priority)
     2. Call mom (medium priority)
     3. Finish report (high priority)"
```

With A2UI, the same request produces an **interactive UI**:

```
User: "Show me my tasks"
AI: [Renders clickable task cards with "Complete" buttons, priority badges, and more]
```

### How A2UI Works

```
┌──────────┐     ┌──────────────┐     ┌────────────────┐     ┌──────────┐
│   User   │────▶│  AI Agent    │────▶│  A2UI JSON     │────▶│  Client  │
│  Input   │     │  (Gemini)    │     │  Response      │     │  Renders │
└──────────┘     └──────────────┘     └────────────────┘     └──────────┘
                        │
                        ▼
               ┌────────────────┐
               │  Tool Calls    │
               │  (add_task,    │
               │   list_tasks)  │
               └────────────────┘
```

1. **User speaks naturally** → "Add a task to buy groceries"
2. **Agent processes** → Uses tools to manage tasks, generates A2UI JSON
3. **Client renders** → JSON becomes native UI components (cards, buttons, forms)

### Key Benefits

| Feature | Description |
|---------|-------------|
| **Security** | Declarative JSON, not executable code. Only pre-approved components render |
| **Cross-Platform** | Same JSON works on Web, Flutter, React, native mobile |
| **LLM-Friendly** | Flat JSON structure enables streaming/progressive rendering |
| **Framework-Agnostic** | Agents don't care what UI framework you use |

---

## Quick Start

Get running in **less than 3 minutes** - no API key required!

### Prerequisites

- **Node.js** v18 or later
- **Python** 3.10 or later

> **Note**: This demo runs in **mock mode** by default (no API key needed). The mock agent provides realistic pre-defined responses, perfect for demos and learning. To use a real LLM, see [Live Mode](#live-mode-optional) below.

### Step 1: Clone & Setup

```bash
# Clone this repository
git clone https://github.com/swstica/a2ui-task-manager.git
cd a2ui-task-manager
```

### Step 2: Start the Agent (Backend)

```bash
# Navigate to agent directory
cd agent

# Install dependencies and run
pip install -e .
python -m agent
```

You should see:
```
==================================================
  A2UI Task Manager
==================================================
  Mode: MOCK
  (No API key required - using pre-defined responses)
  URL:  http://localhost:8000
==================================================
```

### Step 3: Start the Client (Frontend)

```bash
# In a new terminal, navigate to client directory
cd client

# Install dependencies and run
npm install
npm run dev
```

Open http://localhost:5173 in your browser.

### Step 4: Try It Out!

Try these commands:
- "Show me my tasks"
- "Add a task to buy groceries with high priority"
- "Add a task to call mom"
- Click the "Complete" button on a task

---

## Live Mode (Optional)

Want to use a real LLM instead of mock responses? Use the free Gemini API:

### Get a Free API Key

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the key

### Run in Live Mode

```bash
# Set your API key
export GEMINI_API_KEY="your-key-here"

# Run with --mode live
cd agent
python -m agent --mode live
```

The free tier includes 15 requests/minute and 1 million tokens/day - plenty for development!

---

## Core A2UI Concepts

### 1. Components & Catalog

A2UI uses a **component catalog** - a predefined set of UI building blocks:

| Component | Description | Example |
|-----------|-------------|---------|
| `Text` | Display text with styling | Headers, captions, body text |
| `Button` | Clickable action trigger | "Complete", "Delete", "Submit" |
| `Card` | Container with card styling | Task cards, message cards |
| `Column` | Vertical layout | Stack elements top-to-bottom |
| `Row` | Horizontal layout | Side-by-side elements |
| `TextField` | Text input | Form fields |
| `Icon` | Display icons | check, delete, folder |

**Security**: Agents can ONLY use components from the catalog. No arbitrary HTML or JavaScript.

### 2. Surface Updates

Surfaces are UI containers. The agent sends `surfaceUpdate` messages to define components:

```json
{
  "surfaceUpdate": {
    "surfaceId": "tasks",
    "components": [
      {
        "id": "header",
        "component": {
          "Text": {
            "text": { "literalString": "My Tasks" },
            "usageHint": "h2"
          }
        }
      },
      {
        "id": "taskCard",
        "component": {
          "Card": { "child": "taskContent" }
        }
      }
    ]
  }
}
```

### 3. Data Binding

Components can bind to dynamic data using paths:

```json
{
  "dataModelUpdate": {
    "surfaceId": "tasks",
    "path": "/tasks",
    "contents": [
      { "key": "task1_title", "valueString": "Buy groceries" },
      { "key": "task1_priority", "valueString": "high" }
    ]
  }
}
```

Then reference in components:
```json
{
  "Text": {
    "text": { "path": "/tasks/task1_title" }
  }
}
```

### 4. User Actions

Buttons trigger actions that flow back to the agent:

```json
{
  "Button": {
    "child": "buttonText",
    "action": {
      "name": "complete_task",
      "context": [
        { "key": "task_id", "value": { "literalString": "task_1" } }
      ]
    }
  }
}
```

When clicked, the client sends `complete_task` with `task_id: "task_1"` back to the agent.

---

## Code Walkthrough

### Agent (Python)

**`agent/tools.py`** - Task management functions:

```python
def add_task(title: str, description: str = "", priority: str = "medium") -> str:
    """Add a new task. Called by the LLM when user wants to create a task."""
    task = {
        "id": f"task_{counter}",
        "title": title,
        "priority": priority,
        "completed": False
    }
    tasks[task["id"]] = task
    return json.dumps({"success": True, "task": task})
```

**`agent/agent.py`** - The LLM agent with A2UI prompts:

```python
AGENT_INSTRUCTION = """
You are a task manager assistant. Respond with BOTH:
1. Conversational text
2. A2UI JSON for rich UI

Separate them with: ---a2ui_JSON---
"""

# Agent uses Gemini to process requests and generate A2UI
agent = LlmAgent(
    model=LiteLlm(model="gemini/gemini-2.0-flash"),
    instruction=get_ui_prompt(),
    tools=[add_task, complete_task, list_tasks, delete_task]
)
```

### Client (TypeScript)

**`client/src/main.ts`** - A2UI renderer:

```typescript
// Parse A2UI JSON and render components
function renderA2UI(messages: A2UIMessage[]): HTMLElement {
  const componentMap = new Map<string, A2UIComponent>();

  // Build component map from surfaceUpdate messages
  for (const msg of messages) {
    if (msg.surfaceUpdate) {
      for (const comp of msg.surfaceUpdate.components) {
        componentMap.set(comp.id, comp);
      }
    }
  }

  // Render from root component
  return renderComponent(componentMap.get(rootId), componentMap);
}
```

---

## How This Example Works

### Flow: Adding a Task

```
1. User types: "Add a task to buy groceries with high priority"
           │
           ▼
2. Agent receives message, calls add_task("Buy groceries", priority="high")
           │
           ▼
3. Tool returns: {"success": true, "task": {"id": "task_1", "title": "Buy groceries"}}
           │
           ▼
4. Agent generates response:
   - Text: "I've added 'Buy groceries' to your task list!"
   - A2UI: JSON describing a success card with the task details
           │
           ▼
5. Client parses A2UI JSON, renders:
   ┌─────────────────────────────────┐
   │ ✓ Task added successfully!     │
   │   Buy groceries (High priority) │
   └─────────────────────────────────┘
```

### Flow: Completing a Task

```
1. User clicks "Complete" button on task card
           │
           ▼
2. Button action fires: {name: "complete_task", context: [{task_id: "task_1"}]}
           │
           ▼
3. Client sends to agent: "complete_task: {"task_id": "task_1"}"
           │
           ▼
4. Agent calls complete_task("task_1"), generates updated task list UI
           │
           ▼
5. Client renders updated task list with task_1 marked complete
```

---

## Extending This Example

### Add Due Dates

1. Update `tools.py`:
```python
def add_task(title: str, due_date: str = None, priority: str = "medium"):
    task["due_date"] = due_date
```

2. Add DateTimeInput component in `a2ui_examples.py`:
```json
{
  "DateTimeInput": {
    "value": { "path": "/form/due_date" },
    "enableDate": true,
    "enableTime": false
  }
}
```

### Add Categories/Tags

1. Add to task model in `tools.py`
2. Use `MultipleChoice` component for category selection
3. Filter tasks by category in `list_tasks`

### Add Persistence

Replace in-memory storage with a database:
```python
# tools.py
from sqlalchemy import create_engine
# ... database operations
```

---

## Project Structure

```
a2ui-task-manager/
├── README.md                 # This file
├── .env.example              # Environment template (for live mode)
│
├── agent/                    # Python backend
│   ├── __main__.py           # Server entry point (supports mock & live modes)
│   ├── mock_agent.py         # Mock agent (no API key needed)
│   ├── agent.py              # Live LLM agent with A2UI (requires API key)
│   ├── tools.py              # Task management tools
│   ├── a2ui_schema.py        # A2UI JSON schema
│   ├── a2ui_examples.py      # UI templates for the LLM
│   └── pyproject.toml        # Python dependencies
│
└── client/                   # TypeScript frontend
    ├── index.html            # Main HTML with styles
    ├── package.json          # Node dependencies
    ├── vite.config.ts        # Vite configuration
    └── src/
        └── main.ts           # A2UI renderer & app logic
```

---

## Resources

- **Official A2UI Site**: https://a2ui.org
- **A2UI GitHub**: https://github.com/google/A2UI
- **A2UI Specification**: https://a2ui.org/specification/v0.8-a2ui/
- **Google Developers Blog**: [Introducing A2UI](https://developers.googleblog.com/introducing-a2ui-an-open-project-for-agent-driven-interfaces/)
- **CopilotKit A2UI Widget Builder**: https://a2ui-editor.ag-ui.com/

---

## Troubleshooting

### Agent not responding

1. Check the agent is running on port 8000: `curl http://localhost:8000/health`
2. Check browser console for CORS errors
3. Make sure you're using the `/api/query` endpoint from the frontend

### "GEMINI_API_KEY not set" (Live Mode only)

If running with `--mode live`, set your API key:
```bash
export GEMINI_API_KEY="your-key-here"
```

### UI not rendering

1. Check browser console for JavaScript errors
2. Verify the agent response contains valid A2UI JSON
3. Check the `---a2ui_JSON---` delimiter is present in responses

---

## License

MIT License - feel free to use this as a starting point for your own A2UI projects!

---

Built with [A2UI](https://a2ui.org) by Google | Demo by Swastika Yadav
