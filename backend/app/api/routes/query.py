from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.schemas.request import ETLQueryRequest
from app.schemas.response import ETLQueryResponse, ErrorResponse
from app.db.session import get_db
from app.db.models import QueryLog
from app.agents import get_orchestrator
from app.core.logger import logger
from datetime import datetime
import time

router = APIRouter()

@router.post("/query", response_model=ETLQueryResponse)
async def query_tools(
    request: ETLQueryRequest,
    db: Session = Depends(get_db)
):
    """
    Query for top 3 ETL tool recommendations based on requirements
    
    - **use_case**: batch, streaming, or hybrid
    - **scale**: startup, mid-size, or enterprise
    - **budget**: low, medium, or high
    - **cloud_preference**: cloud, on-premise, or hybrid
    - **realtime_needed**: Whether real-time processing is required
    - **ease_vs_flexibility**: Preference balance (ease, balanced, flexibility)
    """
    start_time = time.time()
    
    try:
        logger.info(f"Received query: {request.use_case} {request.scale} {request.budget}")
        
        # Get orchestrator and run query
        orchestrator = get_orchestrator()
        response = await orchestrator.query(request)
        
        # Log successful query
        if response.status == "success":
            tool_names = ",".join([t.tool_name for t in response.top_3_tools])
            query_log = QueryLog(
                user_query=f"{request.use_case} {request.scale} {request.budget} {request.cloud_preference}",
                selected_tools=tool_names,
                execution_time_ms=response.execution_time_ms,
                success=True
            )
            db.add(query_log)
            db.commit()
        
        return response
    
    except Exception as e:
        logger.error(f"Query failed: {e}", exc_info=True)
        
        # Log failed query
        try:
            query_log = QueryLog(
                user_query=str(request.dict()),
                selected_tools="error",
                execution_time_ms=(time.time() - start_time) * 1000,
                success=False,
                error_message=str(e)
            )
            db.add(query_log)
            db.commit()
        except:
            pass
        
        raise HTTPException(
            status_code=500,
            detail=f"Query processing failed: {str(e)}"
        )

@router.get("/query/stats")
async def get_query_stats(db: Session = Depends(get_db)):
    """Get query statistics"""
    try:
        total_queries = db.query(QueryLog).count()
        successful_queries = db.query(QueryLog).filter(QueryLog.success == True).count()
        failed_queries = db.query(QueryLog).filter(QueryLog.success == False).count()
        
        avg_execution_time = 0
        if total_queries > 0:
            from sqlalchemy import func
            result = db.query(func.avg(QueryLog.execution_time_ms)).scalar()
            avg_execution_time = float(result) if result else 0
        
        return {
            "total_queries": total_queries,
            "successful_queries": successful_queries,
            "failed_queries": failed_queries,
            "success_rate": successful_queries / total_queries if total_queries > 0 else 0,
            "average_execution_time_ms": avg_execution_time
        }
    
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))
