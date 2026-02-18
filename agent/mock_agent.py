# Mock Agent for A2UI Task Manager
# This provides intelligent pre-defined responses without needing any API key
# Perfect for demos, testing, and video recordings

import json
import logging
import re
from datetime import datetime
from typing import AsyncIterable, Any

logger = logging.getLogger(__name__)

# In-memory task storage
_tasks: dict[str, dict] = {}
_task_counter = 0


def _add_task(title: str, priority: str = "medium") -> dict:
    """Add a task to storage."""
    global _task_counter
    _task_counter += 1
    task_id = f"task_{_task_counter}"
    task = {
        "id": task_id,
        "title": title,
        "priority": priority,
        "completed": False,
        "created_at": datetime.now().isoformat(),
    }
    _tasks[task_id] = task
    return task


def _complete_task(task_id: str) -> bool:
    """Mark a task as complete."""
    if task_id in _tasks:
        _tasks[task_id]["completed"] = True
        return True
    return False


def _delete_task(task_id: str) -> bool:
    """Delete a task."""
    if task_id in _tasks:
        del _tasks[task_id]
        return True
    return False


def _detect_intent(query: str) -> tuple[str, dict]:
    """
    Detect user intent from natural language query.
    Returns (intent, extracted_data)

    Supported intents:
    - add_task: User wants to add a new task
    - show_tasks: User wants to see their tasks
    - complete_task: User wants to mark a task done
    - delete_task: User wants to delete a task
    - help: User wants help
    - unknown: Couldn't determine intent
    """
    query_lower = query.lower().strip()

    # Intent: Complete task (from button click or text)
    if "complete_task" in query_lower:
        match = re.search(r'task_\d+', query_lower)
        if match:
            return "complete_task", {"task_id": match.group()}
        return "complete_task", {}

    # Intent: Delete task (from button click or text)
    if "delete_task" in query_lower:
        match = re.search(r'task_\d+', query_lower)
        if match:
            return "delete_task", {"task_id": match.group()}
        return "delete_task", {}

    # Intent: Add a task
    add_patterns = [
        r"add\s+(?:a\s+)?(?:(?:high|medium|low)\s+priority\s+)?task",
        r"create\s+(?:a\s+)?(?:new\s+)?task",
        r"new\s+task",
        r"remind\s+me\s+to",
        r"i\s+need\s+to",
        r"don'?t\s+forget\s+to",
        r"remember\s+to",
        r"put\s+.+\s+on\s+(?:my\s+)?(?:to-?do|list)",
    ]
    for pattern in add_patterns:
        if re.search(pattern, query_lower):
            # Extract task title
            title = _extract_task_title(query_lower)
            priority = _extract_priority(query_lower)
            return "add_task", {"title": title, "priority": priority}

    # Intent: Show/list tasks
    show_patterns = [
        r"show\s+(?:me\s+)?(?:my\s+)?tasks?",
        r"list\s+(?:my\s+)?tasks?",
        r"what(?:'s|\s+is)\s+on\s+my\s+(?:to-?do|list)",
        r"my\s+tasks?",
        r"view\s+tasks?",
        r"see\s+(?:my\s+)?tasks?",
        r"what\s+do\s+i\s+(?:have|need)\s+to\s+do",
        r"pending\s+tasks?",
        r"todo",
        r"to-do",
    ]
    for pattern in show_patterns:
        if re.search(pattern, query_lower):
            return "show_tasks", {}

    # Intent: Help
    help_patterns = [
        r"help",
        r"what\s+can\s+you\s+do",
        r"how\s+do\s+(?:i|you)",
        r"commands?",
        r"instructions?",
    ]
    for pattern in help_patterns:
        if re.search(pattern, query_lower):
            return "help", {}

    # Intent: Greetings (show tasks or welcome)
    greeting_patterns = [
        r"^hi$",
        r"^hello",
        r"^hey",
        r"^good\s+(?:morning|afternoon|evening)",
    ]
    for pattern in greeting_patterns:
        if re.search(pattern, query_lower):
            return "greeting", {}

    # Fallback: Check if it looks like a task description
    # If the query is a simple phrase, treat it as adding a task
    if len(query_lower.split()) >= 2 and len(query_lower) < 100:
        # Looks like it could be a task
        if not any(word in query_lower for word in ["?", "how", "what", "why", "when", "where"]):
            return "add_task", {"title": query.strip().capitalize(), "priority": "medium"}

    return "unknown", {}


def _extract_task_title(query: str) -> str:
    """Extract task title from query."""
    query = query.lower()

    # Remove common prefixes
    prefixes_to_remove = [
        r"add\s+(?:a\s+)?(?:(?:high|medium|low)\s+priority\s+)?task\s+(?:to\s+)?",
        r"create\s+(?:a\s+)?(?:new\s+)?task\s+(?:to\s+)?",
        r"new\s+task\s+(?:to\s+)?",
        r"remind\s+me\s+to\s+",
        r"i\s+need\s+to\s+",
        r"don'?t\s+forget\s+to\s+",
        r"remember\s+to\s+",
    ]

    title = query
    for prefix in prefixes_to_remove:
        title = re.sub(prefix, "", title, count=1)

    # Remove priority suffixes
    title = re.sub(r"\s+with\s+(?:high|medium|low)\s+priority.*$", "", title)
    title = re.sub(r"\s+(?:high|medium|low)\s+priority.*$", "", title)
    title = re.sub(r"\s+-\s+(?:high|medium|low).*$", "", title)

    # Clean up
    title = title.strip()

    # Capitalize first letter
    if title:
        title = title[0].upper() + title[1:] if len(title) > 1 else title.upper()

    return title or "New task"


def _extract_priority(query: str) -> str:
    """Extract priority from query."""
    query = query.lower()

    if any(word in query for word in ["high priority", "urgent", "important", "asap"]):
        return "high"
    elif any(word in query for word in ["low priority", "not urgent", "whenever", "eventually"]):
        return "low"
    return "medium"


def _generate_task_list_ui() -> list:
    """Generate A2UI JSON for the task list."""
    if not _tasks:
        # Empty state
        return [
            {"beginRendering": {"surfaceId": "tasks", "root": "emptyState"}},
            {
                "surfaceUpdate": {
                    "surfaceId": "tasks",
                    "components": [
                        {
                            "id": "emptyState",
                            "component": {"Card": {"child": "emptyContent"}},
                        },
                        {
                            "id": "emptyContent",
                            "component": {
                                "Column": {
                                    "children": {
                                        "explicitList": ["emptyIcon", "emptyText", "emptyHint"]
                                    },
                                    "distribution": "center",
                                    "alignment": "center",
                                }
                            },
                        },
                        {
                            "id": "emptyIcon",
                            "component": {"Icon": {"name": {"literalString": "folder"}}},
                        },
                        {
                            "id": "emptyText",
                            "component": {
                                "Text": {
                                    "text": {"literalString": "No tasks yet"},
                                    "usageHint": "h3",
                                }
                            },
                        },
                        {
                            "id": "emptyHint",
                            "component": {
                                "Text": {
                                    "text": {
                                        "literalString": "Try saying 'Add a task to buy groceries'"
                                    },
                                    "usageHint": "body",
                                }
                            },
                        },
                    ],
                }
            },
        ]

    # Build task list UI
    task_cards = []
    components = [
        {
            "id": "mainColumn",
            "component": {
                "Column": {
                    "children": {"explicitList": ["headerRow", "taskList"]},
                    "distribution": "start",
                    "alignment": "stretch",
                }
            },
        },
        {
            "id": "headerRow",
            "component": {
                "Row": {
                    "children": {"explicitList": ["headerIcon", "headerText"]},
                    "distribution": "start",
                    "alignment": "center",
                }
            },
        },
        {
            "id": "headerIcon",
            "component": {"Icon": {"name": {"literalString": "check"}}},
        },
        {
            "id": "headerText",
            "component": {
                "Text": {
                    "text": {"literalString": f"My Tasks ({len(_tasks)})"},
                    "usageHint": "h2",
                }
            },
        },
    ]

    # Add each task as a card
    for task_id, task in _tasks.items():
        card_id = f"{task_id}Card"
        content_id = f"{task_id}Content"
        info_id = f"{task_id}Info"
        title_id = f"{task_id}Title"
        priority_id = f"{task_id}Priority"
        actions_id = f"{task_id}Actions"
        btn_text_id = f"{task_id}BtnText"

        task_cards.append(card_id)

        # Status indicator
        status_text = "✓ Done" if task["completed"] else f"Priority: {task['priority'].title()}"
        btn_label = "Delete" if task["completed"] else "Complete"
        action_name = "delete_task" if task["completed"] else "complete_task"

        components.extend([
            {
                "id": card_id,
                "component": {"Card": {"child": content_id}},
            },
            {
                "id": content_id,
                "component": {
                    "Row": {
                        "children": {"explicitList": [info_id, actions_id]},
                        "distribution": "spaceBetween",
                        "alignment": "center",
                    }
                },
            },
            {
                "id": info_id,
                "component": {
                    "Column": {
                        "children": {"explicitList": [title_id, priority_id]},
                        "distribution": "start",
                        "alignment": "start",
                    }
                },
            },
            {
                "id": title_id,
                "component": {
                    "Text": {
                        "text": {"literalString": task["title"]},
                        "usageHint": "h4",
                    }
                },
            },
            {
                "id": priority_id,
                "component": {
                    "Text": {
                        "text": {"literalString": status_text},
                        "usageHint": "caption",
                    }
                },
            },
            {
                "id": actions_id,
                "component": {
                    "Button": {
                        "child": btn_text_id,
                        "primary": not task["completed"],
                        "action": {
                            "name": action_name,
                            "context": [
                                {"key": "task_id", "value": {"literalString": task_id}}
                            ],
                        },
                    }
                },
            },
            {
                "id": btn_text_id,
                "component": {"Text": {"text": {"literalString": btn_label}}},
            },
        ])

    # Add task list container
    components.append({
        "id": "taskList",
        "component": {
            "Column": {
                "children": {"explicitList": task_cards},
                "distribution": "start",
                "alignment": "stretch",
            }
        },
    })

    return [
        {"beginRendering": {"surfaceId": "tasks", "root": "mainColumn"}},
        {"surfaceUpdate": {"surfaceId": "tasks", "components": components}},
    ]


def _generate_success_ui(message: str) -> list:
    """Generate A2UI JSON for a success message."""
    return [
        {"beginRendering": {"surfaceId": "message", "root": "messageCard"}},
        {
            "surfaceUpdate": {
                "surfaceId": "message",
                "components": [
                    {
                        "id": "messageCard",
                        "component": {"Card": {"child": "messageContent"}},
                    },
                    {
                        "id": "messageContent",
                        "component": {
                            "Row": {
                                "children": {"explicitList": ["successIcon", "successText"]},
                                "distribution": "start",
                                "alignment": "center",
                            }
                        },
                    },
                    {
                        "id": "successIcon",
                        "component": {"Icon": {"name": {"literalString": "check"}}},
                    },
                    {
                        "id": "successText",
                        "component": {
                            "Text": {
                                "text": {"literalString": message},
                                "usageHint": "h4",
                            }
                        },
                    },
                ],
            }
        },
    ]


class MockTaskManagerAgent:
    """A mock agent that provides intelligent A2UI responses based on intent detection."""

    SUPPORTED_CONTENT_TYPES = ["text", "text/plain"]

    def __init__(self):
        logger.info("MockTaskManagerAgent initialized (no API key required)")

    async def stream(self, query: str, session_id: str) -> AsyncIterable[dict[str, Any]]:
        """Process a query and return A2UI response."""

        # Simulate processing delay
        yield {"is_task_complete": False, "updates": "Processing your request..."}

        # Detect intent
        intent, data = _detect_intent(query)
        logger.info(f"Detected intent: {intent}, data: {data}")

        text_response = ""
        a2ui_response = []

        # Handle intents
        if intent == "complete_task":
            task_id = data.get("task_id")
            if task_id and task_id in _tasks:
                task_title = _tasks[task_id]["title"]
                _complete_task(task_id)
                text_response = f"Done! I've marked '{task_title}' as complete."
                a2ui_response = _generate_task_list_ui()
            else:
                text_response = "I couldn't find that task. Try 'show my tasks' to see your task list."
                a2ui_response = _generate_task_list_ui()

        elif intent == "delete_task":
            task_id = data.get("task_id")
            if task_id and task_id in _tasks:
                _delete_task(task_id)
                text_response = "Task deleted!"
                a2ui_response = _generate_task_list_ui()
            else:
                text_response = "I couldn't find that task."
                a2ui_response = _generate_task_list_ui()

        elif intent == "add_task":
            title = data.get("title", "New task")
            priority = data.get("priority", "medium")
            task = _add_task(title, priority)
            text_response = f"Added '{task['title']}' to your task list with {task['priority']} priority!"
            a2ui_response = _generate_success_ui(f"Task added: {task['title']}")

        elif intent == "show_tasks":
            count = len(_tasks)
            if count == 0:
                text_response = "You don't have any tasks yet. Try saying something like 'remind me to buy groceries' to create one!"
            else:
                pending = len([t for t in _tasks.values() if not t["completed"]])
                text_response = f"Here are your tasks! You have {pending} pending out of {count} total."
            a2ui_response = _generate_task_list_ui()

        elif intent == "greeting":
            count = len(_tasks)
            if count == 0:
                text_response = "Hello! I'm your Task Manager assistant. I can help you keep track of your tasks. Try saying 'add a task to buy groceries' to get started!"
            else:
                pending = len([t for t in _tasks.values() if not t["completed"]])
                text_response = f"Hello! You have {pending} pending tasks. Here they are:"
                a2ui_response = _generate_task_list_ui()

        elif intent == "help":
            text_response = """I'm your Task Manager assistant! Here's what I can do:

**Add tasks** - Just tell me what you need to do:
• "Add a task to buy groceries"
• "Remind me to call mom"
• "I need to finish the report"

**View tasks** - Ask to see your list:
• "Show my tasks"
• "What's on my to-do?"

**Complete/Delete** - Click the buttons on each task card!

**Priority** - Add "high priority" or "urgent" to your task:
• "Add task submit assignment - urgent"

Try it out!"""
            a2ui_response = []

        else:
            # Unknown intent - give helpful response
            text_response = """I'm not quite sure what you'd like to do. Here are some things you can try:

• **Add a task**: "Add a task to [description]" or just tell me what you need to do
• **See tasks**: "Show my tasks" or "What's on my list?"
• **Get help**: "Help"

What would you like to do?"""
            if _tasks:
                text_response += "\n\nHere are your current tasks:"
                a2ui_response = _generate_task_list_ui()

        # Format final response
        if a2ui_response:
            content = f"{text_response}\n\n---a2ui_JSON---\n{json.dumps(a2ui_response)}"
        else:
            content = text_response

        yield {"is_task_complete": True, "content": content}
