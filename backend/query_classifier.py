"""
    In this file, we are going to find whether the business question
    is a "data retrieval" question or "analytical" question

    Classify the user's question as either:

    RETRIEVAL
    - User wants to see/list/export actual records.

    ANALYSIS
    - User wants a count, sum, average, comparison,
    trend, percentage, summary, etc.

    Return ONLY:
    RETRIEVAL
    or
    ANALYSIS


"""



from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser 
from llm import llm


prompt = PromptTemplate.from_template("""
You are a query classification system for a financial reconciliation database.

Classify the user's question into exactly ONE of the following categories:

RETRIEVAL:
The user wants to see, list, display, or retrieve actual database records.
Examples:
- Show me all bank-only transactions.
- List all amount mismatches.
- Show me transactions for Alpha Securities.
- Give me the bank transactions for August.

ANALYSIS:
The user wants a calculation, aggregation, comparison, ranking, summary, trend,
percentage, count, total, average, minimum, maximum, or other analytical insight.
Examples:
- How many bank-only transactions are there?
- What is the total mismatch amount?
- Which client has the highest number of mismatches?
- What percentage of transactions were matched?
- What is the average transaction amount?

Rules:
1. Return ONLY one word.
2. The answer must be exactly either RETRIEVAL or ANALYSIS.
3. Do not provide an explanation.
4. Do not generate SQL.

User question:
{question}

Classification:
""")

classification_chain = prompt | llm | StrOutputParser()


def classify_query(question):
    results = classification_chain.invoke({
        "question" : question
    })

    results = results.strip().upper()

    if results not in ["RETRIEVAL","ANALYSIS"]:
        raise ValueError(
            f"Invalid query classification returned by Gemini: {results}"
        )

    return results