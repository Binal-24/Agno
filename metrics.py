from typing import Iterator

from agno.agent import Agent, RunResponse
from agno.models.google import Gemini
from agno.tools.yfinance import YFinanceTool
from rich.pretty import pprint


agent = Agent(
    model=Gemini(
        id="gemini-2.0-flash-001"),
        tools=[YFinanceTool(stock_price=True, stock_history=True)],
        markdown=True,
        instructions=(
            "You are a helpful financial assistant. "
            "Use the tools provided to answer questions about stock prices and history. "
            "Respond in a clear and concise manner."
        ),
        show_tool_calls=True
)

agent.print_response(
    "what is stock price of NVDA?", stream=True)

#Print metrics per message
if agent.run_response.messages:
    for message in agent.run_response.messages:
        if message.role == "assistant":
            if message.content:
                print(f"Message: {message.content}")
            elif message.tool_calls:
                print("Tool Calls: {message.tool_calls}")
            print("---" * 5, "Metrics", "---" * 5)
            pprint(message.metrics)
            print("---" * 20)

# Print the aggregated metrics for the whole run
print("---" * 5, "Collected Metrics", "---" * 5)
pprint(agent.run_response.metrics)
# Print the aggregated metrics for the whole session
print("---" * 5, "Session Metrics", "---" * 5)
pprint(agent.session_metrics)