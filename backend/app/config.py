"""应用配置"""
import os


class Settings:
    # 演示环境默认使用SQLite，避免本地录制必须安装MySQL。
    # 如需连接MySQL，设置 DB_TYPE=mysql 并配置下面的DB_*变量。
    DB_TYPE: str = os.getenv("DB_TYPE", "sqlite").lower()

    # 数据库配置
    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_PORT: int = int(os.getenv("DB_PORT", "3306"))
    DB_USER: str = os.getenv("DB_USER", "root")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "")
    DB_NAME: str = os.getenv("DB_NAME", "code_eval_platform")
    SQLITE_PATH: str = os.getenv("SQLITE_PATH", "./demo.db")
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        f"sqlite:///{SQLITE_PATH}"
        if DB_TYPE == "sqlite"
        else f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}",
    )

    # JWT配置
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-this-to-a-secure-random-key-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 480  # 8小时

    # 外部服务地址（其他成员模块）
    # 成员一 AI助教: 8001, 成员二 综合测评: 8002, 成员五 推荐: 8003
    AI_SERVICE_URL: str = os.getenv("AI_SERVICE_URL", "http://localhost:8001")
    EVALUATION_SERVICE_URL: str = os.getenv(
        "EVALUATION_SERVICE_URL", "http://localhost:8002"
    )
    RECOMMENDATION_SERVICE_URL: str = os.getenv(
        "RECOMMENDATION_SERVICE_URL", "http://localhost:8003"
    )

    # 应用配置
    APP_NAME: str = "编程智能评测与AI助教系统-业务后端"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "true").lower() == "true"


settings = Settings()
