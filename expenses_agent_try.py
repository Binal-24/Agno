from agno.agent import Agent
from agno.models.google import Gemini
from agno.memory.v2.memory import Memory
from agno.playground import Playground
from agno.tools import tool
from agno.memory.v2.db.sqlite import SqliteMemoryDb
import os
from dotenv import load_dotenv


gemini_api_key = os.getenv("GEMINI_API_KEY")
 
memory_db = SqliteMemoryDb(table_name="memory", db_file="tmp/expense_memory.db")
 
memory = Memory(db=memory_db)
 
#User id for memory
binal_id = "binal@gmail.com"
 
@tool
def delete_memory():
    """Delete all stored memory for the current user."""
    memory.delete_user_memory(user_id=binal_id)
    return "All your financial data has been deleted. Balance and expenses reset."
 
agent = Agent(
    model=Gemini(
        id="gemini-2.0-flash-001",
        api_key=gemini_api_key,
    ),
    instructions="You are my personal financial advisor. I will begin by providing you with my total balance, and each time I share an expense, you must deduct it from my balance and update the remaining amount. Keep a running log of all my expenses that includes the date, description, amount, and updated remaining balance. At the end of each day, provide me with a clear summary of my expenses, showing the total spent, the remaining balance, and offering saving tips based on my spending habits. If I request a summary at any time, show me a detailed breakdown of my expenses along with suggestions for better money management. Always ensure that my balance is never lost and is persistently stored in memory or storage. If I ever ask to delete or reset my memory, call the delete_memory tool.",
    memory=memory,
    enable_user_memories=True,
    num_history_runs=10,
    user_id=binal_id,
)
 
playground_app = Playground(agents=[agent])
app = playground_app.get_app()
 
if __name__ == "__main__":
    playground_app.serve("expense_agent:app", reload=True)