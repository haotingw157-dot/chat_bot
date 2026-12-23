
# ==========================================
# Memory Service
# Responsible for managing conversation memory
# ==========================================

from langchain.memory import ConversationBufferMemory


# Initialize conversation memory
def create_conversation_memory():

    """
    Create an independent conversation memory instance.

    Returns:
        ConversationBufferMemory:
        A memory object for storing conversation history.
    """

    memory = ConversationBufferMemory(
        memory_key="chat_history",
        return_messages=True
    )

    return memory


# Clear conversation memory
def clear_conversation_memory(memory):

    """
    Clear the stored conversation history.

    Args:
        memory: Existing conversation memory instance.
    """

    memory.clear()

    return memory
