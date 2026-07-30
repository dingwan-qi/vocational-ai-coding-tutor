"""FastAPI应用入口"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from database.connection import create_db_and_tables
from app.demo_seed import seed_demo_data
from app.routers import agents, auth, courses, tasks, submissions, knowledge_points, profiles, resources, ai


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期"""
    # 启动时：自动建表（开发环境）
    try:
        create_db_and_tables()
        seed_demo_data()
        print("数据库表初始化完成")
    except Exception as e:
        print(f"数据库初始化警告: {e}")
        print(f"请确认数据库配置可用，当前连接为 {settings.DATABASE_URL}")
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
)

# CORS配置 — 允许前端跨域访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 开发环境允许所有来源，生产环境需限制
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router)
app.include_router(courses.router)
app.include_router(tasks.router)
app.include_router(submissions.router)
app.include_router(knowledge_points.router)
app.include_router(profiles.router)
app.include_router(resources.router)
app.include_router(ai.router)
app.include_router(agents.router)


@app.get("/")
def root():
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
    }


@app.get("/api/health")
def health_check():
    """健康检查接口"""
    return {
        "code": 200,
        "message": "success",
        "data": {
            "status": "ok",
            "service": settings.APP_NAME,
            "database": settings.DB_TYPE,
            "mockNote": "SQLite为本地录制演示模式，可通过DB_TYPE=mysql切换正式数据库",
        },
        "timestamp": __import__("datetime").datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    }
