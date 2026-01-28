from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools.yfinance import YFinanceTools
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()
openrouter_key = os.getenv("OPENROUTER_API_KEY")

# Use OpenRouter to access Claude Sonnet model
model = OpenRouter(
    id="anthropic/claude-3.5-sonnet",  # Model via OpenRouter
    api_key=openrouter_key
)

# Create the Agent
agent = Agent(
    model=model,
    tools=[YFinanceTools(stock_price=True)],
    instructions="Use tables to display data. Don't include any other text.",
    markdown=True,
    debug_mode=True,
)

# Ask a question
agent.print_response("What is the stock price of Apple?", stream=True)
