from langchain_core.messages import HumanMessage

from src.chatbot.chain import create_chatbot


def main():

    print("\n================================")
    print("       AI CHATBOT")
    print("================================")
    print("Type 'exit' to close the chatbot.\n")

    chatbot = create_chatbot()

    # Identify this conversation
    thread_id = "user_1"

    while True:

        question = input("You: ").strip()

        if question.lower() == "exit":
            print("Chatbot: Goodbye!")
            break

        if not question:
            print("Chatbot: Please enter a question.")
            continue

        try:

            response = chatbot.invoke(
                {
                    "messages": [
                        HumanMessage(content=question)
                    ]
                },
                config={
                    "configurable": {
                        "thread_id": thread_id
                    }
                }
            )

            answer = response["messages"][-1].content

            print("\nChatbot:", answer, "\n")

        except Exception as error:

            print("\nError: Could not generate a response.")
            print("Details:", error, "\n")


if __name__ == "__main__":
    main()