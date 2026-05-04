from fastapi import APIRouter
from app.schemas.response import HealthResponse
from app.core.logger import logger
from sqlalchemy import text
from app.db.session import get_db, SessionLocal
from app.services.retrieval import get_vector_store
from datetime import datetime

router = APIRouter()

@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    try:
        # Check database connection
        db = SessionLocal()
        try:
            db.execute(text("SELECT 1"))
            db_connected = True
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            db_connected = False
        finally:
            db.close()
        
        # Check vector store
        try:
            vector_store = get_vector_store()
            stats = vector_store.get_stats()
            vector_store_ready = stats['total_documents'] >= 0
        except Exception as e:
            logger.error(f"Vector store check failed: {e}")
            vector_store_ready = False
        
        return HealthResponse(
            status="healthy" if (db_connected and vector_store_ready) else "degraded",
            version="1.0.0",
            database_connected=db_connected,
            vector_store_ready=vector_store_ready,
            timestamp=datetime.utcnow()
        )
    
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return HealthResponse(
            status="unhealthy",
            database_connected=False,
            vector_store_ready=False,
            timestamp=datetime.utcnow()
        )
