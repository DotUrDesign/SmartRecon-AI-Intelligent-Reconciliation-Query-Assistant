from chatbot_backend import db
from conversation.conversation_manager import ConversationManager


manager = ConversationManager(db._engine)

# 1. Create conversation
conversation_id = manager.create_conversation()
print("Conversation ID:", conversation_id)


# 2. Add user message
manager.add_message(
    conversation_id=conversation_id,
    role="USER",
    question="How many bank-only transactions are there?"
)


# 3. Add assistant message
manager.add_message(
    conversation_id=conversation_id,
    role="ASSISTANT",
    query_type="ANALYSIS",
    sql_query="""
    SELECT COUNT(*)
    FROM reconciliation_matches
    WHERE match_status = 'BANK_ONLY';
    """,
    response="There are 2 bank-only transactions."
)


# 4. Retrieve messages
messages = manager.get_recent_messages(conversation_id)

print("\nConversation Messages:")

for message in messages:
    print(message)


# 5. Clear conversation
manager.clear_conversation(conversation_id)

print("\nAfter clearing:")
print(manager.get_recent_messages(conversation_id))