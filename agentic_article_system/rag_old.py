import re
from rag.retriever import retrieve_expert, get_docs_from_collection

LATEST_VERSION = "21"

FOUNDATION_KEYWORDS = [
    "polymorphism", "inheritance", "encapsulation", "abstraction",
    "oop", "jdbc", "reflection", "socket", "network",
    "thread", "synchronization", "lock", "thread safety",
    "design pattern", "mvc", "dao"
]

def extract_version(topic: str):
    match = re.search(r"java\s*(\d+)", topic.lower())
    if match:
        return match.group(1)
    return None


def is_foundation_question(topic: str) -> bool:
    topic_lower = topic.lower()
    return any(keyword in topic_lower for keyword in FOUNDATION_KEYWORDS)


def retrieve_context(topic: str):
    """
    Main RAG entry point used by researcher_agent
    """
    version = extract_version(topic)

    # 🏛️ FOUNDATION QUESTION
    if is_foundation_question(topic):
        docs = get_docs_from_collection(
            "java_foundation",
            topic,
            k=6
        )
        return "\n\n".join([d.page_content for d in docs])

    # 🧬 VERSION FEATURE QUESTION
    if version is None:
        version = LATEST_VERSION

    collection = f"java_java_{version}_features"

    docs = get_docs_from_collection(
        collection,
        topic,
        k=6
    )

    return "\n\n".join([d.page_content for d in docs])
