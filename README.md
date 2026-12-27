# P02 - RAG Milvus 知识库问答系统

## 1. 项目简介

本项目是一个基于 RAG（Retrieval-Augmented Generation，检索增强生成）架构构建的智能知识库问答系统。

系统支持用户上传文档，自动完成文档解析、文本切分、向量化和向量存储，并结合 Milvus 向量数据库实现知识检索，最终通过大语言模型生成基于知识库内容的回答。

项目采用 FastAPI 构建后端 API 服务，使用 MinIO 存储原始上传文件，使用 Milvus 存储文档向量，为用户提供文档管理与知识库问答能力。

## 2. 核心功能

- **文档上传**：通过 FastAPI 接收用户上传的文件。
- **原始文件存储**：使用 MinIO 保存上传的原始文档。
- **文档解析**：使用 Docling 解析文档内容。
- **文本切分**：使用 LangChain Text Splitters 将文档内容切分为文本块。
- **文本向量化**：调用 Embedding 模型将文本块转换为向量。
- **向量存储**：使用 Milvus 存储文档向量及相关元数据。
- **知识库检索**：根据用户问题进行向量相似度检索。
- **智能问答**：结合检索结果和大语言模型生成回答。

## 3. 技术栈

| 技术 | 用途 |
|---|---|
| Python 3.12 | 项目开发语言 |
| FastAPI | 后端 API 框架 |
| Uvicorn | ASGI 服务运行器 |
| Docling | 文档解析 |
| LangChain | 文本切分及模型集成 |
| Milvus | 向量数据库 |
| MinIO | 对象存储 |
| Embedding API | 文本向量化 |
| LLM API | 大语言模型问答 |
| Docker | 项目容器化部署 |

## 4. 项目架构

```text
用户上传文档
     |
     v
FastAPI 接收文件
     |
     v
MinIO 保存原始文件
     |
     v
Docling 文档解析
     |
     v
LangChain 文本切分
     |
     v
Embedding 模型向量化
     |
     v
Milvus 向量存储
     |
     v
用户提出问题
     |
     v
Milvus 向量检索
     |
     v
检索结果 + 用户问题
     |
     v
LLM 大语言模型
     |
     v
生成问答结果
```

## 5. 项目目录

```text
p02RAG_Milvus/
├── app/
│   ├── api/
│   │   ├── upload.py
│   │   └── retrieval_query.py
│   ├── rag/
│   │   ├── embedding.py
│   │   ├── generator.py
│   │   ├── loader.py
│   │   └── retriever.py
│   ├── storage/
│   │   └── minio_client.py
│   └── main.py
├── .dockerignore
├── .gitignore
├── Dockerfile
├── requirements.txt
└── README.md
```

## 6. 部署方式

项目使用 Docker 进行容器化部署。

计划部署环境：

- Linux：CentOS 7.9
- Python：3.12（Docker 容器内部）
- Docker：容器化运行环境
- Milvus：向量数据库
- MinIO：对象存储

## 7. 项目运行

本地开发环境：

```bash
# 安装依赖
pip install -r requirements.txt

# 启动 FastAPI 服务
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

启动后访问：

```text
http://127.0.0.1:8000/docs
```

## 8. 环境变量配置

项目使用 `.env` 文件管理运行配置。

部署时需要根据实际环境配置：

- Milvus 连接地址及数据库信息
- MinIO 服务地址及访问凭证
- LLM API 配置
- Embedding API 配置

注意：`.env` 文件包含敏感配置信息，不应提交到 GitHub。

## 9. 项目状态

当前项目已完成基础 RAG 知识库功能开发，正在进行 Docker 容器化及 Linux 服务器部署。