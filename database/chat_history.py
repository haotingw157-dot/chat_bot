
# ==========================================
# Chat History Service
# Responsible for managing chat history
# and restoring conversation memory
# ==========================================

import uuid

from database.db_manager import (
    create_conversation,
    get_all_conversations,
    get_conversation_messages,
    save_message,
    update_conversation_title,
    delete_conversation,
)

from services.memory_service import create_conversation_memory


# ------------------------------------------
# 1. Create New Conversation
# ------------------------------------------

def create_new_conversation(title="新对话"):

    """
    Create a new conversation and save its
    initial greeting message.
    """

    conversation_id = str(uuid.uuid4())

    # Create conversation record
    create_conversation(
        conversation_id,
        title
    )

    # Save initial assistant greeting
    save_message(
        conversation_id,
        "assistant",
        "你好，我是你的学习助手！"
    )

    return conversation_id


# ------------------------------------------
# 2. Retrieve All Conversations
# ------------------------------------------

def load_all_conversations():

    """
    Retrieve all saved conversations.
    """

    return get_all_conversations()


# ------------------------------------------
# 3. Retrieve Conversation Messages
# ------------------------------------------

def load_chat_history(conversation_id):

    """
    Retrieve all messages from a conversation.
    """

    return get_conversation_messages(conversation_id)


# ------------------------------------------
# 4. Save Chat Message
# ------------------------------------------

def save_chat_message(conversation_id, role, content):

    """
    Save a chat message to SQLite database.
    """

    if role not in ("human", "assistant"):
        raise ValueError(
            f"Unsupported chat role: {role}"
        )

    save_message(
        conversation_id,
        role,
        content
    )


# ------------------------------------------
# 5. Restore Conversation Memory
# ------------------------------------------

def restore_conversation_memory(conversation_id):

    """
    Reconstruct LangChain memory from
    previously saved chat messages.
    """

    # Create a new independent memory instance
    memory = create_conversation_memory()

    # Retrieve historical messages
    messages = load_chat_history(conversation_id)

    # Restore messages in chronological order
    for message in messages:

        role = message["role"]
        content = message["content"]

        if role == "human":

            memory.chat_memory.add_user_message(content)

        elif role == "assistant":

            memory.chat_memory.add_ai_message(content)

    return memory


# ------------------------------------------
# 6. Update Conversation Title
# ------------------------------------------

def rename_conversation(conversation_id, title):

    """
    Update conversation title.
    """

    update_conversation_title(
        conversation_id,
        title
    )


# ------------------------------------------
# 7. Delete Conversation
# ------------------------------------------

def remove_conversation(conversation_id):

    """
    Delete a conversation and its messages.
    """

    delete_conversation(conversation_id)
