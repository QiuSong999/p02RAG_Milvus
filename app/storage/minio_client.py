"""
MinIO 客户端连接模块
功能：
    1、读取项目根目录 .env 配置
    2、创建 MinIO 客户端
    3、检查 Bucket 是否存在，不存在则创建
"""

### 0、导入依赖
import os
from pathlib import Path

from dotenv import load_dotenv
from minio import Minio


### 1、获取项目根目录
project_root = Path(__file__).resolve().parents[2]


### 2、加载/检查配置
## 2.1 加载项目根目录下的 .env 文件
load_dotenv(project_root / ".env")


## 2.2 读取 MinIO 配置
minio_endpoint = os.getenv("minio_endpoint")
minio_access_key = os.getenv("minio_access_key")
minio_secret_key = os.getenv("minio_secret_key")
minio_bucket_name = os.getenv("minio_bucket_name")

## 2.3 将字符串转换为布尔值
minio_secure = os.getenv("minio_secure", "False").lower() == "true"


## 2.4 检查必要配置是否填写
if not all([
    minio_endpoint,
    minio_access_key,
    minio_secret_key,
    minio_bucket_name
]):
    raise ValueError("MinIO 配置不完整，请检查项目根目录下的 .env 文件")



### 3、创建 MinIO 客户端
## 3.1 MinIO 客户端初始化
minio_client = Minio(
    endpoint=minio_endpoint,        # MinIO 服务地址
    access_key=minio_access_key,    #登录用户名
    secret_key=minio_secret_key,    #登录密码
    secure=minio_secure             #是否使用 HTTPS，当前使用 HTTP(需要布尔值)
)

## 3.2 根据客户端,创建Bucket（存储桶）
# 存储桶（Bucket）是云端对象存储里用来存放文件和数据的基本逻辑容器，
# 可以把它粗略理解成带权限、地域和计费规则的“云端大箱子”或可配置的“文件夹”。
def create_bucket_if_not_exists():
    """
    检查 Bucket 是否存在，不存在则创建。
    """

    if not minio_client.bucket_exists(minio_bucket_name):
        #⭐.bucket_exists(存储桶名)：MinIO Python SDK 提供的方法，检查指定存储桶是否存在
        minio_client.make_bucket(minio_bucket_name)
        #⭐.make_bucket() 也是 MinIO Python SDK 提供的方法，用于创建存储桶（Bucket）

        print(f"Bucket 创建成功：{minio_bucket_name}")
    else:
        print(f"Bucket 已存在：{minio_bucket_name}")




### 4、上传原始文件到 MinIO
def upload_file_to_minio(file, object_name: str, content_type: str):
    """
    将 FastAPI 接收到的文件上传到 MinIO。

    参数：
        file：FastAPI 接收到的 UploadFile 对象
        object_name：上传到 MinIO 后的对象名称
        content_type：文件 MIME 类型

    返回：
        MinIO 中的对象名称
    """

    ## 4.1 获取文件大小
    file_size = file.size

    ## 4.2 上传文件流
    minio_client.put_object(
        bucket_name=minio_bucket_name,      # 指定上传到哪个 Bucket 存储桶
        object_name=object_name,            # 指定文件在 MinIO 中的对象名称
        data=file.file,                     # 上传文件数据流
        #⭐file：FastAPI 接收到的 UploadFile 对象；⭐.file：UploadFile 对象的一个属性，里面保存着实际的文件对象。
        #file.file：通过这个属性，拿到实际的文件对象，也就是文件数据流
        length=file_size,                   # 文件大小，单位 Byte
        content_type=content_type           # 指定文件 MIME 类型
    )
    # ⭐put_object()：从文件对象或数据流上传数据
    # ⭐fput_object()：从本地文件路径上传文件

    print(f"文件上传成功：{object_name}")

    return object_name


