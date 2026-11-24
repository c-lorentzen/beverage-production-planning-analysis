
from getpass import getpass

import mysql.connector

# Honors Independent Study Project
# Local MySQL database connection

DB_HOST = "127.0.0.1"
DB_PORT = 3306
DB_USER = "statistics_isp"
DB_NAME = "honors_beverage_planning"


def get_connection():
    """Establish and return a MySQL database connection."""

    password = getpass("Enter MySQL password: ")

    connection = mysql.connector.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=password,
        database=DB_NAME
    )

    return connection


def main():
    """Test the database connection."""

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute("""
                SELECT VERSION(),
                       CURRENT_USER(),
                       DATABASE();
            """)

            version, user, database = cursor.fetchone()

            print("\nMySQL connection successful!")
            print(f"MySQL version: {version}")
            print(f"Connected user: {user}")
            print(f"Active database: {database}")

            cursor.execute("""
                SELECT COUNT(*)
                FROM synthetic_monthly_plans;
            """)

            total_records = cursor.fetchone()[0]

            print(f"Total records: {total_records}")

    finally:
        connection.close()
        print("MySQL connection closed.")


if __name__ == "__main__":
    main()
