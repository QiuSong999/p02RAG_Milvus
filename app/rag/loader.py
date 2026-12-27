
"""
文档加载与文本切分模块
功能：
    1、从 MinIO 下载已经上传的原始文件
    2、使用 Docling 解析不同格式的文档
    3、将解析结果导出为 Markdown 文本
    4、将 Markdown 文本封装成 LangChain Document 对象
    5、使用 RecursiveCharacterTextSplitter 切分文本
    6、为每个文本块添加唯一标识
    7、返回切分后的 Document 文档对象列表
"""

### 0、导入依赖
import shutil
import tempfile
from pathlib import Path

from docling.document_converter import DocumentConverter
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.storage.minio_client import minio_client, minio_bucket_name


### 1、初始化 Docling 文档解析器
docling_converter = DocumentConverter()


### 2、初始化文本切分器
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,       # 每个文本块的最大字符数
    chunk_overlap=80      # 相邻文本块之间重叠的字符数
)


### 3、定义文档加载与切分函数
def load_and_split_document(object_name: str) -> list[Document]:
    """
    从 MinIO 下载文件，使用 Docling 解析，再进行文本切分。

    参数：
        object_name：文件在 MinIO 中的对象名称。

    返回：
        LangChain Document 文档对象列表。
    """

    ## 3.1 初始化临时文件路径和 MinIO 响应对象
    temp_file_path = None
    response = None

    try:
        ## 3.2 从 MinIO 获取原始文件
        response = minio_client.get_object(
            bucket_name=minio_bucket_name,
            object_name=object_name
        )

        ## 3.3 获取原始文件的扩展名
        file_suffix = Path(object_name).suffix

        ## 3.4 创建临时文件，并将 MinIO 文件流写入临时文件
        with tempfile.NamedTemporaryFile(
            mode="wb",
            suffix=file_suffix,
            delete=False
        ) as temp_file:

            temp_file_path = temp_file.name

            # 将 MinIO 返回的文件数据流复制到临时文件
            shutil.copyfileobj(response, temp_file)

    finally:
        ## 3.5 关闭 MinIO 响应对象，释放连接
        if response is not None:
            response.close()
            response.release_conn()

    try:
        ## 3.6 使用 Docling 解析临时文件
        result = docling_converter.convert(temp_file_path)

        ## 3.7 将解析结果导出为 Markdown 文本
        markdown_text = result.document.export_to_markdown()

        ## 3.8 将解析后的 Markdown 文本封装成 LangChain Document 对象
        document = Document(
            page_content=markdown_text,       # 经过 Docling 解析出来的文本
            metadata={
                "source": object_name,        # 保存 MinIO 中的原始文件对象名称
                "document_id": object_name    # 使用 MinIO 对象名称作为文档唯一标识
            }
        )

        ## 3.9 使用文本切分器切分 Document 对象
        chunks = text_splitter.split_documents([document])


        ## 3.10 统计每个原始文档的文本块数量，并添加文本块唯一标识
        # 用于统计每个原始文档被切分成多少个文本块
        document_chunk_counts = {}

        # 遍历切分后的所有 Document 文本块
        for document in chunks:

            # 3.10.1 获取当前文本块所属的原始文件 document_id
            document_id = document.metadata["document_id"]

            # 3.10.2 获取当前文件已经统计的文本块数量
            # 如果字典中还没有当前 document_id，则默认从 0 开始
            # 然后加 1，并将结果保存回字典
            document_chunk_counts[document_id] = (
                document_chunk_counts.get(document_id, 0) + 1
            )
            """
            document_chunk_counts = {
                                     "员工管理制度.pdf": 3,   # 表示该文件被切割成几个部分
                                     "公司考勤制度.pdf": 2
                                    }
            """

            # 3.10.3 获取当前文件对应的文本块序号
            # 注意：chunk_index 只是临时变量，不会保存到 metadata 中
            chunk_index = document_chunk_counts[document_id]

            # 3.10.4 添加文本块唯一标识（也就是给 metadata 字典添加一对键值对 segment_id）
            document.metadata["segment_id"] = (
                f"{document_id}_chunk_{chunk_index}"
            )

            # 完善 Document 对象：
            # 通过 document_id 区分文本块来自哪个原始文件，
            # 通过 segment_id 区分该文件中的具体文本块。


        ## 3.11 返回切分后的 Document 文档对象列表
        return chunks

    finally:
        ## 3.12 删除临时文件
        if temp_file_path is not None:
            Path(temp_file_path).unlink(missing_ok=True)
