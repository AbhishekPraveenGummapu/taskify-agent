import os
from dotenv import load_dotenv
from google.cloud import firestore

from google.adk import Agent
from google.adk.tools.langchain_tool import LangchainTool
from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper

load_dotenv()
model_name = os.getenv("MODEL", "gemini-2.5-flash")

# --- REAL FIRESTORE DATABASE ---
# This client automatically finds credentials on Cloud Run
db = firestore.Client(database="hackpro")

def database_tool(action: str, category: str, content: str = "") -> str:
    """
    Manages tasks and notes in Google Cloud Firestore.
    Args:
        action: 'add' or 'list'
        category: 'tasks' or 'notes'
        content: The text to save (for 'add' only)
    """
    # Use a document named 'hackathon_data' in the 'app_state' collection
    doc_ref = db.collection("app_state").document(category)

    if action == "add":
        # Using array_union to append items to a list in Firestore
        doc_ref.set({
            "items": firestore.ArrayUnion([content])
        }, merge=True)
        return f"✅ Successfully saved to {category} in Firestore: {content}"

    elif action == "list":
        doc = doc_ref.get()
        if doc.exists:
            items = doc.to_dict().get("items", [])
            return f"Current {category}: " + ", ".join(items)
        return f"No {category} found yet."
    
    return "Error: Use 'add' or 'list'."

# --- WIKIPEDIA TOOL ---
wiki_tool = LangchainTool(
    tool=WikipediaQueryRun(api_wrapper=WikipediaAPIWrapper(top_k_results=1))
)

# --- THE PRIMARY AGENT ---
root_agent = Agent(
    name="primary_coordinator",
    model=model_name,
    instructions="""You are a Multi-Agent Coordinator.
    1. For info: Use 'WikipediaQueryRun'.
    2. To save a task/note: Use 'database_tool' with action='add'.
    3. To view tasks/notes: Use 'database_tool' with action='list'.
    You are connected to a live Google Firestore database.""",
    tools=[wiki_tool, database_tool]
)