# Task Management Tools for A2UI Task Manager Demo
# These tools allow the AI agent to manage tasks in memory

import json
import logging
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)

# In-memory task storage (in production, you'd use a database)
_tasks: dict[str, dict] = {}
_task_counter = 0


def add_task(title: str, description: str = "", priority: str = "medium") -> str:
    """
    Add a new task to the task list.

    Args:
        title: The title/name of the task
        description: Optional detailed description
        priority: Priority level - "low", "medium", or "high"

    Returns:
        JSON string with the created task details
    """
    global _task_counter
    _task_counter += 1

    task_id = f"task_{_task_counter}"
    task = {
        "id": task_id,
        "title": title,
        "description": description,
        "priority": priority,
        "completed": False,
        "created_at": datetime.now().isoformat(),
    }

    _tasks[task_id] = task
    logger.info(f"Created task: {task_id} - {title}")

    return json.dumps({"success": True, "task": task})


def complete_task(task_id: str) -> str:
    """
    Mark a task as completed.

    Args:
        task_id: The ID of the task to complete

    Returns:
        JSON string with success status and updated task
    """
    if task_id not in _tasks:
        logger.warning(f"Task not found: {task_id}")
        return json.dumps({"success": False, "error": f"Task {task_id} not found"})

    _tasks[task_id]["completed"] = True
    _tasks[task_id]["completed_at"] = datetime.now().isoformat()

    logger.info(f"Completed task: {task_id}")
    return json.dumps({"success": True, "task": _tasks[task_id]})


def delete_task(task_id: str) -> str:
    """
    Delete a task from the task list.

    Args:
        task_id: The ID of the task to delete

    Returns:
        JSON string with success status
    """
    if task_id not in _tasks:
        logger.warning(f"Task not found: {task_id}")
        return json.dumps({"success": False, "error": f"Task {task_id} not found"})

    deleted_task = _tasks.pop(task_id)
    logger.info(f"Deleted task: {task_id}")

    return json.dumps({"success": True, "deleted_task": deleted_task})


def list_tasks(filter_status: Optional[str] = None) -> str:
    """
    Get all tasks, optionally filtered by status.

    Args:
        filter_status: Optional filter - "completed", "pending", or None for all

    Returns:
        JSON string with list of tasks
    """
    tasks = list(_tasks.values())

    if filter_status == "completed":
        tasks = [t for t in tasks if t["completed"]]
    elif filter_status == "pending":
        tasks = [t for t in tasks if not t["completed"]]

    # Sort by priority (high first) then by creation date
    priority_order = {"high": 0, "medium": 1, "low": 2}
    tasks.sort(key=lambda t: (priority_order.get(t["priority"], 1), t["created_at"]))

    logger.info(f"Listed {len(tasks)} tasks (filter: {filter_status})")
    return json.dumps({"tasks": tasks, "total": len(tasks)})


def get_task(task_id: str) -> str:
    """
    Get details of a specific task.

    Args:
        task_id: The ID of the task to retrieve

    Returns:
        JSON string with task details
    """
    if task_id not in _tasks:
        return json.dumps({"success": False, "error": f"Task {task_id} not found"})

    return json.dumps({"success": True, "task": _tasks[task_id]})
