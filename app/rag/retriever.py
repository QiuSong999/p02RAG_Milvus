"""
知识库检索模块。
主要职责：
    1. 接收 loader.py 返回的 Document 文档块。
    2. 使用 Embedding 模型将文档块转换成向量，并将文档及向量存入 Milvus。
    3. 连接已经存在的 Milvus Collection。
    4. 根据用户问题进行向量相似度检索，返回相关的 Document 文档块。
"""


### 0、导入所需的模块和对象
from functools import lru_cache

from langchain_core.documents import Document
from langchain_milvus import Milvus
from pymilvus import MilvusClient

from app.rag.embedding import embeddings


### 1、创建 Milvus 配置对象
milvus_uri = "http://192.168.88.130:19530"
database_name = "p02RAG_Milvus"
collection_name = "p02rag_milvus_knowledge"

connection_args = {
    "uri": milvus_uri,
    "db_name": database_name
}


### 2、定义创建 Milvus 数据库的函数
def create_database():
    """
    检查 Milvus 数据库是否存在。
    如果不存在，则自动创建。
    """
    client = MilvusClient(
        uri=milvus_uri
    )

    try:
        ## 2.1 获取当前 Milvus 中的数据库列表
        databases = client.list_databases()

        ## 2.2 判断数据库是否存在，不存在则创建
        if database_name not in databases:
            client.create_database(
                db_name=database_name
            )
            print(f"Milvus 数据库 {database_name} 创建成功")
        else:
            print(f"Milvus 数据库 {database_name} 已存在")

    finally:
        client.close()


### 3、项目启动时自动创建数据库
create_database()


### 4、定义创建 Milvus 向量存储并写入文档的函数
def build_knowledge_base(chunks: list[Document]):
    """
    将切分后的 Document 文档块向量化，并存入 Milvus。
    参数：
        chunks：loader.py 返回的 Document 文档块列表。
    返回：
        Milvus 向量存储对象。
    """
    try:
        ## 4.1 创建 Milvus 向量存储对象
        vector_store = Milvus(
            embedding_function=embeddings,
            collection_name=collection_name,
            connection_args=connection_args,
            drop_old=False
        )

        ## 4.2 将 Document 文档块向量化，并写入 Milvus
        vector_store.add_documents(documents=chunks)

    except Exception as e:
        raise RuntimeError(
            f"知识库构建失败（Milvus 写入或 Embedding 向量化失败）：{e}"
        ) from e

    ## 4.3 入库完成后，清理旧连接缓存
    connect_knowledge_base.cache_clear()

    return vector_store


### 5、定义连接已有 Milvus 向量知识库的函数
@lru_cache(maxsize=1)
def connect_knowledge_base():
    """
    连接已经存在的 Milvus Collection，不重新写入文档。
    返回：
        Milvus 向量存储对象。
    """
    try:
        ## 5.1 连接已有 Collection
        vector_store = Milvus(
            embedding_function=embeddings,
            collection_name=collection_name,
            connection_args=connection_args
        )

        return vector_store

    except Exception as e:
        raise RuntimeError(
            f"Milvus 向量索引连接失败：{e}"
        ) from e


### 6、定义向量相似度检索函数
def search_knowledge_base(query: str, k: int = 4) -> list[Document]:
    """
    根据用户问题，从 Milvus 中检索相关文档块。
    参数：
        query：用户提出的问题。
        k：返回最相关的文档块数量。
    返回：
        检索到的 Document 文档块列表。
    """
    try:
        ## 6.1 连接已有知识库
        vector_store = connect_knowledge_base()

        ## 6.2 执行向量相似度检索
        results = vector_store.similarity_search(
            query=query,
            k=k
        )

        return results

    except Exception as e:
        raise RuntimeError(
            f"Milvus 向量检索失败：{e}"
        ) from e
