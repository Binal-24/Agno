from agno.agent import Agent
from agno.models.google import Gemini
from agno.playground import Playground
from dotenv import load_dotenv
import os
load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")


agent = Agent(
    name="Gemini Agent",
    description="An agent that uses the Gemini model to answer questions.",
    model=Gemini(
        id="gemini-2.0-flash-001",
        api_key=gemini_api_key,
    ),
    instructions="Assume that your are working as a helpful assistant. You are given a task to complete.",
    markdown=True,
    monitoring=True)

agent.print_response("who is the president of the united states?", stream=True)

playground_app = Playground(agents=[agent])
app = playground_app.get_app()

if __name__ == "__main__":
    playground_app.serve("main:app", reload=True)