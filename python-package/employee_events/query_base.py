# ============================================================
# query_base.py
# ------------------------------------------------------------
# Defines the QueryBase class, a shared base class for entities
# like Employee and Team. It inherits from QueryMixin to handle
# SQL connection and execution logic.
#
# The purpose of this class is to provide reusable SQL query
# methods that retrieve performance events, notes, and model
# input data for any entity type.
# ============================================================

import pandas as pd
from .sql_execution import QueryMixin  # Provides DB connection and query methods


class QueryBase(QueryMixin):
    # Class-level attribute used to dynamically inject table names
    name: str = ""

    # --------------------------------------------------------
    # Retrieve daily event counts for an entity (Employee/Team)
    # --------------------------------------------------------
    def event_counts(self, id: int) -> pd.DataFrame:
        """
        Returns a DataFrame containing the number of positive and
        negative performance events grouped by date for a specific
        entity (employee or team).
        """
        id_col = f"{self.name}_id"

        # SQL query that joins the entity table with employee_events
        # and aggregates event counts by date.
        sql = f"""
            SELECT ee.event_date,
                   SUM(ee.positive_events) AS positive_events,
                   SUM(ee.negative_events) AS negative_events
            FROM employee_events AS ee
            JOIN {self.name} AS t
              ON ee.{id_col} = t.{id_col}
            WHERE t.{id_col} = {id}
            GROUP BY ee.event_date
            ORDER BY ee.event_date
        """
        # Execute query and return a pandas DataFrame
        return self.pandas_query(sql)

    # --------------------------------------------------------
    # Aggregate total positive and negative events per entity
    # --------------------------------------------------------
    def model_data(self, id: int) -> pd.DataFrame:
        """
        Returns total counts of positive and negative events for
        a given entity. This data serves as model input for the
        recruitment risk prediction visualization.
        """
        sql = f"""
            SELECT SUM(positive_events) AS positive_events,
                   SUM(negative_events) AS negative_events
            FROM {self.name}
            JOIN employee_events USING({self.name}_id)
            WHERE {self.name}.{self.name}_id = {id}
        """
        return self.pandas_query(sql)

    # --------------------------------------------------------
    # Retrieve all notes associated with a specific entity
    # --------------------------------------------------------
    def notes(self, id: int) -> pd.DataFrame:
        """
        Returns all notes for the given entity (employee/team)
        sorted by date. Used to populate the Notes table component
        in the dashboard.
        """
        id_col = f"{self.name}_id"

        # Simple SQL query selecting note text and date
        sql = f"""
            SELECT note_date, note
            FROM notes
            WHERE {id_col} = {id}
            ORDER BY note_date
        """
        return self.pandas_query(sql)

