from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from app.schemas.request import RefreshKBRequest
from app.schemas.response import RefreshKBResponse
from app.db.session import get_db
from app.db.models import ToolProfile
from app.services.kb_service import get_kb_service
from app.services.crawler import get_crawler
from app.core.logger import logger
from datetime import datetime
import asyncio

router = APIRouter()

# Refresh task state
_refresh_tasks = {}

@router.post("/refresh", response_model=RefreshKBResponse)
async def refresh_knowledge_base(
    request: RefreshKBRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Trigger knowledge base refresh
    
    - **tool_names**: Specific tools to refresh. If None, refresh all.
    - **force**: Force refresh even if recently crawled
    """
    try:
        logger.info("Knowledge base refresh initiated")
        
        # Get tools to refresh
        if request.tool_names:
            tools = db.query(ToolProfile).filter(
                ToolProfile.name.in_(request.tool_names)
            ).all()
        else:
            tools = db.query(ToolProfile).filter(ToolProfile.is_active == True).all()
        
        if not tools:
            raise HTTPException(status_code=404, detail="No tools found for refresh")
        
        # Start background task
        task_id = f"refresh_{datetime.utcnow().timestamp()}"
        background_tasks.add_task(
            _refresh_task,
            task_id=task_id,
            tools=tools,
            db_session=db,
            force=request.force
        )
        
        # Initialize task state
        _refresh_tasks[task_id] = {
            "status": "started",
            "started_at": datetime.utcnow(),
            "documents_added": 0,
            "documents_updated": 0,
            "documents_skipped": 0,
            "chunks_created": 0,
            "embeddings_generated": 0,
            "tools_refreshed": []
        }
        
        return RefreshKBResponse(
            status="started",
            task_id=task_id,
            started_at=datetime.utcnow()
        )
    
    except Exception as e:
        logger.error(f"Error starting refresh: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def _refresh_task(task_id: str, tools: list, db_session: Session, force: bool):
    """Background task to refresh knowledge base"""
    try:
        start_time = datetime.utcnow()
        _refresh_tasks[task_id]["status"] = "in-progress"
        
        crawler = get_crawler()
        kb_service = get_kb_service(db_session)
        
        for tool in tools:
            logger.info(f"Refreshing {tool.name}...")
            
            # Check if refresh needed
            if not force and tool.last_refresh_time:
                time_since_refresh = (datetime.utcnow() - tool.last_refresh_time).total_seconds()
                if time_since_refresh < 3600:  # 1 hour
                    logger.info(f"Skipping {tool.name} - recently refreshed")
                    continue
            
            try:
                # Delete old documents
                kb_service.delete_tool_documents(tool.id)
                
                # Crawl documentation
                docs = crawler.crawl_documentation([tool.documentation_url])
                logger.info(f"Crawled {len(docs)} documents for {tool.name}")
                
                # Add to knowledge base
                added_count = 0
                for doc in docs:
                    result = kb_service.add_document(
                        tool_id=tool.id,
                        url=doc['url'],
                        title=doc['title'],
                        content=doc['content']
                    )
                    if result and result['status'] in ['added', 'duplicate']:
                        added_count += 1
                
                # Update tool refresh time
                tool.last_refresh_time = datetime.utcnow()
                db_session.commit()
                
                _refresh_tasks[task_id]["documents_added"] += added_count
                _refresh_tasks[task_id]["tools_refreshed"].append(tool.name)
                
                logger.info(f"Added {added_count} documents for {tool.name}")
            
            except Exception as e:
                logger.error(f"Error refreshing {tool.name}: {e}")
                _refresh_tasks[task_id]["documents_skipped"] += 1
        
        # Get final statistics
        stats = kb_service.get_statistics()
        
        end_time = datetime.utcnow()
        duration = (end_time - start_time).total_seconds()
        
        _refresh_tasks[task_id].update({
            "status": "completed",
            "completed_at": end_time,
            "duration_seconds": duration,
            "chunks_created": stats.get('total_chunks', 0),
            "embeddings_generated": stats.get('total_chunks', 0)
        })
        
        logger.info(f"Refresh completed in {duration:.1f}s")
    
    except Exception as e:
        logger.error(f"Refresh task failed: {e}", exc_info=True)
        _refresh_tasks[task_id]["status"] = "failed"
        _refresh_tasks[task_id]["error_message"] = str(e)

@router.get("/refresh/status/{task_id}")
async def get_refresh_status(task_id: str):
    """Get status of refresh task"""
    if task_id not in _refresh_tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task_state = _refresh_tasks[task_id]
    return RefreshKBResponse(**task_state)

@router.get("/kb/stats")
async def get_kb_stats(db: Session = Depends(get_db)):
    """Get knowledge base statistics"""
    try:
        kb_service = get_kb_service(db)
        stats = kb_service.get_statistics()
        return stats
    except Exception as e:
        logger.error(f"Error getting KB stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))
