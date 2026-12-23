
# ==========================================
# LLM Service
# Responsible for initializing and managing
# the Large Language Model
# ==========================================

from langchain_openai import ChatOpenAI

# Import centralized application settings
from config.settings import (
    get_deepseek_api_key,
    DEEPSEEK_BASE_URL,
    DEEPSEEK_MODEL,
    DEFAULT_TEMPERATURE
)


# Initialize DeepSeek Chat Model
def get_chat_model(temperature=None):

    """
    Initialize and return a ChatOpenAI model client.

    Args:
        temperature: Model temperature.
                     Uses the default setting if not specified.

    Returns:
        ChatOpenAI: Initialized language model.
    """

    # Use default temperature if no custom value is provided
    if temperature is None:
        temperature = DEFAULT_TEMPERATURE

    # Initialize the model client
    llm = ChatOpenAI(
        api_key=get_deepseek_api_key(),
        model=DEEPSEEK_MODEL,
        base_url=DEEPSEEK_BASE_URL,
        temperature=temperature,
    )

    return llm
