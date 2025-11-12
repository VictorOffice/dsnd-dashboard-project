# ============================================================
# employee.py
# ------------------------------------------------------------
# Defines the Employee class, a subclass of QueryBase.
# This class contains SQL query methods used to retrieve
# employee names, usernames, and model data for the dashboard.
# ============================================================

from .query_base import QueryBase


class Employee(QueryBase):
    # A simple class attribute used to identify the entity name
    name = "employee"

    # --------------------------------------------------------
    # Retrieve the full names and IDs of all employees
    # --------------------------------------------------------
    def names(self):
        # SQL query: concatenate first and last names,
        # returning a list of employee full names and their IDs.
        sql = """
            SELECT
                first_name || ' ' || last_name AS full_name,
                employee_id
            FROM employee
            ORDER BY last_name, first_name
        """
        # Execute the query and return the result
        return self.query(sql)

    # --------------------------------------------------------
    # Retrieve a specific employee's username (full name)
    # --------------------------------------------------------
    def username(self, id: int):
        # SQL query to get a single employee’s full name
        # based on their employee_id.
        sql = f"""
            SELECT
                first_name || ' ' || last_name AS full_name
            FROM employee
            WHERE employee_id = {id}
        """
        # Return query results
        return self.query(sql)

    # --------------------------------------------------------
    # Aggregate model input data for a specific employee
    # --------------------------------------------------------
    def model_data(self, id: int):
        # SQL query: join employee table with employee_events
        # to calculate the total positive and negative events
        # per employee. This dataset feeds the ML model.
        sql = f"""
            SELECT SUM(positive_events) AS positive_events,
                   SUM(negative_events) AS negative_events
            FROM {self.name}
            JOIN employee_events
                USING({self.name}_id)
            WHERE {self.name}.{self.name}_id = {id}
        """
        # Use pandas_query() to return a DataFrame suitable
        # for model input or further analysis
        return self.pandas_query(sql)
