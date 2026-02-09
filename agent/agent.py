# Task Manager Agent
# This agent uses Google's Gemini to understand user requests and generate A2UI

import json
import logging
import os
from collections.abc import AsyncIterable
from typing import Any

from google.adk.agents.llm_agent import LlmAgent
from google.adk.artifacts import InMemoryArtifactService
from google.adk.memory.in_memory_memory_service import InMemoryMemoryService
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from tools import add_task, complete_task, delete_task, list_tasks, get_task
from a2ui_schema import A2UI_SCHEMA
from a2ui_examples import TASK_UI_EXAMPLES

logger = logging.getLogger(__name__)

# System instruction for the agent
AGENT_INSTRUCTION = """
You are a helpful task manager assistant. Your job is to help users manage their tasks
using a rich, interactive user interface.

You have access to these tools:
- add_task: Create a new task with title, description, and priority
- complete_task: Mark a task as done
- delete_task: Remove a task
- list_tasks: Show all tasks (can filter by "completed" or "pending")
- get_task: Get details of a specific task

IMPORTANT: You MUST respond with both text AND a UI component.
"""


def get_ui_prompt() -> str:
    """Build the complete prompt with A2UI instructions and examples."""
    return f"""
{AGENT_INSTRUCTION}

--- RESPONSE FORMAT ---
Your response MUST be in two parts, separated by the delimiter: `---a2ui_JSON---`

1. First part: Your conversational text response to the user
2. Second part: A JSON array of A2UI messages that render the UI

Example response format:
```
I've added "Buy groceries" to your task list with high priority!

---a2ui_JSON---
[{{"beginRendering": ...}}, {{"surfaceUpdate": ...}}]
```

--- UI GENERATION RULES ---
1. When the user asks to see tasks, use the list_tasks tool first, then generate a task list UI
2. When adding a task, use the add_task tool first, then show a success message UI
3. When completing a task, use the complete_task tool first, then show updated task list
4. If there are no tasks, show the empty state UI
5. Always use the correct A2UI component structure from the examples

--- A2UI COMPONENT REFERENCE ---
Available components:
- Text: Display text (usageHint: h1-h5, body, caption)
- Button: Clickable button with action
- TextField: Text input field
- Card: Container with card styling
- Column: Vertical layout
- Row: Horizontal layout
- Icon: Display an icon (check, delete, add, folder, etc.)
- MultipleChoice: Selection from options

{TASK_UI_EXAMPLES}

--- A2UI JSON SCHEMA ---
{A2UI_SCHEMA}
"""


class TaskManagerAgent:
    """An agent that helps users manage tasks with rich A2UI interfaces."""

    SUPPORTED_CONTENT_TYPES = ["text", "text/plain"]

    def __init__(self, use_ui: bool = True):
        self.use_ui = use_ui
        self._agent = self._build_agent()
        self._user_id = "task_user"
        self._runner = Runner(
            app_name=self._agent.name,
            agent=self._agent,
            artifact_service=InMemoryArtifactService(),
            session_service=InMemorySessionService(),
            memory_service=InMemoryMemoryService(),
        )

    def _build_agent(self) -> LlmAgent:
        """Build the LLM agent with task management tools."""
        model_name = os.getenv("LITELLM_MODEL", "gemini/gemini-2.0-flash")

        return LlmAgent(
            model=LiteLlm(model=model_name),
            name="task_manager_agent",
            description="A task manager that helps users track and organize their tasks.",
            instruction=get_ui_prompt(),
            tools=[add_task, complete_task, delete_task, list_tasks, get_task],
        )

    def get_processing_message(self) -> str:
        return "Processing your request..."

    async def stream(self, query: str, session_id: str) -> AsyncIterable[dict[str, Any]]:
        """Stream responses from the agent."""
        session = await self._runner.session_service.get_session(
            app_name=self._agent.name,
            user_id=self._user_id,
            session_id=session_id,
        )

        if session is None:
            session = await self._runner.session_service.create_session(
                app_name=self._agent.name,
                user_id=self._user_id,
                state={},
                session_id=session_id,
            )

        message = types.Content(
            role="user",
            parts=[types.Part.from_text(text=query)]
        )

        final_response = None

        async for event in self._runner.run_async(
            user_id=self._user_id,
            session_id=session.id,
            new_message=message,
        ):
            logger.info(f"Event: {event}")

            if event.is_final_response():
                if event.content and event.content.parts:
                    final_response = "\n".join(
                        [p.text for p in event.content.parts if p.text]
                    )
                break
            else:
                yield {
                    "is_task_complete": False,
                    "updates": self.get_processing_message(),
                }

        if final_response:
            yield {
                "is_task_complete": True,
                "content": final_response,
            }
        else:
            yield {
                "is_task_complete": True,
                "content": "I encountered an error processing your request.",
            }
