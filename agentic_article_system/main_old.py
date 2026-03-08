from graph import app

topic = input("Enter topic: ")

app.invoke({
    "topic": topic,
    "plan": {},
    "draft": "",
    "notes": "",
    "approved": False,
    "version": 1
})

print("✅ Article created using Researcher → Creator → Verifier pipeline")
