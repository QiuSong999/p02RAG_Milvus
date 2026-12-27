
"""
FastAPI 文档上传接口
功能：
    1、接收用户上传的文件
    2、将原始文件上传到 MinIO
    3、调用 Loader 解析文档并进行文本切分
    4、将切分后的 Document 文档块向量化并存入 Milvus
    5、返回文件上传和文本切分结果
"""

### 0、导入依赖
import uuid

from fastapi import APIRouter, File, UploadFile, HTTPException

from app.storage.minio_client import (
    upload_file_to_minio
)

from app.rag.loader import (
    load_and_split_document
)

from app.rag.retriever import (
    build_knowledge_base
)


### 1、创建路由对象
router = APIRouter(
    prefix="/documents",
    tags=["文档上传"]
)


### 2、定义文件上传接口
@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    接收用户上传的文件，保存到 MinIO，解析切分后存入 Milvus。
    """
    try:
        ## 2.1 获取上传文件的参数

        # 2.1.1 获取上传文件的原始文件名
        original_filename = file.filename
        if not original_filename:
            raise HTTPException(status_code=400, detail="上传文件名不能为空")

        # 2.1.2 防止文件名中包含路径
        original_filename = original_filename.replace("\\", "/").split("/")[-1]

        # 2.1.3 生成 MinIO 对象名称
        object_name = f"documents/{uuid.uuid4().hex}_{original_filename}"

        # 2.1.4 获取文件内容类型
        content_type = file.content_type or "application/octet-stream"

        # 2.1.5 获取文件大小
        file_size = file.size

        ## 2.2 调用 MinIO 客户端上传文件
        upload_file_to_minio(
            file=file,
            object_name=object_name,
            content_type=content_type
        )

        ## 2.3 调用 Loader 解析文档并进行文本切分
        chunks = load_and_split_document(object_name=object_name)

        ## 2.4 调用 Milvus，将 Document 文档块向量化并存入向量数据库
        vector_store = build_knowledge_base(chunks=chunks)

        ### 2.5 返回上传、文本切分和向量入库结果
        return {
            "message": "文件上传、解析、文本切分和向量入库成功",
            "original_filename": original_filename,
            "object_name": object_name,
            "file_size": file_size,
            "content_type": content_type,
            "chunk_count": len(chunks),
            "milvus_collection": "p02_rag_milvus_knowledge"
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"文件上传或文档处理失败：{str(e)}"
        )
    finally:
        await file.close()
