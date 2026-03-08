from graph import app
from agents import editor_agent

user_input = input("Enter a topic or a concept: ").strip()

mode = input("Is this a (1) single topic or (2) broad concept? Enter 1 or 2: ").strip()

# ---------------- TOPIC MODE ----------------
if mode == "1":
    app.invoke({
        "topic": user_input,
        "plan": {},
        "draft": "",
        "notes": "",
        "approved": False,
        "version": 1,
        "revision_count": 0
    })

    print("✅ Article generated.")

# ---------------- CONCEPT MODE ----------------
elif mode == "2":
    plan = editor_agent(user_input)
    topics = plan["topics"]

    print("\n📚 Topics derived from concept:")
    for i, t in enumerate(topics, 1):
        print(f"{i}. {t}")

    for topic in topics:
        choice = input(f"\nGenerate article on '{topic}'? (y/n): ").strip().lower()

        if choice == "y":
            print(f"\n✍️ Generating article on: {topic}")
            app.invoke({
                "topic": topic,
                "plan": {},
                "draft": "",
                "notes": "",
                "approved": False,
                "version": 1,
                "revision_count": 0
            })
            print(f"✅ Done: {topic}")
        else:
            print(f"⏭️ Skipped: {topic}")

else:
    print("❌ Invalid choice.")
