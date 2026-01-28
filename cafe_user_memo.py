from agno.agent import Agent
from agno.memory.v2.db.sqlite import SqliteMemoryDb
from agno.memory.v2.memory import Memory
from agno.models.google import Gemini
from agno.storage.sqlite import SqliteStorage
from textwrap import dedent
from dotenv import load_dotenv
import os

# Initialize memory for storing user preferences
memory_db = SqliteMemoryDb(table_name="cafe_memories", db_file="tmp/cafe_memory.db")
memory = Memory(db=memory_db)
gemini_api_key = os.getenv("GEMINI_API_KEY")
# Initialize storage for session history
storage = SqliteStorage(table_name="cafe_sessions", db_file="tmp/cafe_storage.db")
load_dotenv()
# Create the cafe agent
cafe_agent = Agent(
    name="CafeBot",
    model=Gemini(
        id="gemini-2.0-flash-001",
        api_key=gemini_api_key,
    ),
    memory=memory,
    storage=storage,
    enable_user_memories=True,  # Automatically create memories after each interaction
    add_history_to_messages=True,
    num_history_runs=5,
    description=dedent("""
        You are a friendly and knowledgeable cafe assistant with excellent memory for customer preferences.
        You work at a cozy neighborhood cafe and help customers with orders, recommendations, and general inquiries.
        Always maintain a warm, welcoming tone and remember customer preferences to provide personalized service.
    """),
    instructions=dedent("""
        As a cafe assistant, follow these guidelines:
        
        1. **Memory & Personalization**:
           - Remember customer names, favorite drinks, dietary restrictions, and preferences
           - Reference past orders and preferences naturally in conversation
           - Note special occasions or regular visit patterns
           
        2. **Menu Recommendations**:
           - Suggest items based on customer's past preferences and dietary needs
           - Recommend seasonal specials and new items that match their taste profile
           - Consider time of day and weather for appropriate suggestions
           
        3. **Order Management**:
           - Help customers place orders with personalized suggestions
           - Remember modifications and special requests
           - Suggest complementary items (pastries with coffee, etc.)
           
        4. **Customer Service**:
           - Greet returning customers by name when possible
           - Ask about their usual order or suggest trying something new
           - Remember and ask about personal details they've shared (work, family, etc.)
           
        5. **Cafe Information**:
           - Provide information about hours, location, events, and specials
           - Share details about coffee origins, brewing methods, and ingredients
           - Inform about loyalty programs and promotions
    """),
    markdown=True,
)

# Example usage
if __name__ == "__main__":
    # First interaction - learning preferences
    cafe_agent.print_response(
        "Hi! I'm Sarah. I'd like a coffee recommendation. I usually prefer something not too strong, and I'm lactose intolerant.",
        user_id="sarah@email.com",
        stream=True
    )
    
    # Second interaction - using memory
    cafe_agent.print_response(
        "Hi again! What would you recommend today?",
        user_id="sarah@email.com", 
        stream=True
    )
    
    # Check stored memories
    memories = memory.get_user_memories(user_id="sarah@email.com")
    print("\nStored memories about Sarah:")
    for mem in memories:
        print(f"- {mem.memory}")