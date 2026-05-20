import sqlite3
import os

# Get the directory where this script is located
DB_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(DB_DIR, "games.db")

def init_database():
    """Initialize database connection and create tables"""
    try:
        conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        cursor = conn.cursor()
        
        # Create reviews table
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            score REAL,
            review TEXT,
            image TEXT,
            steam_url TEXT
        )
        """)
        
        conn.commit()
        print(f"✓ Database initialized at: {DB_PATH}")
        return conn, cursor
    except Exception as e:
        print(f"✗ Database initialization error: {e}")
        raise

# Initialize connection
try:
    conn, cursor = init_database()
except Exception as e:
    print(f"✗ Failed to initialize database: {e}")
    conn = None
    cursor = None