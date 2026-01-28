from agno.agent import Agent
from agno.models.google import Gemini
from agno.memory.v2.db.sqlite import SqliteMemoryDb
from agno.storage.sqlite import SqliteStorage
from agno.memory.v2.memory import Memory
from dotenv import load_dotenv
import os
load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")
# Path to the SQLite database (used for memory and session storage)
database = "/tmp/negotiate_memory.db"

# ------------------ Dummy data for brand and creator ------------------
brand_info = {
    "name": "Nike",
    "description": "A leading sportswear and lifestyle brand focusing on athletic performance and innovation.",
    "budget": 50,
    "campaign": {
        "name": "Summer Fitness Challenge",
        "goals": "Promote Nike fitness wear among 18-30 year olds",
        "duration": "1 month"
    }
}

creator_info = {
    "name": "Mike Rodriguez",
    "niche": "Fitness & Health",
    "followers": 75000,
    "engagement_rate": 5.8,
    "standard_rate": 750,
    "content_style": "High-energy workout videos",
    "past_brands": ["Protein World", "Gymshark"]
}

# Combine the details into a single text block for memory
initial_knowledge = f"""
Brand Info:
- Name: {brand_info['name']}
- Description: {brand_info['description']}
- Budget: {brand_info['budget']}
- Campaign: {brand_info['campaign']['name']} ({brand_info['campaign']['duration']})
- Goal: {brand_info['campaign']['goals']}

Creator Info:
- Name: {creator_info['name']}
- Niche: {creator_info['niche']}
- Followers: {creator_info['followers']}
- Engagement Rate: {creator_info['engagement_rate']}%
- Standard Rate: {creator_info['standard_rate']}
- Content Style: {creator_info['content_style']}
- Past Brands: {", ".join(creator_info['past_brands'])}
"""

# ------------------ Agent configuration ------------------
agent = Agent(
    name="NegotiateAgent",
    session_id="negotiate_session",
    model=Gemini(
        id="gemini-2.0-flash-001",
        api_key=gemini_api_key  # Replace with your Gemini API key
    ),
    description="You are Alex, a brand manager of Nike who negotiates with content creators to secure collaborations at the best budget.",
    instructions=(
        "Act as me, the brand manager, in a live chat conversation with a content creator. "
        "Convince them to collaborate at a slightly lower rate while keeping a good relationship. "
        "Always use the brand and creator details from memory in your answers."
    ),
    markdown=True,
    memory=Memory(
        db=SqliteMemoryDb(table_name="negotiate_memory", db_file=database)
    ),
    storage=SqliteStorage(table_name="agent_sessions", db_file=database)
)

# Add the initial knowledge to the agent's memory
#agent.memory.add("system", initial_knowledge)

# -------------- https://app.agno.com/playground?endpoint=localhost%3A7777/v1 ---- Main chat loop ------------------
if __name__ == "__main__":
    print("Negotiate Agent ready! Type 'exit' to quit.\n")

    # Prime the agent with a reminder message
    agent.print_response(
        "You now know the brand and creator details. Use them throughout the negotiation.",
        stream=True
    )

    # Start interactive chat loop
    user = input("Enter your message: ")

    while user.lower() != "exit":
        if user.strip():
            agent.print_response(user, stream=True)
        else:
            print("Please enter a valid message.")

        user = input("Enter your message: ")
