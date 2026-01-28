from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.fal import FalTools
from dotenv import load_dotenv
import os

load_dotenv()
gemini_api_key = os.getenv("GEMINI_API_KEY")

fal_agent = Agent(
    name="Fal Video Generator Agent",
    model=Gemini(
        id="gemini-2.0-flash-001",
        api_key=gemini_api_key,
    ),
    tools=[FalTools("fal-ai/hunyuan-video")],
    description="You are an AI agent that can generate videos using the Fal API.",
    instructions=[
        "When the user asks you to create a video, use the `generate_media` tool to create the video.",
        "Return the URL as raw to the user.",
        "Don't convert video URL to markdown or anything else.",
    ],
    markdown=True,
    debug_mode=True,
    show_tool_calls=True,
)

fal_agent.print_response("Generate video of balloon in the ocean")