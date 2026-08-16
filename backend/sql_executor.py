from sqlalchemy import text

def execute_sql(db, sql_query):
    try:

        with db._engine.begin() as connection:

            result = connection.execute(text(sql_query))

            columns = result.keys()

            rows = [
                dict(zip(columns, row))
                for row in result.fetchall()
            ]

            return rows
        
    except Exception as e:
        return f"SQL execution failed: {str(e)}"