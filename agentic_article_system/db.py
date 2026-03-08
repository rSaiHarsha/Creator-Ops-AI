


from pymongo import MongoClient
import os
from dotenv import load_dotenv

load_dotenv()

client = MongoClient(os.getenv("MONGO_URI"))
db = client["article_system"]

drafts = db["Draft_Collection"]
articles = db["Article_Collection"]

def save_draft(topic, content, notes, version):
    drafts.insert_one({
        "topic": topic,
        "content": content,
        "notes": notes,
        "version": version,
        "approved": False
    })

def save_review(topic, notes, version):
    drafts.update_one(
        {"topic": topic, "version": version},
        {"$set": {"notes": notes}}
    )

def save_final_article(topic, content, images):
    articles.insert_one({
        "topic": topic,
        "content": content,
        "images": images
    })
