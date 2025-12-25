import sqlite3

def show_database_contents(db_file):
    # Connect to the database
    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = cursor.fetchall()

    if not tables:
        print("No tables found in the database.")
        return

    print(f"Tables found: {[t[0] for t in tables]}\n")

    # Loop through each table and print its contents
    for table in tables:
        table_name = table[0]
        print(f"--- Table: {table_name} ---")
        
        # Print column names
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = [col[1] for col in cursor.fetchall()]
        print(" | ".join(columns))

        # Print all rows
        cursor.execute(f"SELECT * FROM {table_name}")
        rows = cursor.fetchall()
        if rows:
            for row in rows:
                print(" | ".join(str(r) for r in row))
        else:
            print("No data in this table.")
        print("\n")

    conn.close()

# Run the function
show_database_contents("eps.db")
