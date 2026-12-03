"""
Database configuration and models using SQLAlchemy.
Stores query logs, user prompts, responses, retrieved chunks, and latency.
Works seamlessly with SQLite locally, or Azure Database for PostgreSQL / Azure SQL in production.
"""
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from src.config import settings

# Create database engine
connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(settings.DATABASE_URL, connect_args=connect_args)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class QueryLog(Base):
    """Table to record every commuter interaction and RAG performance."""
    __tablename__ = "query_logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    user_query = Column(Text, nullable=False)
    bot_response = Column(Text, nullable=False)
    retrieved_sources = Column(Text, nullable=True)
    latency_ms = Column(Float, nullable=False)
    tokens_used = Column(Integer, default=0)
    status = Column(String(50), default="SUCCESS")

def init_db():
    """Create tables if they don't exist."""
    Base.metadata.create_all(bind=engine)

def get_db():
    """Dependency helper to get a DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()