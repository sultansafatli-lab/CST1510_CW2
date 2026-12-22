"""
chat_history.py - Manage persistent AI conversation history.

CW2 extension:
Use object-oriented programming to store, retrieve
and delete user-specific AI conversations.
"""

class ChatHistory:
    """Manage conversation history for an individual user."""
    
    def __init__(self, conn, user_id):
        """Initialize the database connection and user ID."""

        self.conn = conn
        self.user_id = user_id

    def add_message(self, role, content):
        """Store a message in the current user's conversation history."""

        # Ensure the message has a valid conversation role.
        if role not in ("user", "assistant"):
            raise ValueError("Invalid message role.")

        cur = self.conn.cursor()

        cur.execute(
            "INSERT INTO chat_history (user_id, role, content) "
            "VALUES (?, ?, ?)",
            (self.user_id, role, content)
        )

        self.conn.commit()

    def save_exchange(self, question, answer):
        """Save a question and its response in a single transaction."""

        cur = self.conn.cursor()

        with self.conn:
            cur.executemany(
                "INSERT INTO chat_history (user_id, role, content) "
                "VALUES (?, ?, ?)",
                [
                    (self.user_id, "user", question),
                    (self.user_id, "assistant", answer)
                ]
            )

    def get_messages(self):
        """Retrieve the current user's conversation history."""

        
        cur = self.conn.cursor()

        cur.execute(
            "SELECT role, content FROM chat_history "
            "WHERE user_id = ? "
            "ORDER BY id ASC",
            (self.user_id,)
        )

        rows = cur.fetchall()

        # Convert database rows into message dictionaries.
        messages = []

        for role, content in rows:
            messages.append({
                "role": role,
                "content": content
            })

        return messages

    def clear_history(self):
        """Delete the current user's conversation history."""

        cur = self.conn.cursor()

        cur.execute(
            "DELETE FROM chat_history WHERE user_id = ?",
            (self.user_id,)
        )

        self.conn.commit()

