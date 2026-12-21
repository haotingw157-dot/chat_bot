# 导入streamlit，并命名为st
import streamlit as st
# 从langchain的chains中导入ConversationChain
from langchain.chains import ConversationChain
# 从langchain_openai中导入ChatOpenAI类
from langchain_openai import ChatOpenAI
# 从langchain.memory中导入ConversationBufferMemory
from langchain.memory import ConversationBufferMemory
# 从langchain.prompts中导入ChatPromptTemplate和MessagesPlaceholder
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
# [V2新增] 导入uuid，用于给每个聊天会话生成唯一ID
import uuid

# 设置网页标题
st.title("学习助手")

# 在侧边栏中添加选择框
with st.sidebar:
    # 第一个下拉框选择学科领域
    subject = st.selectbox("选择学科领域", options=["文学", "数学", "计算机"])
    # 第二个下拉框选择讲解风格
    style = st.selectbox("讲解风格", options=["简洁", "详细"])

# 一个聊天输入框，提示用户输入问题
user_input = st.chat_input("你的问题/学习需求")

# 判断当前是否已经有会话，如果没有，则初始化消息列表和记忆
if "messages" not in st.session_state:
    # 初始化会话状态，创建一个messages列表来储存聊天记录
    st.session_state["messages"] = [
        {"role": "assistant", "content": "你好，我是你的学习助手！"}
    ]
    # 初始化记忆，指定memory_key为"chat_history"，并设置return_messages为True以返回消息列表
    st.session_state["memory"] = ConversationBufferMemory(
        memory_key="chat_history", return_messages=True
    )

# ==================== [V2新增] 多会话管理模块 ====================

# [V2新增] 初始化会话列表
# conversations字典用于保存所有聊天会话
if "conversations" not in st.session_state:

    # 生成第一个会话的唯一ID
    first_conversation_id = str(uuid.uuid4())

    # 创建第一个会话
    st.session_state["conversations"] = {
        first_conversation_id: {
            "title": "新对话",
            "messages": st.session_state["messages"],
            "memory": st.session_state["memory"]
        }
    }

    # 设置当前活动会话
    st.session_state["active_conversation_id"] = first_conversation_id


# [V2新增] 获取当前活动会话的ID
active_id = st.session_state["active_conversation_id"]


# [V2新增] 在侧边栏添加会话管理区域
with st.sidebar:

    st.divider()

    st.subheader("聊天会话")

    # [V2新增] 新建会话按钮
    if st.button("➕ 新建对话", use_container_width=True):

        # 为新会话生成唯一ID
        new_id = str(uuid.uuid4())

        # 创建独立的聊天记录
        new_messages = [
            {"role": "assistant", "content": "你好，我是你的学习助手！"}
        ]

        # 为新会话创建独立的Memory
        new_memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )

        # 将新会话保存到会话字典
        st.session_state["conversations"][new_id] = {
            "title": "新对话",
            "messages": new_messages,
            "memory": new_memory
        }

        # 将新会话设置为当前活动会话
        st.session_state["active_conversation_id"] = new_id

        # 更新当前聊天记录和Memory
        st.session_state["messages"] = new_messages
        st.session_state["memory"] = new_memory

        # 刷新页面
        st.rerun()


    # [V2新增] 获取所有会话ID
    conversation_ids = list(st.session_state["conversations"].keys())


    # [V2新增] 创建会话选择框
    selected_id = st.selectbox(
        "选择已有会话",
        options=conversation_ids,
        index=conversation_ids.index(
            st.session_state["active_conversation_id"]
        ),
        format_func=lambda x: st.session_state["conversations"][x]["title"]
    )


    # [V2新增] 切换会话
    if selected_id != st.session_state["active_conversation_id"]:

        # 更新当前活动会话ID
        st.session_state["active_conversation_id"] = selected_id

        # 加载对应会话的聊天记录
        st.session_state["messages"] = (
            st.session_state["conversations"][selected_id]["messages"]
        )

        # 加载对应会话的Memory
        st.session_state["memory"] = (
            st.session_state["conversations"][selected_id]["memory"]
        )

        # 刷新页面
        st.rerun()


    # [V2新增] 删除当前会话
    if st.button("🗑️ 删除当前对话", use_container_width=True):

        # 删除当前会话
        del st.session_state["conversations"][
            st.session_state["active_conversation_id"]
        ]

        # 如果所有会话都被删除，则自动创建一个新会话
        if not st.session_state["conversations"]:

            new_id = str(uuid.uuid4())

            new_messages = [
                {"role": "assistant", "content": "你好，我是你的学习助手！"}
            ]

            new_memory = ConversationBufferMemory(
                memory_key="chat_history",
                return_messages=True
            )

            st.session_state["conversations"][new_id] = {
                "title": "新对话",
                "messages": new_messages,
                "memory": new_memory
            }

        # 切换到剩余会话中的第一个
        new_active_id = list(
            st.session_state["conversations"].keys()
        )[0]

        st.session_state["active_conversation_id"] = new_active_id

        # 更新当前聊天记录和Memory
        st.session_state["messages"] = (
            st.session_state["conversations"][new_active_id]["messages"]
        )

        st.session_state["memory"] = (
            st.session_state["conversations"][new_active_id]["memory"]
        )

        # 刷新页面
        st.rerun()

# ==================== [V2新增] 多会话管理模块结束 ====================

# 通过for循环遍历messages列表中的每条消息，依次显示在聊天界面上
for message in st.session_state["messages"]:
    st.chat_message(message["role"]).write(message["content"])


# 获取提示词模板的函数,接收学科领域和讲解风格作为参数,返回一个提示词模板
def get_prompt_template(subject, style):
    # 定义一个字典，将讲解风格映射到具体的描述
    style_dict = {
        "简洁": "仅提供直接答案和最少的必要解释。不要添加额外细节、发散讨论或无关信息。保持回答清晰、简洁，目标是为用户快速提供解决方案。",
        "详细": "第一，针对用户提问给出直接答案和清晰的解释；第二，基于此提供必要的相关知识点的信息，以补充背景或加深理解。",
    }
    # 定义系统提示模板，预留占位符给学科领域和讲解风格的描述
    system_template = "你是{subject}领域的专家，根据用户提问作出回答。\n你需要遵循以下讲解风格：{style}。\n你应当礼貌拒绝与该学科无关的问题。"
    # 创建一个聊天提示模板，包含系统提示、对话记忆的占位和用户输入的占位符
    prompt_template = ChatPromptTemplate(
        [
            ("system", system_template),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
        ],
        # 通过部分变量传递学科领域和讲解风格的描述
        partial_variables={"subject": subject, "style": style_dict[style]},
    )
    # 返回创建好的提示词模板
    return prompt_template


# 生成AI回复的函数,接收用户输入、学科领域、讲解风格和记忆作为参数,返回AI生成的回复内容
def generate_response(user_input, subject, style, memory):
    # 创建模型客户端
    client = ChatOpenAI(
        # 使用练习密钥"mock-key-123"
        api_key=st.secrets["sk-ba97fa973bc747018d18ffd2e0253238"],
        # 使用的模型 deepseek-chat
        model="deepseek-chat",
        # 指定Deepseek的API服务地址
        base_url="https://api.deepseek.com",
        # 设置很低的温度值，以使助手生成的回答更可靠
        temperature=0.0,
    )
    # 获取提示词模板，直接调用get_prompt_template来生成
    prompt = get_prompt_template(subject, style)
    # 创建对话链，分别将模型客户端、提示词和记忆传入
    chain = ConversationChain(llm=client, memory=memory, prompt=prompt)
    # 调用对话链的invoke方法，传入用户输入，获取AI生成的回复
    response = chain.invoke({"input": user_input})
    # 将AI生成的回复内容返回，作为函数的输出
    return response["response"]


# 判断是否有用户输入，如果有，则处理输入并生成AI回复
if user_input:
    # 将用户输入显示在聊天界面
    st.chat_message("human").write(user_input)
    # 将用户输入添加到会话状态的消息列表中，以便下一轮对话时能够显示
    st.session_state["messages"].append({"role": "human", "content": user_input})
    # 使用spinner显示AI思考的过程，并调用generate_response函数生成回复
    with st.spinner("AI正在思考中，请稍等..."):
        response = generate_response(
            user_input, subject, style, st.session_state["memory"]
        )
    # 将AI生成的回复显示在聊天界面
    st.chat_message("assistant").write(response)
    # 将AI生成的回复添加到会话状态的消息列表中，以便下一轮对话时能够显示
    st.session_state["messages"].append({"role": "assistant", "content": response})


# ==================== [V2新增] 会话数据同步模块 ====================

# 获取当前活动会话ID
current_id = st.session_state["active_conversation_id"]

# 将当前聊天记录同步到对应会话
st.session_state["conversations"][current_id]["messages"] = (
    st.session_state["messages"]
)

# 将当前Memory同步到对应会话
st.session_state["conversations"][current_id]["memory"] = (
    st.session_state["memory"]
)

# [V2新增] 自动生成会话标题
# 如果当前会话还是默认标题，则使用用户的第一条提问作为标题
if st.session_state["conversations"][current_id]["title"] == "新对话":

    for message in st.session_state["messages"]:

        if message["role"] == "human":

            # 将第一条用户提问作为会话标题，最多保留20个字符
            title = message["content"].replace("\n", " ").strip()[:20]

            st.session_state["conversations"][current_id]["title"] = title

            break

# ==================== [V2新增] 会话数据同步模块结束 ====================