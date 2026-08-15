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


# Adding the build_semantic_context() method
# def build_semantic_context():
#     return """
# BUSINESS TERMINOLOGY AND SEMANTIC MAPPINGS:

# RECONCILIATION STATUS:

# - Matched:
#   reconciliation_matches.match_status = 'MATCHED'
#   Meaning: Bank and ledger transactions were successfully reconciled.

# - Bank-only:
#   reconciliation_matches.match_status = 'BANK_ONLY'
#   Meaning: Transaction exists on the bank side but does not have a matching ledger transaction.

# - Ledger-only:
#   reconciliation_matches.match_status = 'LEDGER_ONLY'
#   Meaning: Transaction exists on the ledger side but does not have a matching bank transaction.

# - Amount mismatch:
#   reconciliation_matches.match_status = 'AMOUNT_MISMATCH'
#   Meaning: Bank and ledger transactions are matched but their amounts are different.

# - Date mismatch:
#   reconciliation_matches.match_status = 'DATE_MISMATCH'
#   Meaning: Bank and ledger transactions are matched but their transaction dates are different.


# TRANSACTION TERMINOLOGY:

# - Bank transaction:
#   Table: bank_transactions

# - Ledger transaction:
#   Table: ledger_transactions

# - Credit:
#   bank_transactions.transaction_type = 'CREDIT'
#   ledger_transactions.debit_credit = 'CREDIT'

# - Debit:
#   bank_transactions.transaction_type = 'DEBIT'
#   ledger_transactions.debit_credit = 'DEBIT'

# - Transaction amount:
#   bank_transactions.amount
#   ledger_transactions.amount


# BUSINESS ENTITIES:

# - Client:
#   Table: clients
#   Key: client_id
#   Name: client_name

# - Bank account:
#   Table: bank_accounts
#   Key: account_id
#   Client relationship: bank_accounts.client_id = clients.client_id

# - Bank:
#   Table: bank_accounts
#   Column: bank_name

# - Branch:
#   Table: bank_accounts
#   Column: branch_name


# RECONCILIATION TERMS:

# - Mismatch amount:
#   reconciliation_matches.difference_amount

# - Matched amount:
#   reconciliation_matches.matched_amount

# - Reconciliation date:
#   reconciliation_matches.reconciliation_date

# - Match type:
#   reconciliation_matches.match_type


# CONFIGURATION TERMS:

# - Reconciliation type:
#   reconciliation_config.recon_type

# - Reconciliation frequency:
#   reconciliation_config.recon_frequency

# - Tolerance amount:
#   reconciliation_config.tolerance_amount
# """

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

SECURITY RULES:

13. NEVER generate INSERT statements.
14. NEVER generate UPDATE statements.
15. NEVER generate DELETE statements.
16. NEVER generate DROP statements.
17. NEVER generate ALTER statements.
18. NEVER generate TRUNCATE statements.
19. NEVER generate CREATE statements.
20. NEVER generate GRANT or REVOKE statements.
21. Generate only read-only SELECT queries.
22. Do not generate multiple SQL statements.
23. Do not use SQL commands that modify the database.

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
            semantic_context = lambda _:build_semantic_context()
        )
        | prompt
        | llm
        | StrOutputParser()
)


# Main application function

def process_question(question):

    # classification 
    query_type = classify_query(question)

    # Generate SQL
    sql_query = sql_chain.invoke({
        "question" : question
    })

    # Validate SQL query coming from LLM 
    is_valid, message = validate_sql(sql_query)

    # Reject invalid SQL
    if not is_valid: 
        return {
            "success": False,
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

        final_answer = None

    else:

        # Analysis questions are being handled normally

        results = execute_sql(db, sql_query)

        final_answer = generate_analysis_response(
                            question,
                            sql_query,
                            results
                        )

    # Returning everything to the application 
    return {
        "success": True,
        "question": question,
        "query_type": query_type,
        "sql_query": sql_query,
        "validation_status": True,
        "validation_message": message,
        "results": results if query_type == "RETRIEVAL" else None,
        "final_answer": final_answer
    }


