"""数据库连接与Session管理"""
from sqlmodel import Session, SQLModel, create_engine
from app.config import settings

engine_kwargs = {"echo": settings.DEBUG}
if settings.DATABASE_URL.startswith("sqlite"):
    engine_kwargs["connect_args"] = {"check_same_thread": False}
else:
    engine_kwargs.update(pool_size=10, max_overflow=20, pool_recycle=3600)

engine = create_engine(settings.DATABASE_URL, **engine_kwargs)


def create_db_and_tables():
    """创建所有数据库表（开发环境使用，生产环境用Alembic迁移）"""
    SQLModel.metadata.create_all(engine)


def get_session():
    """获取数据库Session（FastAPI依赖注入用）"""
    with Session(engine) as session:
        yield session
