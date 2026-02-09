# A2UI Task Manager - Agent

Python backend for the A2UI Task Manager demo.

## Quick Start

```bash
# Install
pip install -e .

# Run in mock mode (no API key needed)
python -m agent

# Run in live mode (requires free Gemini API key)
export GEMINI_API_KEY="your-key-here"
python -m agent --mode live
```

## Files

- `__main__.py` - Server entry point
- `mock_agent.py` - Mock agent (no API required)
- `gemini_agent.py` - Live Gemini API agent
- `tools.py` - Task management functions
