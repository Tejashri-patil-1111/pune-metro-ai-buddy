"""
Milestone 7: FastAPI Backend Service
Exposes REST endpoints for the Pune Metro RAG Engine and live query logs.
"""
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from src.config import settings
from src.database import get_db, init_db, QueryLog
from src.rag_engine import ask_pune_metro
from src.logger import app_logger

# Initialize database tables on startup
init_db()

app = FastAPI(
    title="Pune Metro AI Commuter Assistant API",
    description="100% Azure Cloud RAG Backend for Pune Metro (Purple, Aqua & Pink Lines)",
    version="1.0.0",
)

# Enable CORS so frontends can communicate cleanly
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic Schemas
class QueryRequest(BaseModel):
    query: str = Field(..., min_length=2, example="What is the fare from District Court to Hinjawadi Phase 3?")
    top_k: int = Field(default=4, ge=1, le=10)


class QueryResponse(BaseModel):
    answer: str
    sources: List[str]
    latency_ms: float
    tokens_used: int


class LogEntry(BaseModel):
    id: int
    timestamp: str
    user_query: str
    bot_response: str
    retrieved_sources: Optional[str]
    latency_ms: float
    tokens_used: int
    status: str


@app.get("/health", tags=["System"])
def health_check():
    """Verify API service is alive."""
    return {
        "status": "healthy",
        "service": "Pune Metro AI Backend",
        "search_index": settings.AZURE_SEARCH_INDEX_NAME,
    }


@app.post("/query", response_model=QueryResponse, tags=["RAG"])
def query_metro_assistant(request: QueryRequest):
    """Process a commuter question through the Azure RAG pipeline."""
    try:
        result = ask_pune_metro(user_query=request.query, top_k=request.top_k)
        return QueryResponse(**result)
    except Exception as e:
        app_logger.error(f"API /query error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/logs", response_model=List[LogEntry], tags=["Telemetry"])
def get_recent_logs(limit: int = 20, db: Session = Depends(get_db)):
    """Fetch recent commuter query logs from the live database."""
    logs = db.query(QueryLog).order_by(QueryLog.id.desc()).limit(limit).all()
    return [
        LogEntry(
            id=log.id,
            timestamp=log.timestamp.strftime("%Y-%m-%d %H:%M:%S") if log.timestamp else "",
            user_query=log.user_query,
            bot_response=log.bot_response,
            retrieved_sources=log.retrieved_sources,
            latency_ms=round(log.latency_ms, 2),
            tokens_used=log.tokens_used,
            status=log.status,
        )
        for log in logs
    ]


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main:app", host=settings.API_HOST, port=settings.API_PORT, reload=True)