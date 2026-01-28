from typing import Iterator
from agno.agent import Agent, RunResponseEvent
from agno.models.openrouter import OpenRouter
from agno.utils.pprint import pprint_run_response
from dotenv import load_dotenv
import os
import sys

# Load API key from .env
load_dotenv()
openrouter_key = os.getenv("OPENROUTER_API_KEY")
if not openrouter_key:
    sys.exit("ERROR: OPENROUTER_API_KEY not found. Please set it in your .env file.")

# Create agent with OpenRouter model
agent = Agent(
    model=OpenRouter(
        id="anthropic/claude-3-haiku",  # smaller & fast model
        api_key=openrouter_key
    ),
        monitoring=True  # Enable session logging to app.agno.com
)

# Run agent and return the response as a stream
response_stream: Iterator[RunResponseEvent] = agent.run(
    "Tell me a 5 second short story about a lion",
    stream=True
)

# Print the response stream in markdown format
pprint_run_response(response_stream, markdown=True)
