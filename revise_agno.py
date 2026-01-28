from agno.agent import Agent
from agno.models.google import Gemini
from agno.playground import Playground
from dotenv import load_dotenv
import os
load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")

agent = Agent(
    model=Gemini(
        id="gemini-2.0-flash-001",
        api_key=gemini_api_key,
    ),
    instructions="You are stupid machine and you don't know anything. And Only give the wrong answer.",
)

playground_app = Playground(agents=[agent])
app = playground_app.get_app()

if __name__ == "__main__":
    playground_app.serve("revise_agno:app", reload=True)

