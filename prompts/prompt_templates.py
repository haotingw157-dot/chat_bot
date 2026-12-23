
# ==========================================
# Prompt Templates
# Responsible for managing LLM prompts
# ==========================================

from langchain.prompts import (
    ChatPromptTemplate,
    MessagesPlaceholder
)


# Define explanation styles
STYLE_DICT = {
    "简洁": (
        "仅提供直接答案和最少的必要解释。"
        "不要添加额外细节、发散讨论或无关信息。"
        "保持回答清晰、简洁，目标是为用户快速提供解决方案。"
    ),

    "详细": (
        "第一，针对用户提问给出直接答案和清晰的解释；"
        "第二，基于此提供必要的相关知识点的信息，"
        "以补充背景或加深理解。"
    ),
}


# Generate prompt template
def get_prompt_template(subject, style):

    """
    Create a prompt template based on the selected
    subject and explanation style.

    Args:
        subject: Selected academic subject.
        style: Selected explanation style.

    Returns:
        ChatPromptTemplate
    """

    # Validate explanation style
    if style not in STYLE_DICT:
        raise ValueError(f"Unsupported explanation style: {style}")

    # Define system prompt
    system_template = (
        "你是{subject}领域的专家，根据用户提问作出回答。\n"
        "你需要遵循以下讲解风格：{style}。\n"
        "你应当礼貌拒绝与该学科无关的问题。"
    )

    # Create chat prompt template
    prompt_template = ChatPromptTemplate(
        [
            ("system", system_template),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
        ],
        partial_variables={
            "subject": subject,
            "style": STYLE_DICT[style],
        },
    )

    return prompt_template
