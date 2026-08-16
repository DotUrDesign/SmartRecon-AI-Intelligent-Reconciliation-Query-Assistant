import uuid
from sqlalchemy import text 

class ConversationManager:

    def __init__(self, db_engine):
        self.db_engine = db_engine


    # Create a conversation
    def create_conversation(self):
        # conversation_id
        # insert the values into conversation

        conversation_id = str(uuid.uuid4())

        query = text("""
            insert into conversations (conversation_id)
            values (:conversation_id)
        """)

        with self.db_engine.begin() as connection:
            connection.execute(
                query,
                {"conversation_id": conversation_id}
            )

        return conversation_id



    # Add the message 
    def add_message(
        self,
        conversation_id,
        role,
        question=None,
        query_type=None,
        sql_query=None,
        response=None
    ):

        query = text("""
            insert into conversation_messages (
                conversation_id,
                role,
                question,
                query_type,
                sql_query,
                response
            )
            values (
                :conversation_id,
                :role,
                :question,
                :query_type,
                :sql_query,
                :response
            )
        """)

        with self.db_engine.begin() as connection:
            connection.execute(
                query,
                {
                    "conversation_id": conversation_id,
                    "role": role,
                    "question": question,
                    "query_type": query_type,
                    "sql_query": sql_query,
                    "response": response
                }
            )


    # Get recent messages 
    def get_recent_messages(self, conversation_id, limit=10):
        query = text("""
            select 
                message_id,
                role,
                question,
                query_type,
                sql_query,
                response,
                created_at
            from conversation_messages
            where conversation_id = :conversation_id
            order by created_at desc
            limit :limit
        """)

        with self.db_engine.begin() as connection:
            result = connection.execute(
                query,
                {
                    "conversation_id": conversation_id,
                    "limit": limit
                }
            )

            messages = [dict(row._mapping) for row in result]

        # Return messages in chronological order 
        messages.reverse()

        return messages



    # clear the conversation
    def clear_conversation(self, conversation_id):
        delete_messages = text("""
            delete from conversation_messages
            where conversation_id = :conversation_id
        """)

        delete_conversation = text("""
            delete from conversations
            where conversation_id = :conversation_id
        """)

        with self.db_engine.begin() as connection:
            connection.execute(
                delete_messages,
                {"conversation_id": conversation_id}
            )

            connection.execute(
                delete_conversation,
                {"conversation_id": conversation_id}
            )