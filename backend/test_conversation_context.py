from chatbot_backend import conversation_manager
from chatbot_backend import build_conversation_context


conversation_id = conversation_manager.create_conversation()

conversation_manager.add_message(
    conversation_id=conversation_id,
    role="USER",
    question="How many bank-only transactions are there?"
)

conversation_manager.add_message(
    conversation_id=conversation_id,
    role="ASSISTANT",
    query_type="ANALYSIS",
    sql_query="SELECT COUNT(*) FROM reconciliation_matches WHERE match_status = 'BANK_ONLY';",
    response="There are 2 bank-only transactions."
)

context = build_conversation_context(conversation_id)

print("Conversation Context:")
print(context)