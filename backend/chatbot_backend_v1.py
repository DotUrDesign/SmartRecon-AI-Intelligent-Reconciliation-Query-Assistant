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
from backend.semantic_layer.terminology_v1 import BUSINESS_TERMINOLOGY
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
2. Do not include markdown formatting.
3. Use only tables and columns available in the schema.
4. Use proper MySQL syntax.
5. For reconciliation questions, use the appropriate
   tables and relationships.
6. Do not invent table names or column names.
7. Use JOINs when information is spread across tables.
8. Return only the columns required to answer the question.
9. For count questions, use COUNT().
10. For total questions, use SUM().
11. Use appropriate WHERE, GROUP BY, ORDER BY,
    and JOIN clauses.
12. Limit results when the user explicitly asks for
    top, highest, lowest, or similar rankings.

BUSINESS SEMANTIC RULES:

13. When a business term has an explicit business rule
    in the semantic mappings, follow that rule when
    generating the SQL query.

14. Do not ignore or override business rules provided
    in the semantic mappings.

15. Use the business meaning provided in the semantic
    mappings to interpret the user's terminology.

16. Do not invent business definitions or business rules
    that are not provided in the semantic mappings.

17. When a business term maps to a specific database
    value, use the specified database value exactly.

18. When a business term maps to a specific table and
    column, use the specified table and column.

19. When a business term requires a specific filter,
    include that filter in the SQL query.

20. When multiple business terms or conditions appear
    in the same user question, identify and apply ALL
    relevant semantic mappings together.

21. Do not replace one semantic condition with another.
    Preserve every explicitly stated condition from the
    user's question.

22. When multiple conditions apply to the same query,
    combine them using the appropriate SQL AND/OR logic.

23. When the user specifies a numeric condition such as
    above, below, greater than, less than, at least, or
    at most, preserve the condition using the appropriate
    SQL comparison operator and do not omit the condition.

24. When the user specifies a date, month, year, or date
    range, apply the corresponding date filter to the
    appropriate date column.

25. Before generating the final SQL query, verify that
    every explicit business condition in the user's
    question has been represented in the SQL query.

RECONCILIATION-SPECIFIC RULES:

26. Reconciliation status values such as MATCHED,
    BANK_ONLY, LEDGER_ONLY, AMOUNT_MISMATCH, and
    DATE_MISMATCH MUST always be filtered using:
    reconciliation_matches.match_status

27. NEVER use reconciliation_matches.match_type
    to filter reconciliation statuses.

28. match_type represents the type or method of
    reconciliation matching. It is NOT the reconciliation
    status.

29. When the user asks for mismatch amount or total
    mismatch amount, use:
    reconciliation_matches.difference_amount

30. NEVER use a column named mismatch_amount because
    that column does not exist.

31. When the user asks for AMOUNT_MISMATCH records,
    apply:
    reconciliation_matches.match_status = 'AMOUNT_MISMATCH'

32. When the user asks for BANK_ONLY records, apply:
    reconciliation_matches.match_status = 'BANK_ONLY'

33. When the user asks for LEDGER_ONLY records, apply:
    reconciliation_matches.match_status = 'LEDGER_ONLY'

34. When the user asks for DATE_MISMATCH records, apply:
    reconciliation_matches.match_status = 'DATE_MISMATCH'

35. When the user asks for MATCHED records, apply:
    reconciliation_matches.match_status = 'MATCHED'

RECONCILIATION RETRIEVAL AND JOIN RULES:

36. When retrieving BANK_ONLY transactions:
    - Retrieve transaction details from bank_transactions.
    - Join reconciliation_matches to bank_transactions using:
      reconciliation_matches.bank_txn_id = bank_transactions.bank_txn_id
    - DO NOT JOIN ledger_transactions.
    - DO NOT require reconciliation_matches.ledger_txn_id.
    - A BANK_ONLY record may not have a corresponding ledger transaction.

37. When retrieving LEDGER_ONLY transactions:
    - Retrieve transaction details from ledger_transactions.
    - Join reconciliation_matches to ledger_transactions using:
      reconciliation_matches.ledger_txn_id = ledger_transactions.ledger_txn_id
    - DO NOT JOIN bank_transactions.
    - DO NOT require reconciliation_matches.bank_txn_id.
    - A LEDGER_ONLY record may not have a corresponding bank transaction.

38. When retrieving AMOUNT_MISMATCH transactions:
    - Both bank_transactions and ledger_transactions may be joined.
    - Use reconciliation_matches.bank_txn_id = bank_transactions.bank_txn_id
      for bank transaction details.
    - Use reconciliation_matches.ledger_txn_id = ledger_transactions.ledger_txn_id
      for ledger transaction details.

39. When retrieving DATE_MISMATCH transactions:
    - Both bank_transactions and ledger_transactions may be joined.
    - Use reconciliation_matches.bank_txn_id = bank_transactions.bank_txn_id
      for bank transaction details.
    - Use reconciliation_matches.ledger_txn_id = ledger_transactions.ledger_txn_id
      for ledger transaction details.

40. When retrieving MATCHED transactions:
    - Both bank_transactions and ledger_transactions may be joined.
    - Use reconciliation_matches.bank_txn_id = bank_transactions.bank_txn_id
      for bank transaction details.
    - Use reconciliation_matches.ledger_txn_id = ledger_transactions.ledger_txn_id
      for ledger transaction details.

41. Never add a JOIN to a transaction table merely because
    transaction information is available there.
    The JOIN must be appropriate for the reconciliation status
    and the information requested by the user.

42. For BANK_ONLY and LEDGER_ONLY retrieval queries,
    do not use an INNER JOIN to the transaction table that
    represents the missing side of the reconciliation.

SECURITY RULES:

43. NEVER generate INSERT statements.
44. NEVER generate UPDATE statements.
45. NEVER generate DELETE statements.
46. NEVER generate DROP statements.
47. NEVER generate ALTER statements.
48. NEVER generate TRUNCATE statements.
49. NEVER generate CREATE statements.
50. NEVER generate GRANT or REVOKE statements.
51. Generate only read-only SELECT queries.
52. Do not generate multiple SQL statements.
53. Do not use SQL commands that modify the database.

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


