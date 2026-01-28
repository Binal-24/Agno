from agno.agent import Agent
from agno.models.google import Gemini
from agno.memory.v2.db.sqlite import SqliteMemoryDb
from agno.memory.v2.memory import Memory
from agno.storage.sqlite import SqliteStorage
from textwrap import dedent
from typing import Optional, Dict, Any
import uuid
import json
import random
import os
import re
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise EnvironmentError("Please set GEMINI_API_KEY in your environment or .env file")

# -----------------------------
# Dummy creator database
# -----------------------------
CREATORS_DATABASE = {
    "lifestyle_sarah": {
        "name": "Sarah Johnson",
        "niche": "Lifestyle & Fashion",
        "followers": 50000,
        "engagement_rate": 4.2,
        "standard_rate": 500,
        "interested_in_campaigns": True,
        "previous_brands": ["Nike", "Sephora"],
        "content_style": "Aesthetic, minimalist posts",
        "negotiation_attempts": 0,
        "max_negotiation_attempts": 3
    },
    "fitness_mike": {
        "name": "Mike Rodriguez",
        "niche": "Fitness & Health",
        "followers": 75000,
        "engagement_rate": 5.8,
        "standard_rate": 750,
        "interested_in_campaigns": True,
        "previous_brands": ["Protein World", "Gymshark"],
        "content_style": "High-energy workout videos",
        "negotiation_attempts": 0,
        "max_negotiation_attempts": 3
    },
    "food_emma": {
        "name": "Emma Chen",
        "niche": "Food & Cooking",
        "followers": 30000,
        "engagement_rate": 6.1,
        "standard_rate": 300,
        "interested_in_campaigns": False,
        "previous_brands": ["HelloFresh", "Blue Apron"],
        "content_style": "Recipe tutorials and food photography",
        "negotiation_attempts": 0,
        "max_negotiation_attempts": 3
    },
    "tech_alex": {
        "name": "Alex Thompson",
        "niche": "Tech Reviews",
        "followers": 120000,
        "engagement_rate": 3.9,
        "standard_rate": 1200,
        "interested_in_campaigns": True,
        "previous_brands": ["Samsung", "Apple"],
        "content_style": "In-depth product reviews",
        "negotiation_attempts": 0,
        "max_negotiation_attempts": 3
    },
    "travel_lisa": {
        "name": "Lisa Park",
        "niche": "Travel & Adventure",
        "followers": 85000,
        "engagement_rate": 4.7,
        "standard_rate": 800,
        "interested_in_campaigns": True,
        "previous_brands": ["Airbnb", "Booking.com"],
        "content_style": "Stunning travel photography",
        "negotiation_attempts": 0,
        "max_negotiation_attempts": 3
    }
}

# -----------------------------
# Brand Manager Class
# -----------------------------
class BrandManagerAgent:
    def __init__(self, db_file: str = "tmp/brand_manager.db"):
        self.db_file = db_file
        self.creators_db: Dict[str, Dict[str, Any]] = json.loads(json.dumps(CREATORS_DATABASE))

        # Initialize persistent memory
        self.memory_db = SqliteMemoryDb(table_name="user_memories", db_file=self.db_file)
        self.memory = Memory(
            model=Gemini(id="gemini-2.0-flash-001", api_key=api_key),
            db=self.memory_db
        )

        # Storage for session history
        self.storage = SqliteStorage(
            table_name="agent_sessions",
            db_file=self.db_file,
            auto_upgrade_schema=True
        )

    # -----------------------------
    # Helper methods
    # -----------------------------
    def get_creator_info(self, creator_id: str) -> Dict[str, Any]:
        return self.creators_db.get(creator_id, {})

    def update_negotiation_attempts(self, creator_id: str) -> None:
        if creator_id in self.creators_db:
            self.creators_db[creator_id]["negotiation_attempts"] += 1

    def record_deal_agreement(self, creator_id: str, agreed_rate: float) -> Dict[str, Any]:
        creator_info = self.get_creator_info(creator_id)
        std_rate = creator_info.get("standard_rate", 0)
        savings = std_rate - agreed_rate

        # Add to memory
        self.memory.add_user_memory(
            memory=(
                f"Deal closed with {creator_info.get('name')} at ${agreed_rate}. "
                f"Savings: ${savings} from standard rate of ${std_rate}."
            ),
            user_id=creator_id
        )

        return {
            "creator_id": creator_id,
            "creator_name": creator_info.get("name", "Unknown"),
            "standard_rate": std_rate,
            "agreed_rate": agreed_rate,
            "savings": savings,
            "niche": creator_info.get("niche", "Unknown"),
            "followers": creator_info.get("followers", 0)
        }

    def _creator_context(self, creator_info: Dict[str, Any]) -> str:
        return dedent(f"""
        CREATOR PROFILE:
        - Name: {creator_info.get('name')}
        - Niche: {creator_info.get('niche')}
        - Followers: {creator_info.get('followers'):,}
        - Engagement Rate: {creator_info.get('engagement_rate')}%
        - Standard Rate: ${creator_info.get('standard_rate')}
        - Interested: {creator_info.get('interested_in_campaigns')}
        - Previous Brands: {', '.join(creator_info.get('previous_brands', []))}
        - Content Style: {creator_info.get('content_style')}
        - Negotiation Attempts: {creator_info.get('negotiation_attempts')}/{creator_info.get('max_negotiation_attempts')}
        """)

    def create_agent(self, creator_id: str, session_id: Optional[str] = None) -> Agent:
        creator_info = self.get_creator_info(creator_id)
        if not creator_info:
            raise ValueError(f"Creator {creator_id} not found")

        session_id = session_id or str(uuid.uuid4())

        # Agent instructions
        instructions = dedent(f"""
            You are chatting directly with {creator_info['name']} to negotiate a collaboration.

            Rules:
            - Their standard rate: ${creator_info['standard_rate']}
            - Negotiations allowed: {creator_info['max_negotiation_attempts']}
            - Current attempts: {creator_info['negotiation_attempts']}

            Strategy:
            - Chat casually (not email)
            - Praise their {creator_info['niche']} work
            - Mention their past collaborations ({', '.join(creator_info['previous_brands'])})
            - Offer 10-20% below their rate
            - Focus on long-term partnership and exposure
            - Stop after max attempts
            - Record deal if agreed
        """)

        return Agent(
            name="Brand Manager",
            model=Gemini(id="gemini-2.0-flash-001", api_key=api_key),
            session_id=session_id,
            user_id=creator_id,
            memory=self.memory,
            enable_agentic_memory=True,
            enable_user_memories=True,
            storage=self.storage,
            add_history_to_messages=True,
            num_history_runs=5,
            read_chat_history=True,
            description=dedent(f"You are a skilled negotiator.\n\n{self._creator_context(creator_info)}"),
            instructions=instructions,
            markdown=True,
        )

    # -----------------------------
    # Simulated Creator Response
    # -----------------------------
    def simulate_creator_response(self, creator_info: Dict[str, Any]) -> str:
        attempts = creator_info["negotiation_attempts"]
        max_attempts = creator_info["max_negotiation_attempts"]
        rate = creator_info["standard_rate"]

        if not creator_info["interested_in_campaigns"]:
            return ("Hey! Thanks for reaching out, but I'm taking a break from collaborations "
                    "right now. Let's connect again in a few months?")

        if attempts == 0:
            return f"Hi! Thanks for reaching out. My standard rate is ${rate}. What's the project about?"

        if attempts == 1:
            return f"I appreciate it, but ${int(rate * 0.8)} is lower than I usually take. Could we do ${int(rate * 0.9)}?"

        if attempts == 2:
            if random.random() < 0.6:
                agreed_rate = int(rate * random.uniform(0.85, 0.95))
                return f"Alright, I like your approach. Let's do ${agreed_rate}. Deal?"
            else:
                return f"My absolute lowest is ${int(rate * 0.9)}. That's final."

        if attempts >= max_attempts:
            return "I appreciate your time, but I don't think we can make it work right now."

        return "Let me think about it and get back to you."

# -----------------------------
# Main Simulation Loop
# -----------------------------
def run_negotiation(creator_id: str, brand_manager: BrandManagerAgent):
    creator_info = brand_manager.get_creator_info(creator_id)
    print(f"\n{'='*60}\nNEGOTIATING WITH: {creator_info['name']}\n{'='*60}")

    agent = brand_manager.create_agent(creator_id)

    # First outreach
    budget_offer = int(creator_info["standard_rate"] * 0.8)
    initial_msg = (
        f"Hey! We'd love to collaborate with you. Your {creator_info['content_style']} "
        f"is a perfect fit. Our budget is ${budget_offer}. What do you think?"
    )
    print("\nBRAND MANAGER:")
    agent.print_response(initial_msg, stream=True)

    while True:
        response = brand_manager.simulate_creator_response(creator_info)
        print(f"\n{creator_info['name'].upper()}:\n{response}")

        brand_manager.update_negotiation_attempts(creator_id)

        # Deal detection
        if "deal" in response.lower() or "let's do" in response.lower():
            match = re.search(r"\$(\d+)", response)
            if match:
                agreed_rate = int(match.group(1))
                deal = brand_manager.record_deal_agreement(creator_id, agreed_rate)
                print(f"\n🎉 DEAL AGREED! Saved ${deal['savings']} from standard rate.")
            break

        if "don't think we can" in response.lower() or "can't make" in response.lower():
            print("\n❌ Negotiation ended with no agreement.")
            break

        # Next attempt
        attempts = creator_info["negotiation_attempts"]
        if attempts >= creator_info["max_negotiation_attempts"]:
            print("\n❌ Max negotiation attempts reached.")
            break

        print(f"\nBRAND MANAGER (Attempt {attempts + 1}):")
        agent.print_response(response, stream=True)


def main():
    brand_manager = BrandManagerAgent()
    for creator_id in CREATORS_DATABASE.keys():
        run_negotiation(creator_id, brand_manager)

if __name__ == "__main__":
    main()
