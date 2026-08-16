import sqlglot
import ast
from sql_executor import execute_sql

DEFAULT_PAGE_SIZE = 50
MAX_PAGE_SIZE = 500

def get_total_count(db, sql_query):
    # Returns the total number of records produced by the validated SQL query.

    try:

        parsed = sqlglot.parse_one(
            sql_query,
            read="mysql"
        )

        count_query = (
            "select count(*) as total_count " + 
            f"from ({parsed.sql(dialect='mysql')}) as result_set"
        )

        result = execute_sql(db, count_query)

        # in case of any error comes in the form of string
        if isinstance(result, str):
            raise RuntimeError(result)

        if not result:
            return 0

        # this block of code is no longer needed as inthe execute_sql method itself, we are converting the result set into
        # python dictionary.
        # if isinstance(result, str):
        #     result = ast.literal_eval(result)

        return int(result[0]["total_count"])

    except Exception as e:
        raise RuntimeError(
            f"Failed to get total record count: {str(e)}"
        )



def get_page(db, sql_query, page_number=1, page_size=DEFAULT_PAGE_SIZE):
    # Returns one page of retrieval results.    
    # page_number starts from 1.

    # Initial checks 
    if page_number < 1:
        raise ValueError("Page number must be greater than or equal to 1.")

    if page_size < 1 or page_size > MAX_PAGE_SIZE:
        raise ValueError(f"Page Size should be between 1 and {MAX_PAGE_SIZE}")


    # Actual logic 
    try:

        parsed = sqlglot.parse_one(
            sql_query,
            read = "mysql"
        )

        parsed.set("limit", None)   # this will remove "LIMIT" and "limit" from the sql
        parsed.set("offset", None)  # this will remove "OFFSET" and "offset" from the sql

        limit = page_size
        offset = (page_number - 1) * page_size

        paginated_query = (
            f"select * from ({parsed.sql(dialect='mysql')}) as result_set " +
            f"limit {limit} offset {offset}"
        )

        results = execute_sql(db, paginated_query)

        # this block of code is no longer needed as inthe execute_sql method itself, we are converting the result set into
        # python dictionary.
        # if isinstance(results, str):
        #     results = ast.literal_eval(results)

        total_count = get_total_count(db, sql_query)

        total_pages = (total_count + page_size - 1) // page_size if total_count > 0 else 0

        return {
            "results": results,
            "page_number": page_number,
            "page_size": page_size,
            "total_count": total_count,
            "total_pages": total_pages,
            "has_next": page_number < total_pages,
            "has_previous": page_number > 1
        }


    except Exception as e:
        raise RuntimeError(
            f"Failed to retrieve page: {str(e)}"
        )