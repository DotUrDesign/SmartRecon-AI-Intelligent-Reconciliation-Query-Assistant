"""

    ACTUAL APPLICATION BACKEND

    This file will act as a bridge between the UI and the backend components. 


    ARCHITECTURE OF THE FRONTEND - 

    ┌──────────────┬──────────────────────────────┬─────────────────┐
    │              │                              │                 │
    │   SIDEBAR    │       CHAT HISTORY           │  QUERY DETAILS  │
    │              │                              │  SQL VALIDATION │
    │   Fixed      │       Scrollable             │  DATABASE       │
    │              │                              │                 │
    │              │                              │     Fixed       │
    │              │                              │                 │
    │              ├──────────────────────────────┤                 │
    │              │       CHAT INPUT             │                 │
    │              │       Fixed                  │                 │
    └──────────────┴──────────────────────────────┴─────────────────┘

    
    Previously Qwen received:
    QUESTION
    +
    DATABASE SCHEMA

    
    Now it receives:
    QUESTION
    +
    DATABASE SCHEMA
    +
    SMARTRECON BUSINESS TERMINOLOGY


"""


import os

from langchain_core.prompts import PromptTemplate 
from langchain_core.output_parsers import StrOutputParser 
from langchain_community.utilities.sql_database import SQLDatabase
from langchain_core.runnables import RunnablePassthrough
from dotenv import load_dotenv

from query_classifier import classify_query
from result_processor import generate_analysis_response
from sql_executor import execute_sql
from sql_validator import validate_sql
from retrieval_handler import get_page
from semantic_layer.terminology import BUSINESS_TERMINOLOGY
from conversation.conversation_manager import ConversationManager

from llm import llm


# Environment 
load_dotenv()

# Database Configuration 
host = os.getenv("DB_HOST")
port = os.getenv("DB_PORT")
username = os.getenv("DB_USERNAME")
password = os.getenv("DB_PASSWORD")
database_schema = os.getenv("DB_NAME")

mysql_uri = (
    f"mysql+pymysql://"
    f"{username}:{password}@{host}:{port}/{database_schema}"
)


# Database Connection 
db = SQLDatabase.from_uri(mysql_uri, sample_rows_in_table_info = 2)

# Conversation Manager
conversation_manager = ConversationManager(db._engine)


# Adding the build_semantic_context() method
def build_semantic_context():
    context = []

    for category, terms in BUSINESS_TERMINOLOGY.items():

        context.append(f"{category.upper()}:")

        # Handle categories where the value is directly a definition
        if all(isinstance(value,str) for value in terms.values()):
            for key,value in terms.items():
                context.append(f"- {key}: {value}")

            context.append("")
            continue

        # Handle normal categories
        # category -> term -> definition 
        for term, definition in terms.items():

            context.append(f"- {term}:")

            if isinstance(definition, dict):
                for key,value in definition.items():
                    context.append(f"    {key}: {value}")
            else:
                context.append(f"    meaning: {definition}")

            context.append("")

        context.append("")

    return "\n".join(context)



# Building the conversation context 
def build_conversation_context(conversation_id, limit=10):
    messages = conversation_manager.get_recent_messages(
        conversation_id, 
        limit
    )

    messages.sort(key=lambda message: message["message_id"])

    context = []

    for message in messages:

        if message['role'] == 'USER':
            context.append(
                f"User: {message['question']}"
            )

        elif message['role'] == 'ASSISTANT':
            context.append(
                f"Assistant: {message['response']}"
            )

    return "\n".join(context)



# Sql prompt generation 
prompt = PromptTemplate.from_template("""
You are an expert MySQL SQL developer working with
a financial reconciliation database.

Your task is to convert the user's natural language
question into a valid MySQL SQL query.

Database schema:

{schema}

Business terminology and semantic mappings:

{semantic_context}

Rules:

1. Generate ONLY the SQL query.
2. Do not include markdown formatting or explanations.
3. Use only tables and columns available in the schema.
4. Use proper MySQL syntax.
5. Do not invent table names, columns, database values,
   or business definitions.
6. Follow the business terminology and semantic mappings
   provided above.
7. When a business term has an explicit business rule,
   follow that rule exactly.
8. When a business term maps to a specific table,
   column, or database value, use that mapping.
9. Use JOINs only when required to answer the user's
   question or when required by the provided relationships.
10. Return only the columns required to answer the question.
11. For count questions, use COUNT().
12. For total or sum questions, use SUM().
13. Use appropriate WHERE, GROUP BY, ORDER BY,
    and JOIN clauses.
14. Limit results when the user explicitly asks for
    top, highest, lowest, or similar rankings.

MULTI-CONDITION RULES:

15. Identify ALL explicit conditions in the user's question
    before generating the SQL query.
16. Apply all relevant semantic mappings together.
17. Do not replace one semantic condition with another.
18. Preserve every explicitly stated condition from
    the user's question.
19. When multiple conditions apply, combine them using
    the appropriate SQL AND/OR logic.
20. When the user specifies a numeric condition such as
    above, below, greater than, less than, at least,
    or at most, preserve the condition using the
    appropriate SQL comparison operator.
21. When the user specifies a date, month, year,
    or date range, apply the corresponding date filter
    to the appropriate date column.
22. Before generating the final SQL query, verify that
    every explicit business condition from the user's
    question is represented in the SQL query.

TRANSACTION-SPECIFIC RULES:

23. When the user specifies DEBIT or CREDIT for a
    bank transaction, use:
    bank_transactions.transaction_type

24. When the user specifies DEBIT or CREDIT for a
    ledger transaction, use:
    ledger_transactions.debit_credit

25. NEVER use ledger_transactions.debit_credit for
    a bank transaction.

26. NEVER use bank_transactions.transaction_type for
    a ledger transaction.

27. When the user explicitly refers to a bank transaction,
    use bank_transactions for the transaction data.

28. When the user explicitly refers to a ledger transaction,
    use ledger_transactions for the transaction data.

RECONCILIATION RULE:

29. Reconciliation statuses, transaction types,
    transaction dates, amounts, and other business
    concepts must be interpreted according to the
    provided semantic mappings. Do not substitute one
    business concept for another.

30. When retrieving reconciliation records, follow the
    relationships and retrieval rules defined in the
    semantic mappings.

SECURITY RULES:

31. NEVER generate INSERT statements.
32. NEVER generate UPDATE statements.
33. NEVER generate DELETE statements.
34. NEVER generate DROP statements.
35. NEVER generate ALTER statements.
36. NEVER generate TRUNCATE statements.
37. NEVER generate CREATE statements.
38. NEVER generate GRANT or REVOKE statements.
39. Generate only read-only SELECT queries.
40. Do not generate multiple SQL statements.
41. Do not use SQL commands that modify the database.

Previous conversation:

{conversation_context}

User question:

{question}

SQL Query:
""")

# SQL Generation Chain 
def get_schema(db):
    return db.get_table_info()

sql_chain = (
        RunnablePassthrough.assign(
            schema = lambda _:get_schema(db),
            semantic_context = lambda _:build_semantic_context(),
            conversation_context = lambda x:build_conversation_context(x["conversation_id"])
        )
        | prompt
        | llm
        | StrOutputParser()
)


# Main application function

def process_question(question, conversation_id=None):

    # fetch the conversation_id
    if conversation_id is None:
        conversation_id = conversation_manager.create_conversation()

    print(f"\n[DEBUG] Conversation ID: {conversation_id}")
    print(f"[DEBUG] Question: {question}")

    # classification 
    query_type = classify_query(question)

    # save the conversation into the db - 1st time: saving the user question
    conversation_manager.add_message(
        conversation_id = conversation_id,
        role = "USER",
        question = question
    )

    # Generate SQL
    sql_query = sql_chain.invoke({
        "question" : question,
        "conversation_id": conversation_id
    })

    # Validate SQL query coming from LLM 
    is_valid, message = validate_sql(sql_query)

    # Reject invalid SQL
    if not is_valid: 
        return {
            "success": False,
            "conversation_id": conversation_id,
            "question": question,
            "query_type": query_type,
            "sql_query": sql_query,
            "validation_status": False,
            "validation_message": message,
            "results": None,
            "final_answer": None
        }
    

    # According to the SQL query type, the LLM will be answering the business team 
    # 1. Analytical questions - Results to natural language conversion
    # 2. Data Retrieval questions - Pagination/Export the complete data

    if query_type == "RETRIEVAL":
        # Retrieval questions are being handled by the retrieval_handler 
        # so that pagination can be handled

        results = get_page(db, sql_query, page_number=1,page_size=50)

        final_answer = (
            f"{results['total_count']} records found."
            if results['total_count'] > 0
            else "No records found."
        )

    else:

        # Analysis questions are being handled normally

        results = execute_sql(db, sql_query)

        final_answer = generate_analysis_response(
                            question,
                            sql_query,
                            results
                        )


    # save the conversation into the db - 2nd time: saving the AI response to the user's question
    conversation_manager.add_message(
        conversation_id=conversation_id,
        role="ASSISTANT",
        query_type=query_type,
        sql_query=sql_query,
        response=final_answer
    )

    # Returning everything to the application 
    return {
        "success": True,
        "conversation_id": conversation_id,
        "question": question,
        "query_type": query_type,
        "sql_query": sql_query,
        "validation_status": True,
        "validation_message": message,
        "results": results if query_type == "RETRIEVAL" else None,
        "final_answer": final_answer
    }


