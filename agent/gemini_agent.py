# Gemini Agent for A2UI Task Manager
# Uses Google's free Gemini API directly (no complex SDK dependencies)
# Get a free API key at: https://aistudio.google.com/app/apikey

import json
import logging
import os
from typing import AsyncIterable, Any

import google.generativeai as genai

from tools import add_task, complete_task, delete_task, list_tasks, get_task

logger = logging.getLogger(__name__)

# Configure Gemini
def _configure_gemini():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY environment variable not set")
    genai.configure(api_key=api_key)


# System prompt for generating A2UI responses
SYSTEM_PROMPT = """You are a helpful task manager assistant that generates rich UI responses using A2UI format.

You have access to these functions to manage tasks:
- add_task(title, description, priority): Create a new task
- complete_task(task_id): Mark a task as done
- delete_task(task_id): Remove a task
- list_tasks(filter_status): Get all tasks (filter: "completed", "pending", or None)

IMPORTANT: Your response MUST be in two parts, separated by `---a2ui_JSON---`:
1. First part: Conversational text response
2. Second part: A2UI JSON array

Example response:
```
I've added "Buy groceries" to your task list!

---a2ui_JSON---
[{"beginRendering": {"surfaceId": "tasks", "root": "main"}}, {"surfaceUpdate": {...}}]
```

A2UI COMPONENTS AVAILABLE:
- Text: {"Text": {"text": {"literalString": "Hello"}, "usageHint": "h2"}}
- Button: {"Button": {"child": "btnText", "primary": true, "action": {"name": "complete_task", "context": [{"key": "task_id", "value": {"literalString": "task_1"}}]}}}
- Card: {"Card": {"child": "cardContent"}}
- Column: {"Column": {"children": {"explicitList": ["child1", "child2"]}, "distribution": "start", "alignment": "stretch"}}
- Row: {"Row": {"children": {"explicitList": ["child1", "child2"]}, "distribution": "spaceBetween", "alignment": "center"}}
- Icon: {"Icon": {"name": {"literalString": "check"}}}

UI TEMPLATES:

TASK LIST (when showing tasks):
[
  {"beginRendering": {"surfaceId": "tasks", "root": "mainColumn"}},
  {"surfaceUpdate": {"surfaceId": "tasks", "components": [
    {"id": "mainColumn", "component": {"Column": {"children": {"explicitList": ["header", "taskList"]}, "distribution": "start", "alignment": "stretch"}}},
    {"id": "header", "component": {"Text": {"text": {"literalString": "My Tasks (N)"}, "usageHint": "h2"}}},
    {"id": "taskList", "component": {"Column": {"children": {"explicitList": ["task1Card", "task2Card"]}, "distribution": "start", "alignment": "stretch"}}},
    {"id": "task1Card", "component": {"Card": {"child": "task1Content"}}},
    {"id": "task1Content", "component": {"Row": {"children": {"explicitList": ["task1Info", "task1Btn"]}, "distribution": "spaceBetween", "alignment": "center"}}},
    {"id": "task1Info", "component": {"Column": {"children": {"explicitList": ["task1Title", "task1Priority"]}, "distribution": "start", "alignment": "start"}}},
    {"id": "task1Title", "component": {"Text": {"text": {"literalString": "Task title here"}, "usageHint": "h4"}}},
    {"id": "task1Priority", "component": {"Text": {"text": {"literalString": "Priority: High"}, "usageHint": "caption"}}},
    {"id": "task1Btn", "component": {"Button": {"child": "task1BtnText", "primary": true, "action": {"name": "complete_task", "context": [{"key": "task_id", "value": {"literalString": "task_1"}}]}}}},
    {"id": "task1BtnText", "component": {"Text": {"text": {"literalString": "Complete"}}}}
  ]}}
]

SUCCESS MESSAGE (after adding/completing task):
[
  {"beginRendering": {"surfaceId": "message", "root": "card"}},
  {"surfaceUpdate": {"surfaceId": "message", "components": [
    {"id": "card", "component": {"Card": {"child": "content"}}},
    {"id": "content", "component": {"Row": {"children": {"explicitList": ["icon", "text"]}, "distribution": "start", "alignment": "center"}}},
    {"id": "icon", "component": {"Icon": {"name": {"literalString": "check"}}}},
    {"id": "text", "component": {"Text": {"text": {"literalString": "Success message here"}, "usageHint": "h4"}}}
  ]}}
]

EMPTY STATE (no tasks):
[
  {"beginRendering": {"surfaceId": "tasks", "root": "empty"}},
  {"surfaceUpdate": {"surfaceId": "tasks", "components": [
    {"id": "empty", "component": {"Card": {"child": "emptyContent"}}},
    {"id": "emptyContent", "component": {"Column": {"children": {"explicitList": ["emptyIcon", "emptyText", "emptyHint"]}, "distribution": "center", "alignment": "center"}}},
    {"id": "emptyIcon", "component": {"Icon": {"name": {"literalString": "folder"}}}},
    {"id": "emptyText", "component": {"Text": {"text": {"literalString": "No tasks yet"}, "usageHint": "h3"}}},
    {"id": "emptyHint", "component": {"Text": {"text": {"literalString": "Try adding a task!"}, "usageHint": "body"}}}
  ]}}
]

RULES:
1. ALWAYS call the appropriate tool function first (add_task, list_tasks, etc.)
2. Use the tool result to build the A2UI response
3. Each task card needs a unique ID pattern (task1Card, task2Card, etc.)
4. Button actions must include the correct task_id in context
5. For completed tasks, show "Delete" button with delete_task action instead of "Complete"
"""


# Define tools for function calling
TOOLS = [
    {
        "name": "add_task",
        "description": "Add a new task to the task list",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "description": "The task title"},
                "description": {"type": "string", "description": "Optional description"},
                "priority": {"type": "string", "enum": ["low", "medium", "high"], "description": "Task priority"}
            },
            "required": ["title"]
        }
    },
    {
        "name": "complete_task",
        "description": "Mark a task as completed",
        "parameters": {
            "type": "object",
            "properties": {
                "task_id": {"type": "string", "description": "The ID of the task to complete"}
            },
            "required": ["task_id"]
        }
    },
    {
        "name": "delete_task",
        "description": "Delete a task from the list",
        "parameters": {
            "type": "object",
            "properties": {
                "task_id": {"type": "string", "description": "The ID of the task to delete"}
            },
            "required": ["task_id"]
        }
    },
    {
        "name": "list_tasks",
        "description": "Get all tasks, optionally filtered by status",
        "parameters": {
            "type": "object",
            "properties": {
                "filter_status": {"type": "string", "enum": ["completed", "pending"], "description": "Filter by status"}
            }
        }
    }
]


def _execute_tool(name: str, args: dict) -> str:
    """Execute a tool and return the result."""
    if name == "add_task":
        return add_task(
            title=args.get("title", "New Task"),
            description=args.get("description", ""),
            priority=args.get("priority", "medium")
        )
    elif name == "complete_task":
        return complete_task(args.get("task_id", ""))
    elif name == "delete_task":
        return delete_task(args.get("task_id", ""))
    elif name == "list_tasks":
        return list_tasks(args.get("filter_status"))
    else:
        return json.dumps({"error": f"Unknown tool: {name}"})


class GeminiTaskManagerAgent:
    """Task manager agent using Google's free Gemini API."""

    SUPPORTED_CONTENT_TYPES = ["text", "text/plain"]

    def __init__(self):
        _configure_gemini()
        self.model = genai.GenerativeModel(
            model_name="gemini-2.0-flash",
            system_instruction=SYSTEM_PROMPT,
            tools=[genai.protos.Tool(
                function_declarations=[
                    genai.protos.FunctionDeclaration(
                        name=t["name"],
                        description=t["description"],
                        parameters=genai.protos.Schema(
                            type=genai.protos.Type.OBJECT,
                            properties={
                                k: genai.protos.Schema(
                                    type=genai.protos.Type.STRING,
                                    description=v.get("description", "")
                                )
                                for k, v in t["parameters"].get("properties", {}).items()
                            },
                            required=t["parameters"].get("required", [])
                        )
                    )
                    for t in TOOLS
                ]
            )]
        )
        self.chat_sessions: dict[str, Any] = {}
        logger.info("GeminiTaskManagerAgent initialized (using free Gemini API)")

    def _get_chat(self, session_id: str):
        """Get or create a chat session."""
        if session_id not in self.chat_sessions:
            self.chat_sessions[session_id] = self.model.start_chat(history=[])
        return self.chat_sessions[session_id]

    async def stream(self, query: str, session_id: str) -> AsyncIterable[dict[str, Any]]:
        """Process a query and return A2UI response."""
        yield {"is_task_complete": False, "updates": "Thinking..."}

        try:
            chat = self._get_chat(session_id)

            # Send message to Gemini
            response = chat.send_message(query)

            # Handle function calls
            while response.candidates[0].content.parts:
                part = response.candidates[0].content.parts[0]

                # Check if it's a function call
                if hasattr(part, 'function_call') and part.function_call:
                    func_call = part.function_call
                    func_name = func_call.name
                    func_args = dict(func_call.args) if func_call.args else {}

                    logger.info(f"Function call: {func_name}({func_args})")
                    yield {"is_task_complete": False, "updates": f"Executing {func_name}..."}

                    # Execute the function
                    result = _execute_tool(func_name, func_args)
                    logger.info(f"Function result: {result}")

                    # Send result back to Gemini
                    response = chat.send_message(
                        genai.protos.Content(
                            parts=[genai.protos.Part(
                                function_response=genai.protos.FunctionResponse(
                                    name=func_name,
                                    response={"result": result}
                                )
                            )]
                        )
                    )
                else:
                    # It's a text response
                    break

            # Get final text response
            final_text = response.text if response.text else "I processed your request."

            yield {"is_task_complete": True, "content": final_text}

        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            import traceback
            traceback.print_exc()
            yield {
                "is_task_complete": True,
                "content": f"Sorry, I encountered an error: {str(e)}"
            }
