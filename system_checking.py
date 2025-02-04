
import psycopg2
from psycopg2 import sql, OperationalError
import os


def create_connection(db_name=None):
    """
    Create a connection to the PostgreSQL database.

    Parameters:
    - host: str - The hostname of the PostgreSQL server
    - user: str - The username to connect to the database
    - password: str - The password for the user
    - db_name: str - The name of the database to connect to (optional)

    Returns:
    - connection: psycopg2 connection object or None if connection fails
    """
    connection = None
    try:
        if db_name:
            connection = psycopg2.connect(
                host=os.environ.get("POSTGRES_HOST"),
                user=os.environ.get("POSTGRES_USER"),
                password=os.environ.get("POSTGRES_PASSWORD"),
                dbname=db_name
            )
        else:
            connection = psycopg2.connect(
                host=os.environ.get("POSTGRES_HOST"),
                user=os.environ.get("POSTGRES_USER"),
                password=os.environ.get("POSTGRES_PASSWORD")
            )
        print("Connection to PostgreSQL DB successful")
    except OperationalError as e:
        print(f"The error '{e}' occurred")
    
    return connection

# Example usage
# connection = create_connection('localhost', 'your_username', 'your_password', 'your_database')
# Don't forget to close the connection after use
# if connection:
#     connection.close()


def check_database_exists(db_name):
    try:
        # Connect to the PostgreSQL server (not a specific database)
        connection = create_connection()
        
        connection.autocommit = True  # Enable autocommit mode
        cursor = connection.cursor()
        
        # Execute a query to check if the database exists
        cursor.execute("SELECT datname FROM pg_database;")
        databases = cursor.fetchall()
        
        # Check if the specified database exists
        database_names = [db[0] for db in databases]
        
        if db_name in database_names:
            print(f"Database '{db_name}' exists.")
        else:
            print(f"Database '{db_name}' does not exist.")
    
    except OperationalError as e:
        print(f"An error occurred: {e}")
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()

def list_all_databases():
    try:
        # Connect to the PostgreSQL server (not a specific database)
        connection =  create_connection()
        
        connection.autocommit = True  # Enable autocommit mode
        cursor = connection.cursor()
        
        # Execute a query to get all database names
        cursor.execute("SELECT datname FROM pg_database;")
        databases = cursor.fetchall()
        
        # Print the list of databases
        print("Databases:")
        for db in databases:
            print(f"- {db[0]}")
    
    except OperationalError as e:
        print(f"An error occurred: {e}")
    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()
