# A2UI Task Manager - Entry Point
# Run with: python -m agent
#
# Modes:
#   --mode mock  (default) - No API key needed, pre-defined responses
#   --mode live            - Uses free Gemini API (requires GEMINI_API_KEY)

import logging
import os
import json

import click
import uvicorn
from dotenv import load_dotenv
from starlette.applications import Starlette
from starlette.middleware.cors import CORSMiddleware
from starlette.routing import Route
from starlette.requests import Request
from starlette.responses import JSONResponse, StreamingResponse

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global agent instance
agent = None
agent_mode = "mock"


def get_agent():
    """Get or create the agent instance."""
    global agent

    if agent is None:
        if agent_mode == "live":
            from gemini_agent import GeminiTaskManagerAgent
            agent = GeminiTaskManagerAgent()
            logger.info("Using LIVE agent (free Gemini API)")
        else:
            from mock_agent import MockTaskManagerAgent
            agent = MockTaskManagerAgent()
            logger.info("Using MOCK agent (no API key required)")

    return agent


async def health(request: Request) -> JSONResponse:
    """Health check endpoint."""
    return JSONResponse({
        "status": "healthy",
        "agent": "task-manager",
        "mode": agent_mode
    })


async def query(request: Request) -> JSONResponse:
    """Handle a query to the agent."""
    try:
        body = await request.json()
        message = body.get("message", "")
        session_id = body.get("session_id", "default")

        if not message:
            return JSONResponse(
                {"error": "Message is required"},
                status_code=400
            )

        current_agent = get_agent()
        result = None

        async for response in current_agent.stream(message, session_id):
            if response.get("is_task_complete"):
                result = response.get("content", "")

        # Parse the response to extract text and A2UI JSON
        text_part = result or ""
        a2ui_part = []

        if result and "---a2ui_JSON---" in result:
            parts = result.split("---a2ui_JSON---", 1)
            text_part = parts[0].strip()
            try:
                json_str = parts[1].strip()
                # Clean up potential markdown code blocks
                if json_str.startswith("```"):
                    json_str = json_str.split("```")[1]
                    if json_str.startswith("json"):
                        json_str = json_str[4:]
                json_str = json_str.strip()
                a2ui_part = json.loads(json_str)
            except json.JSONDecodeError as e:
                logger.warning(f"Failed to parse A2UI JSON: {e}")
                logger.warning(f"JSON string was: {json_str[:200]}...")

        return JSONResponse({
            "text": text_part,
            "a2ui": a2ui_part,
            "surfaceId": "tasks",
        })

    except Exception as e:
        logger.error(f"Error processing query: {e}")
        import traceback
        traceback.print_exc()
        return JSONResponse(
            {"error": str(e)},
            status_code=500
        )


async def stream(request: Request) -> StreamingResponse:
    """Stream responses from the agent."""
    try:
        body = await request.json()
        message = body.get("message", "")
        session_id = body.get("session_id", "default")

        if not message:
            return JSONResponse(
                {"error": "Message is required"},
                status_code=400
            )

        async def event_generator():
            current_agent = get_agent()
            async for response in current_agent.stream(message, session_id):
                yield f"data: {json.dumps(response)}\n\n"

        return StreamingResponse(
            event_generator(),
            media_type="text/event-stream"
        )

    except Exception as e:
        logger.error(f"Error in stream: {e}")
        return JSONResponse(
            {"error": str(e)},
            status_code=500
        )


# Define routes
routes = [
    Route("/health", health, methods=["GET"]),
    Route("/query", query, methods=["POST"]),
    Route("/stream", stream, methods=["POST"]),
]


@click.command()
@click.option("--host", default="localhost", help="Host to bind to")
@click.option("--port", default=8000, help="Port to bind to")
@click.option("--mode", default="mock", type=click.Choice(["mock", "live"]),
              help="Agent mode: 'mock' (no API key) or 'live' (requires Gemini API key)")
def main(host: str, port: int, mode: str):
    """Start the Task Manager agent server.

    By default runs in MOCK mode (no API key required).
    Use --mode live to use the real Gemini API (free tier available).
    """
    global agent_mode
    agent_mode = mode

    if mode == "live":
        if not os.getenv("GEMINI_API_KEY"):
            logger.error("")
            logger.error("=" * 50)
            logger.error("  GEMINI_API_KEY not set!")
            logger.error("=" * 50)
            logger.error("")
            logger.error("  Get a FREE API key at:")
            logger.error("  https://aistudio.google.com/app/apikey")
            logger.error("")
            logger.error("  Then run:")
            logger.error("  export GEMINI_API_KEY='your-key-here'")
            logger.error("  python -m agent --mode live")
            logger.error("")
            logger.error("  Or run without --mode live for mock mode")
            logger.error("=" * 50)
            exit(1)

    logger.info("")
    logger.info("=" * 50)
    logger.info("  A2UI Task Manager")
    logger.info("=" * 50)
    logger.info(f"  Mode: {mode.upper()}")
    if mode == "mock":
        logger.info("  (No API key required)")
    else:
        logger.info("  (Using free Gemini API)")
    logger.info(f"  URL:  http://{host}:{port}")
    logger.info("=" * 50)
    logger.info("")
    logger.info("Endpoints:")
    logger.info(f"  GET  http://{host}:{port}/health")
    logger.info(f"  POST http://{host}:{port}/query")
    logger.info("")

    # Create the Starlette app
    app = Starlette(routes=routes)

    # Add CORS middleware for local development
    app.add_middleware(
        CORSMiddleware,
        allow_origin_regex=r"http://localhost:\d+",
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Run the server
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    main()
