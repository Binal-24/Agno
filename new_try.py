from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools import tool
import os
from dotenv import load_dotenv

# ---- Global variable for balance ----
user_balance = None  

load_dotenv()
gemini_key = os.getenv("GEMINI_API_KEY")
# ---- Tool: update balance ----
@tool
def update_balance(action: str, amount: int):
    """
    Update the user's balance.
    action: "add" or "spend"
    amount: integer amount to update
    """
    global user_balance
    if user_balance is None:
        return "I don’t know your balance yet. Please set it first."

    if action == "add":
        user_balance += amount
        return f"Added {amount}. Balance is now {user_balance}"
    elif action == "spend":
        user_balance -= amount
        return f"Spent {amount}. Balance is now {user_balance}"
    else:
        return "Invalid action. Use 'add' or 'spend'."

# ---- Agent ----
agent = Agent(
    model=Gemini(
        id="gemini-2.0-flash-001",
        api_key=gemini_key,
    ),
    tools=[update_balance],
    instructions="You are a financial assistant. Use the update_balance tool to manage the user's money."
)

# ---- Conversation ----
if user_balance is None:
    user_balance = int(input("💰 Please enter your current balance: "))

print(agent.run("Add 200"))
print(agent.run("Spend 50"))
print("Final Balance:", user_balance)
