from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()


openrouter_key = os.getenv("OPENROUTER_API_KEY")

# Create model (Claude via OpenRouter)
model = OpenRouter(
    id="anthropic/claude-3.5-sonnet",
    api_key=openrouter_key
)

# Agent with monitoring enabled
agent = Agent(
    model=model,
    markdown=True,
    monitoring=True  # This enables session logging to app.agno.com
)

# Run a prompt
agent.print_response("Share a 2 sentence horror story", stream=True)
