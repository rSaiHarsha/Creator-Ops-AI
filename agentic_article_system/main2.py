from flask import Flask, request, jsonify
from graph import app
from agents import editor_agent

flask_app = Flask(__name__)

# -----------------------------
# Generate single article
# -----------------------------
@flask_app.route("/generate-article", methods=["POST"])
def generate_article():

    data = request.json
    topic = data.get("topic")

    if not topic:
        return jsonify({"error": "Topic is required"}), 400

    try:
        app.invoke({
            "topic": topic,
            "plan": {},
            "draft": "",
            "notes": "",
            "approved": False,
            "version": 1,
            "revision_count": 0
        })

        return jsonify({
            "status": "success",
            "message": f"Article generated for '{topic}'"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -----------------------------
# Concept → multiple topics
# -----------------------------
@flask_app.route("/generate-concept", methods=["POST"])
def generate_concept():

    data = request.json
    concept = data.get("concept")

    if not concept:
        return jsonify({"error": "Concept required"}), 400

    try:
        plan = editor_agent(concept)
        topics = plan["topics"]

        return jsonify({
            "status": "success",
            "topics": topics
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -----------------------------
# Generate from selected topic
# -----------------------------
@flask_app.route("/generate-topic", methods=["POST"])
def generate_topic():

    data = request.json
    topic = data.get("topic")

    try:
        app.invoke({
            "topic": topic,
            "plan": {},
            "draft": "",
            "notes": "",
            "approved": False,
            "version": 1,
            "revision_count": 0
        })

        return jsonify({
            "status": "success",
            "topic": topic
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    flask_app.run(port=5000, debug=True)