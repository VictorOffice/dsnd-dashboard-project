# ============================================================
# team.py
# ------------------------------------------------------------
# Defines the Team class, a subclass of QueryBase.
# This class provides SQL queries for retrieving team data,
# including team names, individual team info, and event data
# used for the machine learning model.
# ============================================================

# Import the QueryBase class
from .query_base import QueryBase

# Optional: import the QueryMixin (already included in QueryBase)
from .sql_execution import QueryMixin  # Optional, for clarity


class Team(QueryBase):
    """
    Represents a team entity in the database.
    Inherits all query and connection logic from QueryBase.
    """

    # Class-level identifier used in dynamic SQL generation
    name = "team"

    # --------------------------------------------------------
    # Retrieve all team names and IDs
    # --------------------------------------------------------
    def names(self):
        """
        Returns a list of all teams with their corresponding IDs.
        The SQL query selects team_name and team_id from the 'team' table.
        """
        sql = """
            SELECT
                team_name,
                team_id
            FROM team
            ORDER BY team_name
        """
        # Execute query and return result
        return self.query(sql)

    # --------------------------------------------------------
    # Retrieve a single team's name based on its ID
    # --------------------------------------------------------
    def username(self, id: int):
        """
        Returns the name of a specific team given its team_id.
        """
        sql = f"""
            SELECT team_name
            FROM team
            WHERE team_id = {id}
        """
        return self.query(sql)

    # --------------------------------------------------------
    # Retrieve team-level aggregated event data
    # --------------------------------------------------------
    def model_data(self, id: int):
        """
        Returns a pandas DataFrame with the total number of
        positive and negative events for all employees belonging
        to a specific team. This data is used by the ML model
        to predict recruitment risk at the team level.
        """
        sql = f"""
            SELECT positive_events, negative_events FROM (
                SELECT employee_id,
                       SUM(positive_events) AS positive_events,
                       SUM(negative_events) AS negative_events
                FROM {self.name}
                JOIN employee_events
                    USING({self.name}_id)
                WHERE {self.name}.{self.name}_id = {id}
                GROUP BY employee_id
            )
        """
        return self.pandas_query(sql)
