# agent.py

from dotenv import load_dotenv
import os
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

# Step 1: Load environment variables from the .env file
load_dotenv()

# Step 2: Get your OpenRouter API key from the environment
openrouter_api_key = os.getenv("OPENROUTER_API_KEY")

# Step 3: Set up the model with OpenRouter
model = OpenRouter(
    id="gpt-3.5-turbo",  # You can also try "gpt-4o"
    api_key=openrouter_api_key
)

# Step 4: Create an agent using the model
agent = Agent(
    model=model,
    markdown=True,
    description="You are a helpful programming assistant who explains code and solves technical queries."
)

# Step 5: Interactive loop to ask programming questions
print("👩‍💻 CodeHelper is ready! Type your programming questions or 'exit' to quit.\n")

while True:
    question = input("🧠 Ask: ")
    if question.strip().lower() == "exit":
        print("👋 Goodbye!")
        break

    # Step 6: Get and print the AI's response
    agent.print_response(question, stream=True)
