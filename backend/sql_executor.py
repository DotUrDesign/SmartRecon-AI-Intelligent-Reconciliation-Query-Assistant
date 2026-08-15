def execute_sql(db, sql_query):
    try:
        results = db.run(sql_query, include_columns=True)

        if results == "":
            return []

        return results
    except Exception as e:
        return f"SQL execution failed: {str(e)}"