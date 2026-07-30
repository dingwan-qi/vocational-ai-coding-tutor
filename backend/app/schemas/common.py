"""通用接口返回格式和枚举常量"""
from datetime import datetime
from typing import Any, Optional, List
from pydantic import BaseModel


# ========== 统一外层返回格式 ==========

class ApiResponse(BaseModel):
    code: int = 200
    message: str = "success"
    data: Any = None
    timestamp: str = ""


def success(data: Any = None, message: str = "success") -> dict:
    return {
        "code": 200,
        "message": message,
        "data": data,
        "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    }


def error(code: int, message: str, data: Any = None) -> dict:
    return {
        "code": code,
        "message": message,
        "data": data,
        "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    }


# ========== 任务类型和语言枚举 ==========

TASK_TYPES = ["algorithm", "database", "frontend", "backend", "project"]
LANGUAGES = ["python", "java", "c", "cpp", "sql", "html-css-js", "springboot", "fastapi"]

# ========== 测评状态枚举 ==========

EVALUATION_STATUSES = [
    "PENDING", "RUNNING",
    "ACCEPTED", "PARTIAL_ACCEPTED", "WRONG_ANSWER",
    "COMPILE_ERROR", "RUNTIME_ERROR",
    "TIME_LIMIT_EXCEEDED", "MEMORY_LIMIT_EXCEEDED",
    "SYSTEM_ERROR",
]

# ========== 学习阶段 ==========

LEARNING_STAGES = ["foundation", "application", "advanced", "comprehensive"]

# ========== 学生等级 ==========

STUDENT_LEVELS = ["beginner", "intermediate", "advanced"]

# ========== 难度等级 ==========

DIFFICULTY_LEVELS = ["basic", "practice", "advanced"]

# ========== 提示等级 ==========

HINT_LEVELS = [1, 2, 3, 4, 5]  # 1=思考方向引导, 2=知识点提示, 3=错误位置指出, 4=详细讲解, 5=参考代码

# ========== 分页 ==========

class PaginationParams(BaseModel):
    page: int = 1
    pageSize: int = 20


class PaginatedData(BaseModel):
    items: List[Any]
    total: int
    page: int
    pageSize: int
    totalPages: int
