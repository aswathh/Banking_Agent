import sqlite3


class SessionStore:
    def __init__(self, path: str = "sessions.db"):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY, customer_id TEXT, session_id TEXT,
                role TEXT, content TEXT);
            CREATE TABLE IF NOT EXISTS state (
                customer_id TEXT, session_id TEXT, key TEXT, value TEXT,
                PRIMARY KEY (customer_id, session_id, key));
        """)

    def add_message(self, customer_id, session_id, role, content):
        with self.db:
            self.db.execute(
                "INSERT INTO messages (customer_id, session_id, role, content) VALUES (?, ?, ?, ?)",
                (customer_id, session_id, role, content))

    def history(self, customer_id, session_id, limit=10):
        rows = self.db.execute(
            "SELECT role, content FROM messages WHERE customer_id=? AND session_id=? "
            "ORDER BY id DESC LIMIT ?", (customer_id, session_id, limit)).fetchall()
        return rows[::-1]

    def set_state(self, customer_id, session_id, key, value):
        with self.db:
            self.db.execute("INSERT OR REPLACE INTO state VALUES (?, ?, ?, ?)",
                            (customer_id, session_id, key, value))

    def get_state(self, customer_id, session_id):
        return dict(self.db.execute(
            "SELECT key, value FROM state WHERE customer_id=? AND session_id=?",
            (customer_id, session_id)).fetchall())