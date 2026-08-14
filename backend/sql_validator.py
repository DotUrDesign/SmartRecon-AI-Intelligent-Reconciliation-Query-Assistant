"""
    Use of sqlglot ?
    The response which is being provided by the LLM model is being treated as a string by Python. 
    So, its difficult to analyze whether a query is a SELECT statement or not. 
    On the flip side, if we use "sqlglot" - It is able to parse the SQL query and analyze the SQL 
    and understand its structure. 

    --------------------------------------------------------------------------------

    In case of LLM Model throws invalid sql query like:
    SELECTTT *
    FROM bank_transactions
    In this case, sqlglot would have trouble parsing that, 
    so that's the reason why we are using a try-except block.

    --------------------------------------------------------------------------------

    

"""

import sqlglot 
from sqlglot import exp 

def validate_sql(sql_query):
    try:
        statements = sqlglot.parse(sql_query, read="mysql")  ## this is where sqlglot analyzes the query and we are specifying that the database is "mysql"

        ## len(statements) provides the no of SQL statements
        if(len(statements) != 1):
            return False, "Multiple SQL statements are not allowed."

        statement = statements[0]

        # Only SELECT queries are allowed
        if not isinstance(statement, exp.Select):
            return False, "Only SELECT queries are allowed."

        return True, "SQL Query is valid and read-only."

    except Exception as e:
        return False, f"Invalid SQL Query: {str(e)}"