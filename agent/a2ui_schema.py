# A2UI JSON Schema Definition
# This schema defines the valid structure for A2UI messages
# The agent uses this to generate valid UI JSON that the client can render

A2UI_SCHEMA = r'''
{
  "title": "A2UI Message Schema",
  "description": "Schema for A2UI messages that describe UI components",
  "type": "object",
  "properties": {
    "beginRendering": {
      "type": "object",
      "description": "Signals the client to begin rendering a surface",
      "properties": {
        "surfaceId": { "type": "string" },
        "root": { "type": "string" }
      },
      "required": ["root", "surfaceId"]
    },
    "surfaceUpdate": {
      "type": "object",
      "description": "Updates a surface with UI components",
      "properties": {
        "surfaceId": { "type": "string" },
        "components": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "id": { "type": "string" },
              "component": { "type": "object" }
            },
            "required": ["id", "component"]
          }
        }
      },
      "required": ["surfaceId", "components"]
    },
    "dataModelUpdate": {
      "type": "object",
      "description": "Updates the data model for a surface",
      "properties": {
        "surfaceId": { "type": "string" },
        "path": { "type": "string" },
        "contents": { "type": "array" }
      },
      "required": ["contents", "surfaceId"]
    },
    "deleteSurface": {
      "type": "object",
      "description": "Deletes a surface",
      "properties": {
        "surfaceId": { "type": "string" }
      },
      "required": ["surfaceId"]
    }
  }
}
'''
