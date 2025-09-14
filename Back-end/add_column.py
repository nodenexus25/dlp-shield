import sqlite3

# Connect to the database
conn = sqlite3.connect('dlp.db')
cursor = conn.cursor()

# Add the is_resolved column to the alerts table
try:
    cursor.execute("ALTER TABLE alerts ADD COLUMN is_resolved BOOLEAN DEFAULT 0")
    print("Column 'is_resolved' added successfully to alerts table.")
except sqlite3.OperationalError as e:
    print(f"Error: {e}")

# Commit and close
conn.commit()
conn.close()
