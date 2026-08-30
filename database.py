"""
database.py
------------
Handles the MySQL database connection for the Student Management System.
Uses mysql-connector-python. Connection details are read from environment
variables when available, falling back to sensible local defaults.
"""

import os
import sys
import mysql.connector
from mysql.connector import Error


class Database:
    """Wraps a single MySQL connection and provides helper methods for
    executing queries safely with parameterized statements."""

    def __init__(self):
        self.connection = None
        self.cursor = None

    def connect(self):
        """Establish a connection to the MySQL server / database.
        Exits the program with a clear message if the connection fails,
        since nothing else in the app can function without a DB link."""
        try:
            self.connection = mysql.connector.connect(
                host=os.getenv("DB_HOST", "localhost"),
                user=os.getenv("DB_USER", "root"),
                password=os.getenv("DB_PASSWORD", ""),
                database=os.getenv("DB_NAME", "student_management_system"),
                autocommit=False,
            )
            # dictionary=True -> rows come back as dicts (column_name: value)
            # instead of plain tuples, which makes report formatting easier.
            self.cursor = self.connection.cursor(dictionary=True)
            return True
        except Error as e:
            print(f"\n[ERROR] Could not connect to MySQL database: {e}")
            print("Check that MySQL is running and your credentials/.env are correct.")
            print("See README.md for MySQL setup instructions.\n")
            sys.exit(1)

    def execute(self, query, params=None, commit=False):
        """Execute a single parameterized query.

        Args:
            query (str): SQL query with %s placeholders.
            params (tuple): values to bind to the placeholders.
            commit (bool): whether to commit (for INSERT/UPDATE/DELETE).

        Returns:
            The cursor after execution (caller can fetchone()/fetchall()).
        """
        try:
            self.cursor.execute(query, params or ())
            if commit:
                self.connection.commit()
            return self.cursor
        except Error as e:
            self.connection.rollback()
            raise e

    def fetchall(self, query, params=None):
        self.execute(query, params)
        return self.cursor.fetchall()

    def fetchone(self, query, params=None):
        self.execute(query, params)
        return self.cursor.fetchone()

    def close(self):
        """Close the cursor and connection cleanly."""
        if self.cursor:
            self.cursor.close()
        if self.connection and self.connection.is_connected():
            self.connection.close()


# A single shared Database instance used across all modules.
db = Database()
