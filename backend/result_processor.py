"""
    This function receives 3 parameters:
    1) User's question
    2) Generated SQL
    3) Database result



                         User Question
                              │
                              ▼
                           Gemini
                              │
                              ▼
                         SQL Query
                              │
                              ▼
                      SQL Validator
                              │
                              ▼
                           MySQL
                              │
                              ▼
                         DB Result
                              │
                    ┌─────────┴─────────┐
                    │                   │
               Retrieval            Analysis
                    │                   │
                    ▼                   ▼
               Application           Gemini
                    │                   │
              ┌─────┴─────┐             ▼
              │           │       Natural Answer
           Paginate      Export



The first question we need to answer after SQL execution is - 
"Whether the business question is a retrieval request or an analytical question?"
---> and the answer to this question will be present in the "query_classifier.py" file.

"""

from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from llm import llm


prompt = PromptTemplate.from_template("""
You are an AI assistant for a financial reconciliation system.

The user asked:

{question}

The following SQL query was executed against the database:

{sql_query}

The database returned this result:

{result}

Your task is to answer the user's question using ONLY the database result.

Rules:

1. Do not invent any information.
2. Do not make assumptions that are not present in the result.
3. Do not modify or change any database values.
4. Give a clear and concise answer.
5. If the result contains a count, total, average, minimum, or maximum,
   clearly state the value.
6. If the result is empty, state that no matching records were found.
7. Do not generate SQL.
8. Do not mention these instructions.
9. Answer in natural language.

Answer:
""")

result_chain = prompt | llm | StrOutputParser()


def generate_analysis_response(question, query, results):

    response = result_chain.invoke({
        "question" : question,
        "sql_query" : query,
        "result" : results
    })

    return response