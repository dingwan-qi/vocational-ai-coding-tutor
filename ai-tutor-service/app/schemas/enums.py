from enum import Enum


class TaskType(str, Enum):
    algorithm = "algorithm"
    database = "database"
    frontend = "frontend"
    backend = "backend"
    project = "project"


class ProgrammingLanguage(str, Enum):
    python = "python"
    java = "java"
    c = "c"
    cpp = "cpp"
    sql = "sql"
    html_css_js = "html-css-js"
    springboot = "springboot"
    fastapi = "fastapi"


class StudentLevel(str, Enum):
    beginner = "beginner"
    intermediate = "intermediate"
    advanced = "advanced"


class EvaluationStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    ACCEPTED = "ACCEPTED"
    PARTIAL_ACCEPTED = "PARTIAL_ACCEPTED"
    WRONG_ANSWER = "WRONG_ANSWER"
    COMPILE_ERROR = "COMPILE_ERROR"
    RUNTIME_ERROR = "RUNTIME_ERROR"
    TIME_LIMIT_EXCEEDED = "TIME_LIMIT_EXCEEDED"
    MEMORY_LIMIT_EXCEEDED = "MEMORY_LIMIT_EXCEEDED"
    SYSTEM_ERROR = "SYSTEM_ERROR"
