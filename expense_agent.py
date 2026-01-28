from agno.agent import Agent
from agno.models.google import Gemini
from agno.playground import Playground
from agno.storage.sqlite import SqliteStorage
from agno.tools import tool
import os
import dotenv

# Global variables
bal = None
total_spent = 0.0
category_spending = {}  # {category: amount}
gemini_api_key = os.getenv("GEMINI_API_KEY")
@tool(show_result=True)
def set_balance(amount: float) -> str:
    """Set the initial main balance (only once at the start)."""
    global bal, total_spent, category_spending
    bal = amount
    total_spent = 0.0
    category_spending = {}
    return f"Main balance set to ₹{bal}"

@tool(show_result=True)
def update_balance(amount: float, category: str = "General", operation: str = "deduct") -> str:
    """Update the balance by adding or deducting money with optional category."""
    global bal, total_spent, category_spending
    if bal is None:
        return "Balance not set yet. Please set your main balance first."

    if operation.lower() == "add":
        bal += amount
        return f"₹{amount} added. New balance: ₹{bal}"
    elif operation.lower() == "deduct":
        if bal >= amount:
            bal -= amount
            total_spent += amount

            # track spending by category
            category = category.capitalize()
            category_spending[category] = category_spending.get(category, 0) + amount

            return f"₹{amount} spent on {category}. New balance: ₹{bal}"
        else:
            return f"Insufficient balance! Current balance: ₹{bal}, Requested: ₹{amount}"
    else:
        return "Invalid operation. Use 'add' or 'deduct'."

@tool(show_result=True)
def get_balance() -> str:
    """Get the current remaining balance."""
    global bal
    if bal is None:
        return "Balance not set yet. Please set your main balance first."
    return f"Current balance: ₹{bal}"

@tool(show_result=True)
def get_total_spending() -> str:
    """Get the total amount spent so far."""
    global total_spent
    return f"Total spending so far: ₹{total_spent}"

@tool(show_result=True)
def get_category_report() -> str:
    """Get spending breakdown by category."""
    global category_spending, total_spent
    if not category_spending:
        return "No spending recorded yet."
    
    report = "Spending by category:\n"
    for cat, amt in category_spending.items():
        report += f" - {cat}: ₹{amt}\n"
    report += f"\nTotal Spending: ₹{total_spent}"
    return report

# Create expense tracker agent
expense_agent = Agent(
    name="Expense Tracker",
    model=Gemini(
        id="gemini-2.0-flash-001",
        api_key=gemini_api_key,
    ),
    tools=[set_balance, update_balance, get_balance, get_total_spending, get_category_report],
    instructions=[
        "You are a personal finance advisor and expense tracker.",
        "If the balance is not set, ask the user to set it using `set_balance`.",
        "Help users track expenses with categories (like Food, Travel, Shopping).",
        "Always show the current balance after transactions.",
        "Provide helpful financial advice when appropriate.",
        "Use `get_category_report` to show spending breakdown."
    ],
    description="Expense tracker with category-wise spending reports",
    storage=SqliteStorage(table_name="expense_agent", db_file="tmp/expense_tracker.db"),
    add_history_to_messages=True,
    markdown=True,
)

# Create playground
playground = Playground(
    agents=[expense_agent],
    name="Expense Tracker",
    description="Track your expenses and manage your budget",
    app_id="expense-tracker",
)

app = playground.get_app()

if __name__ == "__main__":
    playground.serve(app="expense_agent:app", reload=True)
