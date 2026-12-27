
"""
FastAPI 知识库问答接口
功能：
    1、接收用户提交的问题。
    2、调用 generator.py 执行 RAG 问答。
    3、返回大模型生成的答案。
"""


### 0、导入依赖
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.rag.generator import generate_answer


### 1、创建路由对象
router = APIRouter(
    prefix="/rag",
    tags=["知识库问答"]
)


### 2、定义用户问题请求模型
class QueryRequest(BaseModel):
    """
    用户知识库问答请求参数。
    """
    question: str


### 3、定义知识库问答路由函数
@router.post("/question")
def Retriever_query(request: QueryRequest):
    """
    接收用户问题，调用 Generator 生成答案。
    """

    ## 3.1 检查用户问题
    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="用户问题不能为空"
        )

    ## 3.2 调用 Generator 生成答案
    try:
        answer = generate_answer(
            question=request.question
        )

        ## 3.3 返回问答结果
        return {
            "question": request.question,
            "answer": answer
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"知识库问答失败：{str(e)}"
        ) from e
