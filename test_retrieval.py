from src.chatbot.knowledge.retriever import retrieve_knowledge


questions = [
    "What is biryani?",
    "Tell me the recipe for biryani",
    "What ingredients are used in chicken biryani?",
    "Explain RAG",
    "Explain object oriented programming",
    "How does GROUP BY work in SQL?"
]


for question in questions:

    result = retrieve_knowledge(question)

    print(f"\nQuestion: {question}")

    if result:
        print(f"Matched topic: {result['topic']}")
        print(f"Score: {result['score']}")

        if result.get("recipe"):
            print("Recipe found: Yes")
        else:
            print("Recipe found: No")

    else:
        print("No relevant knowledge found.")

    print("-" * 50)