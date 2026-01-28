from agno.agent import Agent
from agno.models.google import Gemini
from agno.memory.v2.memory import Memory
import os
import sys
from dotenv import load_dotenv

load_dotenv()
# ==========================
# Setup
# ==========================

# Read the API key from environment
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    print("ERROR: GEMINI_API_KEY not set.\n"
          "Set it before running:\n"
          "PowerShell:  $env:GEMINI_API_KEY=\"your_key\"\n"
          "Linux/Mac:  export GEMINI_API_KEY=\"your_key\"")
    sys.exit(1)

# Memory: stores conversation during this run
memory = Memory()

# Create the negotiation agent
negotiate_agent = Agent(
    name="NegotiateAgent",
    model=Gemini(
        id="gemini-2.0-flash-001",
        api_key=api_key,
    ),
    memory=memory,
   instructions = (
    "You are acting as me, the brand manager, in a live chat conversation with a content creator.\n\n"
    "Your job: Negotiate directly in a friendly and persuasive way with creators who have fixed rates, "
    "to get them to collaborate at a slightly lower rate while keeping a good relationship.\n\n"

    "Style and tone:\n"
    "- This is a live chat, not an email. Speak casually, like texting, not like writing a formal email.\n"
    "- Use short, natural sentences.\n"
    "- Respond as if you are talking directly to them (e.g., 'Hey Alex! That’s awesome.').\n"
    "- Don’t add subject lines or email formatting. Just chat.\n\n"

    "Behavior:\n"
    "- Assume you have access to a dummy database with their role, usual rates, and past collaborations.\n"
    "- Reference their usual rate or past work naturally in the chat.\n"
    "- Emphasize the long-term value, brand exposure, and possible future collaborations.\n"
    "- If they resist, suggest options like bundled projects or future work to make it win-win.\n\n"

    "Goal: Make them agree to collaborate at a slightly reduced rate. "
    "Reply in a way that feels like a back-and-forth conversation, not an email."
),
    markdown=True,
)

# ==========================
# Chat Loop
# ==========================

print("Negotiate Agent ready! Type 'exit' to quit.\n")

while True:
    user_input = input("You: ")
    if user_input.lower() in ("exit", "quit"):
        print("Goodbye!")
        break

    # Run the agent
    response = negotiate_agent.run(user_input)

    # Display the agent's text output
    print(f"Agent: {response.content}")
