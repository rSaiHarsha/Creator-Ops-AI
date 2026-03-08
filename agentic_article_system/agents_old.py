import google.generativeai as genai
import os
from rag import retrieve_context
from dotenv import load_dotenv
import json
load_dotenv()
#agents
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = genai.GenerativeModel("gemini-2.5-flash")




# ------------------ RESEARCHER (PLANNER) AGENT ------------------
def researcher_agent(topic: str):
    context = retrieve_context(topic)

    prompt = f"""
You are a research and planning agent.

For the topic: "{topic}"

Using this context:
{context}

Return a JSON object with:
- outline: list of section titles
- key_points: list of important facts
- image_queries: list of image search queries (one per section)

Respond with ONLY valid JSON. No markdown. No explanation.

Format:
{{
  "outline": ["Intro", "Applications", "Challenges"],
  "key_points": ["Fact 1", "Fact 2"],
  "image_queries": ["AI healthcare", "medical AI"]
}}
"""

    response = model.generate_content(prompt)
    text = response.text.strip()

    # Extract JSON safely
    start = text.find("{")
    end = text.rfind("}") + 1

    if start == -1 or end == -1:
        raise ValueError("No JSON found in researcher output")

    json_text = text[start:end]

    return json.loads(json_text)


# ------------------ CREATOR (WRITER) AGENT ------------------
def creator_agent(topic: str, plan: dict, feedback: str = ""):
    outline = plan.get("outline", [])
    key_points = plan.get("key_points", [])

    prompt = f"""
Write a well-structured markdown article on: {topic}

Use this outline:
{outline}

Incorporate these key points:
{key_points}

Rules:
- Use markdown headings (#, ##, ###)
- Clear paragraphs
- Factual tone
- No emojis
- No markdown code fences

Apply these improvement notes if present:
{feedback}
"""

    response = model.generate_content(prompt)
    return response.text.strip()


def verifier_agent(draft: str):
    prompt = f"""
Review the article.

If it is good, reply ONLY:
APPROVED

If it needs rewriting only, reply:
CREATOR: <notes>

If it needs more research / missing facts, reply:
RESEARCHER: <notes>

Article:
{draft}
"""
    response = model.generate_content(prompt)
    return response.text.strip()



# # ------------------ VERIFIER AGENT ------------------
# def verifier_agent(draft: str):
#     prompt = f"""
# Review the following markdown article.

# Check:
# - Structure
# - Clarity
# - Completeness
# - Factual tone

# If acceptable reply ONLY:
# APPROVED

# Otherwise give improvement notes.

# Article:
# {draft}
# """

#     response = model.generate_content(prompt)
#     return response.text.strip()