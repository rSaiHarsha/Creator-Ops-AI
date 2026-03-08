
from langgraph.graph import StateGraph
from typing import TypedDict
from agents import creator_agent, verifier_agent, researcher_agent
from image_agent import fetch_images
from db import save_draft, save_final_article, save_review

class ArticleState(TypedDict):
    topic: str
    plan: dict
    draft: str
    notes: str
    approved: bool
    version: int
    revision_count: int


# ---------- NODES ----------

def researcher_node(state: ArticleState):
    print(f"\n[AGENT ACTIVATED] 🔍 Researcher: Planning for '{state['topic']}'")
    plan = researcher_agent(state["topic"])
    print("✅ Researcher completed the plan.")
    return {"plan": plan, "revision_count": 0}



def creator_node(state: ArticleState):
    current_revisions = state.get("revision_count", 0) + 1
    
    print(f"\n[AGENT ACTIVATED] ✍️ Creator: Drafting version {state['version']} (Attempt #{current_revisions})")
    
    draft = creator_agent(state["topic"], state["plan"], state["notes"])
    save_draft(state["topic"], draft, state["notes"], state["version"])
    
    print(f"✅ Draft #{current_revisions} created.")
    return {"draft": draft, "revision_count": current_revisions}



def verifier_node(state: ArticleState):
    print(f"\n[AGENT ACTIVATED] ⚖️ Verifier: Reviewing Draft #{state['revision_count']}...")
    review = verifier_agent(state["draft"])

    if review.startswith("APPROVED"):
        return {"approved": True}

    
    elif review.startswith("CREATOR:"):
        notes = review.replace("CREATOR:", "").strip()
        save_review(state["topic"], notes, state["version"])
        return {
            "notes": notes,
            "approved": False,
            "version": state["version"] + 1,
            "route": "creator"
        }
    elif review.startswith("RESEARCHER:"):
        notes = review.replace("RESEARCHER:", "").strip()
        save_review(state["topic"], notes, state["version"])
        return {
        "notes": notes,
        "approved": False,
        "version": state["version"] + 1,
        "route": "creator"   # force rewrite, not re-research
    }


    else:
        # fallback → creator
        return {
            "notes": review,
            "approved": False,
            "version": state["version"] + 1,
            "route": "creator"
        }


def image_node(state: ArticleState):
    print(f"\n[AGENT ACTIVATED] 🖼️ Image Agent: Fetching images for final article...")
    image_queries = state["plan"]["image_queries"]
    images = fetch_images(image_queries)

    content = state["draft"]
    lines = content.split("\n")

    new_lines = []
    image_index = 0

    for line in lines:
        new_lines.append(line)
        if line.startswith("## ") and image_index < len(images):
            new_lines.append(f"\n[[IMAGE_{image_index+1}]]\n")
            image_index += 1

    final_content = "\n".join(new_lines)

    save_final_article(state["topic"], final_content, images)
    return state


# ---------- GRAPH ----------

graph = StateGraph(ArticleState)

graph.add_node("researcher", researcher_node)
graph.add_node("creator", creator_node)
graph.add_node("verifier", verifier_node)
graph.add_node("image", image_node)

graph.set_entry_point("researcher")

graph.add_edge("researcher", "creator")
graph.add_edge("creator", "verifier")


# CONDITIONAL ROUTING FROM VERIFIER
def route_from_verifier(state: ArticleState):
    if state["approved"]:
        return "image"
    return state.get("route", "creator")

graph.add_conditional_edges("verifier", route_from_verifier)

graph.add_edge("image", "__end__")

app = graph.compile()
png_bytes = app.get_graph().draw_mermaid_png()
with open("agent_flow.png", "wb") as f:
    f.write(png_bytes)
    
print("✅ Graph saved as agent_flow.png")