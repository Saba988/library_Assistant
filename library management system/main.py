from typing import Dict
from pydantic import BaseModel
import google.generativeai as genai

# -------------------------
# User Context (Pydantic Model)
# -------------------------
class UserContext(BaseModel):
    name: str
    member_id: str

# -------------------------
# Model Settings
# -------------------------
class ModelSettings(BaseModel):
    model: str = "gemini-1.5-flash"

# -------------------------
# Book Database
# -------------------------
BOOKS_DB: Dict[str, int] = {
    "Harry Potter": 3,
    "The Alchemist": 5,
    "Atomic Habits": 2,
    "Python Programming": 0,
}

# -------------------------
# Guardrail Agent
# -------------------------
def guardrail_agent(query: str) -> bool:
    keywords = ["book", "availability", "search", "timing", "library"]
    return any(word in query.lower() for word in keywords)

# -------------------------
# Function Tools
# -------------------------
def search_book(title: str) -> str:
    return f"✅ '{title}' exists." if title in BOOKS_DB else f"❌ '{title}' not found."

def check_availability(title: str, user: UserContext) -> str:
    if not user.member_id:
        return "🔒 Only registered members can check availability."
    return f"📚 Copies available: {BOOKS_DB.get(title, '❌ Not in database')}"

def get_library_timings() -> str:
    return "🕘 Mon–Fri: 9AM–7PM | Sat–Sun: 10AM–5PM"

# -------------------------
# Dynamic Instructions
# -------------------------
def dynamic_instruction(user: UserContext) -> str:
    return f"Hello {user.name}, welcome to the Library Assistant!"

# -------------------------
# Runner
# -------------------------
class Runner:
    def __init__(self, user: UserContext, settings: ModelSettings):
        self.user = user
        self.settings = settings
        
        self.model = genai.GenerativeModel(settings.model)

    def run_sync(self, query: str) -> str:
        if not guardrail_agent(query):
            return "⚠️ Sorry, I only handle library-related queries."
        if "search" in query.lower():
            return search_book(query.replace("search", "").strip())
        elif "availability" in query.lower():
            title = query.replace("availability", "").strip()
            return check_availability(title, self.user)
        elif "timing" in query.lower():
            return get_library_timings()
        else:
            return "⚠️ Couldn’t understand. Try again!"

# -------------------------
# Test
# -------------------------
if __name__ == "__main__":
    user = UserContext(name="saba", member_id="123")
    settings = ModelSettings()
    agent = Runner(user, settings)

    print(dynamic_instruction(user))
    print(agent.run_sync("search Harry Potter"))
    print(agent.run_sync("availability Atomic Habits"))
    print(agent.run_sync("timing"))
    print(agent.run_sync("what is your name?"))  # ignored (guardrail)
