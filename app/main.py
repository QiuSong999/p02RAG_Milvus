"""
FastAPI 主应用入口
功能：
    1、创建 FastAPI 应用
    2、注册文档上传路由
    3、注册知识检索路由
"""

### 0、导入依赖
from fastapi import FastAPI

from app.api.upload import router as upload_router
from app.api.retrieval_query import  router as query_router



### 1、创建 FastAPI 应用
app = FastAPI(
    title="RAG Milvus 知识库系统",
    description="基于 FastAPI、MinIO 和 Milvus 的 RAG 知识库系统",
    version="1.0.0"
)


### 2、注册路由
app.include_router(upload_router)
app.include_router(query_router)



### 3、启动 FastAPI 服务
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
