
# ==========================================
# Database Manager
# Responsible for SQLite database operations
# ==========================================

import sqlite3
from pathlib import Path
from contextlib import contextmanager
from datetime import datetime, timezone


# ------------------------------------------
# 1. Database Configuration
# ------------------------------------------

# Get project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Define database directory
DATA_DIR = BASE_DIR / "data"

# Automatically create data directory if it does not exist
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Define database file path
DB_PATH = DATA_DIR / "chat_history.db"


# ------------------------------------------
# 2. Database Connection
# ------------------------------------------

@contextmanager
def get_connection():

    """
    Create and manage SQLite database connections.
    """

    conn = sqlite3.connect(DB_PATH)

    # Return query results as dictionary-like rows
    conn.row_factory = sqlite3.Row

    # Enable foreign key constraints
    conn.execute("PRAGMA foreign_keys = ON")

    try:
        yield conn
        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ------------------------------------------
# 3. Initialize Database
# ------------------------------------------

def init_db():

    """
    Create database tables if they do not exist.
    """

    with get_connection() as conn:

        # Create conversations table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (

                id TEXT PRIMARY KEY,

                title TEXT NOT NULL,

                created_at TEXT NOT NULL,

                updated_at TEXT NOT NULL

            )
        """)

        # Create messages table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS messages (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                conversation_id TEXT NOT NULL,

                role TEXT NOT NULL,

                content TEXT NOT NULL,

                created_at TEXT NOT NULL,

                FOREIGN KEY (conversation_id)
                    REFERENCES conversations(id)
                    ON DELETE CASCADE

            )
        """)

        # Create index for faster message retrieval
        conn.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_messages_conversation_id
            ON messages(conversation_id)
        """)


# ------------------------------------------
# 4. Generate Timestamp
# ------------------------------------------

def get_current_timestamp():

    """
    Generate UTC timestamp.
    """

    return datetime.now(timezone.utc).isoformat(
        timespec="seconds"
    )


# ------------------------------------------
# 5. Create Conversation
# ------------------------------------------

def create_conversation(conversation_id, title="新对话"):

    """
    Insert a new conversation into database.
    """

    timestamp = get_current_timestamp()

    with get_connection() as conn:

        conn.execute(
            """
            INSERT INTO conversations
            (id, title, created_at, updated_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                conversation_id,
                title,
                timestamp,
                timestamp
            )
        )


# ------------------------------------------
# 6. Get All Conversations
# ------------------------------------------

def get_all_conversations():

    """
    Retrieve all conversations.
    """

    with get_connection() as conn:

        cursor = conn.execute(
            """
            SELECT *
            FROM conversations
            ORDER BY updated_at DESC
            """
        )

        return [
            dict(row) for row in cursor.fetchall()
        ]


# ------------------------------------------
# 7. Update Conversation Title
# ------------------------------------------

def update_conversation_title(conversation_id, title):

    """
    Update conversation title.
    """

    timestamp = get_current_timestamp()

    with get_connection() as conn:

        conn.execute(
            """
            UPDATE conversations
            SET title = ?, updated_at = ?
            WHERE id = ?
            """,
            (
                title,
                timestamp,
                conversation_id
            )
        )


# ------------------------------------------
# 8. Save Message
# ------------------------------------------

def save_message(conversation_id, role, content):

    """
    Save a new message to database.
    """

    if role not in ("human", "assistant", "system"):
        raise ValueError(f"Unsupported message role: {role}")

    timestamp = get_current_timestamp()

    with get_connection() as conn:

        # Insert message
        conn.execute(
            """
            INSERT INTO messages
            (conversation_id, role, content, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                conversation_id,
                role,
                content,
                timestamp
            )
        )

        # Update conversation modification time
        conn.execute(
            """
            UPDATE conversations
            SET updated_at = ?
            WHERE id = ?
            """,
            (
                timestamp,
                conversation_id
            )
        )


# ------------------------------------------
# 9. Get Conversation Messages
# ------------------------------------------

def get_conversation_messages(conversation_id):

    """
    Retrieve all messages belonging to a conversation.
    """

    with get_connection() as conn:

        cursor = conn.execute(
            """
            SELECT role, content, created_at
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
            """,
            (conversation_id,)
        )

        return [
            dict(row) for row in cursor.fetchall()
        ]


# ------------------------------------------
# 10. Delete Conversation
# ------------------------------------------

def delete_conversation(conversation_id):

    """
    Delete a conversation and its associated messages.
    """

    with get_connection() as conn:

        conn.execute(
            """
            DELETE FROM conversations
            WHERE id = ?
            """,
            (conversation_id,)
        )
