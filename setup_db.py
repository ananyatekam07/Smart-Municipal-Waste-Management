import os
import pymysql
import pandas as pd

# MySQL configuration
MYSQL_HOST = '127.0.0.1'
MYSQL_USER = 'root'
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')
MYSQL_PORT = 3306

# Connect to MySQL (without database)
connection = pymysql.connect(
    host=MYSQL_HOST,
    user=MYSQL_USER,
    password=MYSQL_PASSWORD,
    port=MYSQL_PORT
)

try:
    with connection.cursor() as cursor:
        # Create database
        cursor.execute("CREATE DATABASE IF NOT EXISTS waste_monitoring")
        print("Database 'waste_monitoring' created or already exists.")

        # Use the database
        cursor.execute("USE waste_monitoring")

        # Read Excel file
        df = pd.read_excel("pune_waste_dataset_plastic_from_16march.xlsx")
        df.columns = df.columns.str.strip().str.lower()

        # Create table based on DataFrame columns
        columns = df.columns
        column_defs = []
        for col in columns:
            if df[col].dtype == 'object':
                column_defs.append(f"`{col}` VARCHAR(255)")
            elif 'int' in str(df[col].dtype):
                column_defs.append(f"`{col}` INT")
            elif 'float' in str(df[col].dtype):
                column_defs.append(f"`{col}` FLOAT")
            else:
                column_defs.append(f"`{col}` VARCHAR(255)")

        create_table_sql = f"CREATE TABLE IF NOT EXISTS waste_data ({', '.join(column_defs)})"
        cursor.execute(create_table_sql)
        print("Table 'waste_data' created.")

        # Insert data
        for _, row in df.iterrows():
            # Replace NaN with None
            row = [None if pd.isna(x) else x for x in row]
            placeholders = ', '.join(['%s'] * len(columns))
            insert_sql = f"INSERT INTO waste_data ({', '.join([f'`{col}`' for col in columns])}) VALUES ({placeholders})"
            cursor.execute(insert_sql, tuple(row))

        connection.commit()
        print("Data imported successfully.")

finally:
    connection.close()