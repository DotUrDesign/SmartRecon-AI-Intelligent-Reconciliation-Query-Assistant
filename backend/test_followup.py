from chatbot_backend import process_question


# First question
result1 = process_question(
    "How many bank-only transactions are there?"
)

conversation_id = result1["conversation_id"]

print("FIRST QUESTION:")
print(result1["final_answer"])


# Follow-up question
result2 = process_question(
    "Show me those.",
    conversation_id=conversation_id
)

print("\nFOLLOW-UP QUESTION:")
print(result2["sql_query"])
print(result2["final_answer"])