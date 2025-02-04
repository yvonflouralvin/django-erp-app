import psycopg2
import json
from django.db import connections
import uuid

class GraphQL():

    def table_exists(self, table_name, db_alias='default'):
        with connections[db_alias].cursor() as cursor:
            cursor.execute("""
                SELECT to_regclass(%s);
            """, [table_name])
            result = cursor.fetchone()
        return result[0] is not None

    def update_table(self, update_data,db_alias='default'):
        """
        Update data dynamically in a PostgreSQL table based on provided JSON data.
        
        Parameters:
        - connection_params (dict): Dictionary containing PostgreSQL connection parameters.
                                Should include keys: host, port, database, user, password.
        - update_data (dict): JSON data containing table name, set values, and condition for update.
                            Should have keys: table_name, set_values, condition.
                            Example: {
                                "table_name": "my_table",
                                "set_values": {"column1": "new_value1", "column2": "new_value2", ...},
                                "condition": "column_id = %s",
                                "condition_values": [value1]
                            }
                            'condition' is a string representing the WHERE clause condition.
                            
        Returns:
        - int: Number of rows affected by the update.
        """
        rows_affected = 0
        
        try:
            # Establish connection to PostgreSQL
            
            conn = connections
            cur = conn[db_alias].cursor()
            
            # Construct the SQL query dynamically
            set_values = ', '.join([f"{key} = %s" for key in update_data['set_values']])
            update_query = f"UPDATE {update_data['table_name']} SET {set_values} WHERE {update_data['condition']}"
            
            # Execute the update operation
            cur.execute(update_query, list(update_data['set_values'].values()) + update_data['condition_values'])
            
            # Get the number of rows affected
            rows_affected = cur.rowcount
            
            # Commit the transaction
            conn.commit()
            print(f"Update successful. {rows_affected} rows affected.")
            
        except (Exception, psycopg2.DatabaseError) as error:
            print(f"Error updating data: {error}")
            rows_affected = 0  # Reset rows_affected if there's an error
        
        finally:
            # Close communication with the database
            if cur is not None:
                cur.close()
        
        return rows_affected

    # Example usage:
    # if __name__ == "__main__update":
    #     # Example JSON data
    #     json_data = {
    #         "table_name": "my_table",
    #         "set_values": {"column1": "new_value1", "column2": "new_value2"},
    #         "condition": "id = %s"
    #     }
        
    #     # Example PostgreSQL connection parameters
    #     connection_params = {
    #         "host": "your_host",
    #         "port": "your_port",
    #         "database": "your_database",
    #         "user": "your_user",
    #         "password": "your_password"
    #     }
        
    #     # Call the function
    #     rows_affected = update_table(json_data)
        
    #     # Print the number of rows affected
    #     print("Rows affected:", rows_affected)


    def insert_into_table(self, insert_data, db_alias='default'):
        """
        Insert data dynamically into a PostgreSQL table based on provided JSON data.
        
        Parameters:
        - connection_params (dict): Dictionary containing PostgreSQL connection parameters.
                                Should include keys: host, port, database, user, password.
        - insert_data (dict): JSON data containing table name, columns, and values to insert.
                            Should have keys: table_name, columns, values.
                            Example: {
                                "table_name": "my_table",
                                "columns": ["column1", "column2", ...],
                                "values": [["value1", "value2", ...], ["value1", "value2", ...], ...],
                                "id": "uuid"  # Optional key to indicate UUID generation
                            }
        """
        ids = []
        try:
            # Establish connection to PostgreSQL
            conn = connections
            cur = conn[db_alias].cursor()

            # Check for UUID or Auto-increment insertion
            if 'id' in insert_data:
                if insert_data['id'] == 'uuid':
                    insert_data['columns'].insert(0, 'id')  # Add 'id' column
                    for values in insert_data['values']:
                        values.insert(0, str(uuid.uuid4()))  # Generate UUID and insert at the beginning
                elif insert_data['id'] == 'auto':
                    # Remove 'id' from columns since it will auto-increment
                    if 'id' in insert_data['columns']:
                        index = insert_data['columns'].index('id')
                        insert_data['columns'].pop(index)
                        for values in insert_data['values']:
                            values.pop(index)  # Remove corresponding value
            else:
                # Ensure the values list matches the columns list
                for values in insert_data['values']:
                    if len(values) != len(insert_data['columns']):
                        raise ValueError("Values length must match columns length.")
            
            # Construct the SQL query dynamically
            columns = ', '.join(insert_data['columns'])
            values_template = ', '.join(['%s'] * len(insert_data['values'][0]))
            insert_query = f"INSERT INTO {insert_data['table_name']} ({columns}) VALUES ({values_template}) RETURNING id"
            
            # Execute the insertion for each set of values
            
            for values in insert_data['values']:
                cur.execute(insert_query, values)
                returned_id = cur.fetchone()[0] 
                ids.append(returned_id)
            
            # Commit the transaction
            #conn.commit()
            print(ids)
            print("Insertion successful.") 
            
        except (Exception, psycopg2.DatabaseError) as error:
            ids.append(f"Error inserting data: {error}")
            print(f"Error inserting data: {error}")
        
        finally:
            # Close communication with the database
            if cur is not None:
                cur.close()
        return ids

    # Example usage:
    # if __name__ == "__main__insert":
    #     # Example JSON data
    #     json_data = {
    #         "table_name": "my_table",
    #         "columns": ["column1", "column2", "column3"],
    #         "values": [
    #             ["value1_row1", "value2_row1", "value3_row1"],
    #             ["value1_row2", "value2_row2", "value3_row2"]
    #         ]
    #     }
        
    #     # Example PostgreSQL connection parameters
    #     connection_params = {
    #         "host": "your_host",
    #         "port": "your_port",
    #         "database": "your_database",
    #         "user": "your_user",
    #         "password": "your_password"
    #     }
        
    #     # Call the function
    #     insert_into_table(json_data)

    def select_from_table_depth(self, select_data, db_alias='default'):
        """
        Select data dynamically from a PostgreSQL table based on provided JSON data,
        including related objects based on foreign key relationships.
        
        Parameters:
        - select_data (dict): JSON data containing table name, columns, condition,
                            params (optional), and depth for related object retrieval.
                            Example: {
                                "table_name": "my_table",
                                "columns": ["column1", "column2", ...],
                                "condition": "column1 = %s",
                                "params": ["value1"],
                                "depth": 1
                            }
                            
        Returns:
        - str: JSON string representing selected rows from the table, including related objects.
        """
        selected_rows = []
        page_size = select_data.get('page_size', 10)
        page_number = select_data.get('page_number', 1)
        offset = (page_number - 1) * page_size
        results = []
        total_rows = None
        total_pages = None
        cur = None
        try:
            # Establish connection to PostgreSQL
            conn = connections
            cur =  conn[db_alias].cursor()
                
            if 'page_size' in select_data and 'page_number' in select_data:
                # Construct the count query
                count_query = f"SELECT COUNT(*) FROM {select_data['table_name']}"
                if 'condition' in select_data:
                    count_query += f" WHERE {select_data['condition']}"
                cur.execute(count_query, select_data.get('params', []))
                total_rows = cur.fetchone()[0]
                total_pages = (total_rows + page_size - 1) // page_size
                
            # Construct the SQL query dynamically
            columns = ', '.join(select_data['columns']) if 'columns' in select_data else '*'
            select_query = f"SELECT {columns} FROM {select_data['table_name']}"
            if 'condition' in select_data:
                select_query += f" WHERE {select_data['condition']}"
            if 'page_size' in select_data and 'page_number' in select_data:
                select_query += f" LIMIT {page_size} OFFSET {offset}"


            print(select_query)

            # Execute the select operation
            cur.execute(select_query, select_data.get('params', []))
            selected_rows = cur.fetchall()
            
            # Convert selected rows to JSON format
            columns = [desc[0] for desc in cur.description]  # Get column names
            
            # Fetch foreign keys for the table
            foreign_keys = self.get_foreign_keys(cur, select_data['table_name'])

            for row in selected_rows:
                result_row = dict(zip(columns, row))
                if foreign_keys and select_data.get('depth', 0) > 0:
                    for fk in foreign_keys:
                        related_table = fk['foreign_table']
                        related_column = fk['foreign_column']
                        foreign_key_value = result_row[fk['local_column']]
                        if foreign_key_value is not None:
                            related_data = self.select_related_data(cur, related_table, related_column, foreign_key_value, select_data['depth'] - 1)
                            result_row[related_table] = related_data
                            # result_row[fk['local_column'] + '_related'] = related_data
                results.append(result_row)
            
            json_output = json.dumps(results, default=str)  # Convert to JSON string
            
            print(f"Selection successful. {len(selected_rows)} rows selected.")
            
        except (Exception, psycopg2.DatabaseError) as error:
            print(f"Error selecting data: {error}")
            print(error)
            json_output = "[]"  # Return empty JSON array if there's an error
        
        finally:
            # Close communication with the database
            if cur is not None:
                cur.close()
        
        return results, total_rows, total_pages

    def get_foreign_keys(self, cursor, table_name):
        """
        Retrieve foreign key relationships for a given table.
        
        Parameters:
        - cursor: Database cursor.
        - table_name: Name of the table to check for foreign keys.
        
        Returns:
        - list: A list of foreign key information, each as a dictionary.
        """
        query = """
        SELECT
            kcu.column_name AS local_column,
            ccu.table_name AS foreign_table,
            ccu.column_name AS foreign_column
        FROM
            information_schema.table_constraints AS tc
        JOIN
            information_schema.key_column_usage AS kcu
            ON tc.constraint_name = kcu.constraint_name
        JOIN
            information_schema.constraint_column_usage AS ccu
            ON ccu.constraint_name = tc.constraint_name
        WHERE
            constraint_type = 'FOREIGN KEY' AND
            kcu.table_name = %s;
        """
        cursor.execute(query, (table_name,))
        foreign_keys = cursor.fetchall()
        return [{'local_column': fk[0], 'foreign_table': fk[1], 'foreign_column': fk[2]} for fk in foreign_keys]

    def select_related_data(self, cursor, related_table, related_column, value, depth):
        """
        Recursively select related data based on foreign keys.
        
        Parameters:
        - cursor: Database cursor.
        - related_table: Name of the related table.
        - related_column: Name of the related column.
        - value: Value to match against the related column.
        - depth: Depth for further related data retrieval.
        
        Returns:
        - list: List of related data in JSON format.
        """
        related_results = {}
        query = f"SELECT * FROM {related_table} WHERE {related_column} = %s"
        cursor.execute(query, (value,))
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        
        for row in rows:
            related_row = dict(zip(columns, row))
            if depth > 0:
                # Fetch foreign keys for the related table
                foreign_keys = self.get_foreign_keys(cursor, related_table)
                for fk in foreign_keys:
                    related_key_value = related_row[fk['local_column']]
                    if related_key_value is not None:
                        related_data = self.select_related_data(cursor, fk['foreign_table'], fk['foreign_column'], related_key_value, depth - 1)
                        related_row[fk['foreign_table']] = related_data
                        # related_row[fk['local_column'] + '_related'] = related_data
            related_results = related_row

        return related_results

    
    # Example usage:
    # if __name__ == "__main__select":
    #     # Example JSON data
    #     json_data = {
    #         "table_name": "my_table",
    #         "columns": ["column1", "column2", "column3"],
    #         "condition": "column1 = %s",
    #         "params": ["value1"]
    #     }
        
    #     # Example PostgreSQL connection parameters
    #     connection_params = {
    #         "host": "your_host",
    #         "port": "your_port",
    #         "database": "your_database",
    #         "user": "your_user",
    #         "password": "your_password"
    #     }
        
    #     # Call the function
    #     json_results = select_from_table(json_data)
        
    #     # Print the JSON results
    #     print("Selected rows (JSON format):")
    #     print(json_results)


    def delete_from_table(self, delete_data, db_alias='default'):
        """
        Delete data dynamically from a PostgreSQL table based on provided JSON data.
        
        Parameters:
        - connection_params (dict): Dictionary containing PostgreSQL connection parameters.
                                Should include keys: host, port, database, user, password.
        - delete_data (dict): JSON data containing table name and condition for deletion.
                            Should have keys: table_name, condition, params (optional).
                            Example: {
                                "table_name": "my_table",
                                "condition": "column1 = %s",
                                "params": ["value1"]
                            }
                            'condition' is a string representing the WHERE clause condition.
                            'params' is a list of parameters for the condition placeholders.
                            
        Returns:
        - int: Number of rows affected by the deletion.
        """
        rows_deleted = 0
        
        try:
            # Establish connection to PostgreSQL
            conn = connections
            cur = conn[db_alias].cursor()
            
            # Construct the SQL query dynamically
            delete_query = f"DELETE FROM {delete_data['table_name']} WHERE {delete_data['condition']}"
            
            # Execute the delete operation
            if 'params' in delete_data:
                cur.execute(delete_query, delete_data['params'])
            else:
                cur.execute(delete_query)
            
            # Get the number of rows affected
            rows_deleted = cur.rowcount
            
            # Commit the transaction
            conn.commit()
            print(f"Deletion successful. {rows_deleted} rows deleted.")
            
        except (Exception, psycopg2.DatabaseError) as error:
            print(f"Error deleting data: {error}")
            rows_deleted = 0  # Reset rows_deleted if there's an error
        
        finally:
            # Close communication with the database
            if cur is not None:
                cur.close()
        
        return rows_deleted

    # Example usage:
    # if __name__ == "__main__delete":
    #     # Example JSON data
    #     json_data = {
    #         "table_name": "my_table",
    #         "condition": "column1 = %s",
    #         "params": ["value1"]
    #     }
        
    #     # Example PostgreSQL connection parameters
    #     connection_params = {
    #         "host": "your_host",
    #         "port": "your_port",
    #         "database": "your_database",
    #         "user": "your_user",
    #         "password": "your_password"
    #     }
        
    #     # Call the function
    #     rows_deleted = delete_from_table(json_data)
        
    #     # Print the number of rows deleted
    #     print("Rows deleted:", rows_deleted)