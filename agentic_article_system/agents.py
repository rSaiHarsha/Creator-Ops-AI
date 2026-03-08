# agents.py

import google.generativeai as genai
import os
import json
import time
from google.api_core.exceptions import ResourceExhausted
from rag.retriever import retrieve_expert  # Ensure this matches your retriever filename
from dotenv import load_dotenv

load_dotenv()

# --- Configuration ---
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Using gemini-2.5-flash-lite for speed and lower rate-limit impact
model = genai.GenerativeModel("gemini-2.5-flash-lite")

def safe_generate(prompt, retries=3, delay=60):
    """
    Calls Gemini safely with retry + delay logic.
    Using 60s delay to better align with 1-minute quota resets.
    """
    for attempt in range(retries):
        try:
            return model.generate_content(prompt)
        except ResourceExhausted:
            print(f"⚠️ Rate limit hit. Attempt {attempt+1}/{retries}. Sleeping {delay}s...")
            time.sleep(delay)
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            time.sleep(10)
            
    raise RuntimeError("❌ Gemini quota exhausted after all retries.")



def editor_agent(concept: str):
    """
    Breaks a broad concept (e.g. JDBC, Concurrency) into
    a list of article-sized topics.
    """
    prompt = f"""
You are a Java curriculum designer.

Concept: "{concept}"

Task:
Break this concept into a list of article topics
that together fully explain it.

Return ONLY JSON:
{{
  "topics": [
    "Topic 1",
    "Topic 2",
    "Topic 3"
  ]
}}
"""
    response = safe_generate(prompt)
    text = response.text.strip()

    start = text.find("{")
    end = text.rfind("}") + 1
    if start == -1 or end == -1:
        raise ValueError("Editor failed to return JSON")

    return json.loads(text[start:end])

# ------------------ RESEARCHER (PLANNER) AGENT ------------------
def researcher_agent(topic: str):
    """
    Retrieves context from the Java Foundation and Version collections
    and creates a structured JSON plan.
    """
    # Uses your new retriever to get Foundation + Feature context
    docs = retrieve_expert(topic, version="21", k=5)
    context = "\n\n".join([d.page_content for d in docs])

    prompt = f"""
You are a Java Technical Architect. Plan an article about: "{topic}"

Context from Oracle Documentation:
{context}

Task: Create a JSON plan.
Format:
{{
  "outline": ["Section 1", "Section 2"],
  "key_points": ["Fact A", "Fact B"],
  "image_queries": ["java feature diagram", "code structure"]
}}

Rules: Respond ONLY with valid JSON. No markdown fences.
"""

    response = safe_generate(prompt)
    text = response.text.strip()

    # Clean JSON output
    start = text.find("{")
    end = text.rfind("}") + 1
    if start == -1 or end == -1:
        raise ValueError("Researcher failed to generate valid JSON.")

    return json.loads(text[start:end])

# ------------------ CREATOR (WRITER) AGENT ------------------
def creator_agent(topic: str, plan: dict, feedback: str = ""):
    """
    Writes or rewrites the article. Uses feedback to avoid full re-generation
    if only minor changes are needed.
    """
    outline = plan.get("outline", [])
    key_points = plan.get("key_points", [])

    improvement_instruction = ""
    if feedback:
        improvement_instruction = f"CRITICAL FEEDBACK TO ADDRESS: {feedback}"

    prompt = f"""
Write a technical Java article on: {topic}

Outline: {outline}
Key Facts: {key_points}
{improvement_instruction}

Requirements:
- Markdown format (#, ##, ###)
- Factual, professional tone
- No emojis
- Do NOT use markdown code fences (```)
- Include code examples if mentioned in key points
"""

    response = safe_generate(prompt)
    return response.text.strip()

# ------------------ VERIFIER AGENT ------------------
def verifier_agent(draft: str):
    """
    Reviews the draft. To save tokens and rate limits, it only 
    analyzes the first 3000 characters if the article is long.
    """
    prompt = f"""
Review this Java article. 

If it is technically accurate and follows the tone, reply ONLY:
APPROVED

If it needs small fixes, reply:
CREATOR: <detailed notes>

If it lacks technical depth or missing Oracle-based facts, reply:
RESEARCHER: <detailed notes>

Article Snippet:
{draft[:3000]}
"""
    response = safe_generate(prompt)
    return response.text.strip()