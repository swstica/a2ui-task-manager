# A2UI Examples for Task Manager
# These examples teach the LLM how to generate valid A2UI JSON for different scenarios

TASK_UI_EXAMPLES = """
--- TASK LIST UI EXAMPLE ---
When showing a list of tasks, use this structure. The list uses a Column layout with Cards for each task.

```json
[
  {{
    "beginRendering": {{
      "surfaceId": "tasks",
      "root": "mainColumn"
    }}
  }},
  {{
    "surfaceUpdate": {{
      "surfaceId": "tasks",
      "components": [
        {{
          "id": "mainColumn",
          "component": {{
            "Column": {{
              "children": {{ "explicitList": ["headerRow", "taskList"] }},
              "distribution": "start",
              "alignment": "stretch"
            }}
          }}
        }},
        {{
          "id": "headerRow",
          "component": {{
            "Row": {{
              "children": {{ "explicitList": ["headerIcon", "headerText"] }},
              "distribution": "start",
              "alignment": "center"
            }}
          }}
        }},
        {{
          "id": "headerIcon",
          "component": {{
            "Icon": {{ "name": {{ "literalString": "check" }} }}
          }}
        }},
        {{
          "id": "headerText",
          "component": {{
            "Text": {{
              "text": {{ "literalString": "My Tasks" }},
              "usageHint": "h2"
            }}
          }}
        }},
        {{
          "id": "taskList",
          "component": {{
            "Column": {{
              "children": {{ "explicitList": ["task1Card", "task2Card"] }},
              "distribution": "start",
              "alignment": "stretch"
            }}
          }}
        }},
        {{
          "id": "task1Card",
          "component": {{
            "Card": {{ "child": "task1Content" }}
          }}
        }},
        {{
          "id": "task1Content",
          "component": {{
            "Row": {{
              "children": {{ "explicitList": ["task1Info", "task1Actions"] }},
              "distribution": "spaceBetween",
              "alignment": "center"
            }}
          }}
        }},
        {{
          "id": "task1Info",
          "component": {{
            "Column": {{
              "children": {{ "explicitList": ["task1Title", "task1Priority"] }},
              "distribution": "start",
              "alignment": "start"
            }}
          }}
        }},
        {{
          "id": "task1Title",
          "component": {{
            "Text": {{
              "text": {{ "literalString": "Buy groceries" }},
              "usageHint": "h4"
            }}
          }}
        }},
        {{
          "id": "task1Priority",
          "component": {{
            "Text": {{
              "text": {{ "literalString": "Priority: High" }},
              "usageHint": "caption"
            }}
          }}
        }},
        {{
          "id": "task1Actions",
          "component": {{
            "Button": {{
              "child": "task1BtnText",
              "primary": true,
              "action": {{
                "name": "complete_task",
                "context": [
                  {{ "key": "task_id", "value": {{ "literalString": "task_1" }} }}
                ]
              }}
            }}
          }}
        }},
        {{
          "id": "task1BtnText",
          "component": {{
            "Text": {{ "text": {{ "literalString": "Complete" }} }}
          }}
        }}
      ]
    }}
  }}
]
```

--- ADD TASK FORM UI EXAMPLE ---
When the user wants to add a task, show this form:

```json
[
  {{
    "beginRendering": {{
      "surfaceId": "addTask",
      "root": "formColumn"
    }}
  }},
  {{
    "surfaceUpdate": {{
      "surfaceId": "addTask",
      "components": [
        {{
          "id": "formColumn",
          "component": {{
            "Column": {{
              "children": {{ "explicitList": ["formHeader", "formCard"] }},
              "distribution": "start",
              "alignment": "stretch"
            }}
          }}
        }},
        {{
          "id": "formHeader",
          "component": {{
            "Text": {{
              "text": {{ "literalString": "Add New Task" }},
              "usageHint": "h2"
            }}
          }}
        }},
        {{
          "id": "formCard",
          "component": {{
            "Card": {{ "child": "formContent" }}
          }}
        }},
        {{
          "id": "formContent",
          "component": {{
            "Column": {{
              "children": {{ "explicitList": ["titleField", "prioritySelect", "submitBtn"] }},
              "distribution": "start",
              "alignment": "stretch"
            }}
          }}
        }},
        {{
          "id": "titleField",
          "component": {{
            "TextField": {{
              "label": {{ "literalString": "Task Title" }},
              "text": {{ "path": "/form/title" }},
              "textFieldType": "shortText"
            }}
          }}
        }},
        {{
          "id": "prioritySelect",
          "component": {{
            "MultipleChoice": {{
              "selections": {{ "path": "/form/priority" }},
              "options": [
                {{ "label": {{ "literalString": "Low" }}, "value": "low" }},
                {{ "label": {{ "literalString": "Medium" }}, "value": "medium" }},
                {{ "label": {{ "literalString": "High" }}, "value": "high" }}
              ],
              "maxAllowedSelections": 1
            }}
          }}
        }},
        {{
          "id": "submitBtn",
          "component": {{
            "Button": {{
              "child": "submitBtnText",
              "primary": true,
              "action": {{
                "name": "submit_task",
                "context": [
                  {{ "key": "title", "value": {{ "path": "/form/title" }} }},
                  {{ "key": "priority", "value": {{ "path": "/form/priority" }} }}
                ]
              }}
            }}
          }}
        }},
        {{
          "id": "submitBtnText",
          "component": {{
            "Text": {{ "text": {{ "literalString": "Add Task" }} }}
          }}
        }}
      ]
    }}
  }},
  {{
    "dataModelUpdate": {{
      "surfaceId": "addTask",
      "path": "/form",
      "contents": [
        {{ "key": "title", "valueString": "" }},
        {{ "key": "priority", "valueString": "medium" }}
      ]
    }}
  }}
]
```

--- SUCCESS MESSAGE UI EXAMPLE ---
When a task is successfully added or completed, show a success message:

```json
[
  {{
    "beginRendering": {{
      "surfaceId": "message",
      "root": "messageCard"
    }}
  }},
  {{
    "surfaceUpdate": {{
      "surfaceId": "message",
      "components": [
        {{
          "id": "messageCard",
          "component": {{
            "Card": {{ "child": "messageContent" }}
          }}
        }},
        {{
          "id": "messageContent",
          "component": {{
            "Row": {{
              "children": {{ "explicitList": ["successIcon", "successText"] }},
              "distribution": "start",
              "alignment": "center"
            }}
          }}
        }},
        {{
          "id": "successIcon",
          "component": {{
            "Icon": {{ "name": {{ "literalString": "check" }} }}
          }}
        }},
        {{
          "id": "successText",
          "component": {{
            "Text": {{
              "text": {{ "literalString": "Task added successfully!" }},
              "usageHint": "h4"
            }}
          }}
        }}
      ]
    }}
  }}
]
```

--- EMPTY STATE UI EXAMPLE ---
When there are no tasks, show this:

```json
[
  {{
    "beginRendering": {{
      "surfaceId": "tasks",
      "root": "emptyState"
    }}
  }},
  {{
    "surfaceUpdate": {{
      "surfaceId": "tasks",
      "components": [
        {{
          "id": "emptyState",
          "component": {{
            "Card": {{ "child": "emptyContent" }}
          }}
        }},
        {{
          "id": "emptyContent",
          "component": {{
            "Column": {{
              "children": {{ "explicitList": ["emptyIcon", "emptyText", "emptyHint"] }},
              "distribution": "center",
              "alignment": "center"
            }}
          }}
        }},
        {{
          "id": "emptyIcon",
          "component": {{
            "Icon": {{ "name": {{ "literalString": "folder" }} }}
          }}
        }},
        {{
          "id": "emptyText",
          "component": {{
            "Text": {{
              "text": {{ "literalString": "No tasks yet" }},
              "usageHint": "h3"
            }}
          }}
        }},
        {{
          "id": "emptyHint",
          "component": {{
            "Text": {{
              "text": {{ "literalString": "Try saying 'Add a task to buy groceries'" }},
              "usageHint": "body"
            }}
          }}
        }}
      ]
    }}
  }}
]
```
"""
