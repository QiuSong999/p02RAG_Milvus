"""
模块分工：
    loader.py：读取 MinIO 中的原始文件，解析并切分文本。
    embedding.py：配置 Embedding 模型。
    retriever.py：将文档存入 Milvus，并提供向量检索功能。
    generator.py：将向量检索到的文档和用户问题交给大模型生成答案。

大模型答案生成模块。
主要职责：
    1. 接收用户问题。
    2. 调用 retriever.py，从 Milvus 中检索相关知识库文档。
    3. 将问题和检索到的文档交给大模型。
    4. 返回大模型生成的答案。
"""


import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.runnables import RunnableLambda
# 用于把普通 Python 函数包装成 LangChain 的 Runnable 对象

from app.rag.retriever import search_knowledge_base


load_dotenv()       # 读取 .env 中的环境变量


### 1. 创建聊天模型对象
# 取 API Key
api_key = os.getenv("dashscope_api_key")

# 检查 API Key 是否配置
if not api_key:
    raise ValueError("未配置 dashscope_api_key，请检查 .env 文件。")

## 1.1 创建大模型对象
try:
    llm = ChatOpenAI(
        model="qwen3.8-flash",
        api_key=api_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )
except Exception as e:
    raise RuntimeError(f"大模型对象初始化失败：{e}") from e

### 2. 将 retriever.py 定义的向量检索函数包装成 LangChain 的 Runnable 对象
retriever = RunnableLambda(
    lambda question: search_knowledge_base(
        query=question,
        k=4
    )
)



### 3. 创建提示词模板
prompt = ChatPromptTemplate.from_template(
    """
    你是一个知识库问答助手。
    请根据知识库资料回答用户的问题。
    如果资料中没有相关信息，请明确说明，不要编造答案。

    知识库资料：
    {context}

    用户问题：
    {question}
    """
)


### 4. 定义文档格式化函数：提取检索到的 Document 对象的 content 正文部分传给 LLM，避免把 metadata 等信息传给大模型
def format_docs(docs):  # docs是要上传的检索到的Document对象，它是一个 list[Document]
    if not docs:
        raise ValueError("检索结果为空，无法生成答案。")

    for doc in docs:
        if not isinstance(doc.page_content, str) or not doc.page_content.strip():
            raise ValueError("检索结果中存在空文档或无效的文档内容。")

    return "\n\n".join(doc.page_content for doc in docs)
        # doc.page_content for doc in docs：生成器表达式，用于遍历 docs，每次取出一个Document的正文
        # "\n\n"：连续两个换行符，通常用于在两段文本之间空一行。


### 5. 创建 RAG Chain
rag_chain = (
    {
        # 将用户问题传给向量检索函数，并把检索到的 Document 列表格式化成文本。
        "context": retriever | format_docs,

        # 原样保留用户问题，作为提示词中的 question。
        "question": RunnablePassthrough(),
    }
    | prompt
    | llm
)



### 6. 定义答案生成函数
def generate_answer(question: str) -> str:
    """输入用户问题，返回 RAG 生成的答案。"""

    ## 6.1 检查用户问题
    if not isinstance(question, str) or not question.strip():
        raise ValueError("用户问题必须是非空字符串。")

    ## 6.2 调用 RAG Chain，执行向量检索、文档格式化和大模型生成
    try:
        response = rag_chain.invoke(question)

    except Exception as e:
        raise RuntimeError(f"RAG 答案生成失败：{e}") from e

    ## 6.3 检查大模型返回的答案
    if not isinstance(response.content, str) or not response.content.strip():
        raise RuntimeError("大模型未返回有效答案。")

    return response.content



if __name__ == '__main__':
    print(generate_answer(""))
