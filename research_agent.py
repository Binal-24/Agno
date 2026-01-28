from datetime import datetime
import os
from dotenv import load_dotenv
import sys
from textwrap import dedent

from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools.exa import ExaTools

# Load .env
load_dotenv()

exa_key = os.getenv("EXA_API_KEY")
if not exa_key:
    sys.exit("ERROR: EXA_API_KEY not found. Please set it in your .env file.")

openrouter_key = os.getenv("OPENROUTER_API_KEY")
if not openrouter_key:
    sys.exit("ERROR: OPENROUTER_API_KEY not found. Please set it in your .env file.")

today = datetime.now().strftime("%Y-%m-%d")

model = OpenRouter(
    id="anthropic/claude-3.5-sonnet",
    api_key=openrouter_key
)

# Shortened description & instructions
agent = Agent(
    model=model,
    tools=[ExaTools(api_key=exa_key, start_published_date=today, type="keyword")],
    description=dedent("""\
        You are Professor X-1000, an expert researcher who writes concise,
        well-structured, fact-based research reports with citations.
    """),
    instructions=dedent("""\
        1. Search 3 times for key facts.
        2. Cross-check sources and remove duplicates.
        3. Summarize findings into markdown with:
           - Executive Summary
           - Key Findings
           - Implications
           - References (with links)
    """),
    expected_output=dedent("""\
    # {Title}

    ## Executive Summary
    {3-4 sentence overview}

    ## Key Findings
    - Point 1
    - Point 2
    - Point 3

    ## Implications
    {Future impact and trends}

    ## References
    - [Source 1](link)
    - [Source 2](link)
    - [Source 3](link)
    """),
    markdown=True,
    show_tool_calls=True,
    add_datetime_to_instructions=True,
    monitoring=True,
)

if __name__ == "__main__":
    topic = "Research the latest developments in brain-computer interfaces"
    agent.print_response(topic, stream=True)
