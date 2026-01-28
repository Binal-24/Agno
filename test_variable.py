from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools import tool

# Global variable for storing user balance
user_balance = None  
from dotenv import load_dotenv
import os
load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")

@tool
def spend_money(amount: int):
    global user_balance
    if user_balance is None:
        return "I don’t know your balance yet."
    user_balance -= amount
    return f"Spent {amount}. Remaining balance = {user_balance}"

@tool
def add_money(amount: int):
    global user_balance
    if user_balance is None:
        return "I don’t know your balance yet."
    user_balance += amount
    return f"Added {amount}. New balance = {user_balance}"

# Create agent
agent = Agent(
    model=Gemini(
        id="gemini-2.0-flash-001",
        api_key=gemini_api_key,
    ),
    tools=[spend_money, add_money],
    instructions="You are a financial assistant. Ask the user for their current balance at the start of the conversation."
)

# ---- START OF CONVERSATION ----
if user_balance is None:
    # First thing we do: ask user their balance
    user_balance = int(input("💰 What is your current balance? "))

print(agent.run("Add 200 to my balance"))
print(agent.run("Spend 100"))
print("Final Balance:", user_balance)
