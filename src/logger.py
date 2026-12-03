"""
Dual Logging System:
1. File Logger: Writes human-readable logs to logs/azure_YYYY-MM-DD_HH-MM-SS.log
2. Database Logger: Writes structured query telemetry into PostgreSQL / SQLite.
"""
import logging
from datetime import datetime
from pathlib import Path
from src.config import ROOT_DIR
from src.database import SessionLocal, QueryLog

# 1. Setup logs folder
LOGS_DIR = ROOT_DIR / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)

# Generate timestamped log filename: logs/azure_YYYY-MM-DD_HH-MM-SS.log
current_time_str = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
log_file_path = LOGS_DIR / f"azure_{current_time_str}.log"

# 2. Configure Python standard logger
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s",
    handlers=[
        logging.FileHandler(log_file_path, encoding="utf-8"),
        logging.StreamHandler()
    ]
)

app_logger = logging.getLogger("PuneMetroAI")
app_logger.info(f"Initialized live file logger: {log_file_path}")

# 3. Live Database Logging Function
def log_query_to_db(user_query: str, bot_response: str, sources: list, latency_ms: float, tokens_used: int = 0, status: str = "SUCCESS"):
    """Saves commuter query interaction to the live database."""
    session = SessionLocal()
    try:
        sources_str = ", ".join(sources) if isinstance(sources, list) else str(sources)
        record = QueryLog(
            user_query=user_query,
            bot_response=bot_response,
            retrieved_sources=sources_str,
            latency_ms=latency_ms,
            tokens_used=tokens_used,
            status=status
        )
        session.add(record)
        session.commit()
        app_logger.info(f"Recorded interaction in database (Latency: {latency_ms:.2f}ms, Status: {status})")
    except Exception as e:
        session.rollback()
        app_logger.error(f"Failed to write query log to database: {e}")
    finally:
        session.close()