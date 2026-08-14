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


# Sql prompt generation 
prompt = PromptTemplate.from_template("""
You are an expert MySQL SQL developer working with
a financial reconciliation database.

Your task is to convert the user's natural language
question into a valid MySQL SQL query.

Database schema:

{schema}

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
        RunnablePassthrough.assign(schema = lambda _:get_schema(db))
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


