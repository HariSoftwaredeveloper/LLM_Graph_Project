
def chat_interface():
    while True:
        user_input = input("Ask a question (type 'exit' to quit): ")
        if user_input.lower() == 'exit':
            break

        # Translate the user's question into a graph query or LLM query
        if "billing" in user_input:
            response = query_llm(f"Analyze billing documents related to {user_input}")
            print("LLM Response:", response)
        else:
            print("Sorry, I can only answer questions related to the dataset.")

# Run the chat interface
chat_interface()
