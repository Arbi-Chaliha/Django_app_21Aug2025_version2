import teradatasql

class TeradataDatabase:
    """
    A class to interact with a Teradata database.

    Attributes:
        host (str): Database server host.
        user (str): Database username.
        password (str): Database password.
        database (str): Default database to use.
    """

    def __init__(self, host: str, user: str, password: str, database: str):
        """
        Initializes the TeradataDatabase with connection parameters.

        Args:
            host (str): Database server host.
            user (str): Database username.
            password (str): Database password.
            database (str): Default database to use.
        """
        self.host = host
        self.user = user
        self.password = password
        self.database = database

    def _connect(self):
        """
        Establishes a connection to the Teradata database.

        Returns:
            teradatasql.Connection: A connection object.
        """
        return teradatasql.connect(
            host=self.host,
            user=self.user,
            password=self.password,
            database=self.database
        )

    def fetch_views(self):
        """
        Fetches the list of available views in the specified database.

        Returns:
            list[dict]: A list of dictionaries containing view names.
        """
        
        query = """
        SELECT TableName AS ViewName
        FROM DBC.TablesV
        WHERE TableKind = 'V'
        AND DatabaseName = 'PRD_RP_WEBPORT_PRODUCT_VIEW'
        ORDER BY TableName;
        """
        try:
            with self._connect() as connection, connection.cursor() as cursor:
                cursor.execute(query)
                rows = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]
                return [dict(zip(columns, row)) for row in rows]

        except Exception as e:
            return {"error": str(e)}

    def fetch_view_data(self, view_name: str, limit: int = 10000):
        """
        Fetches data from a specific view in the database.

        Args:
            view_name (str): The name of the view to query.
            limit (int, optional): The number of rows to fetch. Default is 10,000.

        Returns:
            list[dict]: A list of dictionaries representing the rows of the view.
        """
        fully_qualified_view_name = f"{self.database}.{view_name}"
        if ' ' in view_name:
            fully_qualified_view_name = f'{self.database}."{view_name}"'

        query = f"SELECT TOP {limit} * FROM {fully_qualified_view_name}"

        try:
            with self._connect() as connection, connection.cursor() as cursor:
                cursor.execute(query)
                rows = cursor.fetchall()
                columns = [desc[0] for desc in cursor.description]
                return [dict(zip(columns, row)) for row in rows]

        except Exception as e:
            return {"error": str(e)}
