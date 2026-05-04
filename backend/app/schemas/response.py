from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime

class ToolComparisonCell(BaseModel):
    """Single cell in comparison table"""
    value: str = Field(..., description="The extracted value")
    source_url: str = Field(..., description="Hyperlink to source documentation")
    confidence_score: float = Field(
        default=0.9,
        ge=0.0,
        le=1.0,
        description="Confidence score 0-1"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "value": "Supports Python, Java, Scala",
                "source_url": "https://airflow.apache.org/docs/apache-airflow/stable/concepts.html",
                "confidence_score": 0.95
            }
        }


class ToolComparison(BaseModel):
    """Complete tool information for comparison"""
    tool_name: str = Field(..., description="Name of the ETL tool")
    rank: int = Field(..., description="Rank (1, 2, or 3)")
    match_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Overall match score to user requirements"
    )
    comparison_data: Dict[str, ToolComparisonCell] = Field(
        ...,
        description="Feature -> Value + Source mapping"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "tool_name": "Apache Airflow",
                "rank": 1,
                "match_score": 0.92,
                "comparison_data": {
                    "Deployment": {
                        "value": "Self-hosted, Managed (Cloud providers)",
                        "source_url": "https://airflow.apache.org/",
                        "confidence_score": 0.95
                    },
                    "Pricing": {
                        "value": "Open source, Free",
                        "source_url": "https://airflow.apache.org/",
                        "confidence_score": 0.98
                    }
                }
            }
        }


class ETLQueryResponse(BaseModel):
    """Response with top 3 recommended tools and comparison"""
    status: str = Field(default="success", description="success or error")
    top_3_tools: List[ToolComparison] = Field(
        ...,
        description="Top 3 ranked tools with comparison data"
    )
    reasoning: str = Field(
        ...,
        description="Explanation of why these tools were selected"
    )
    overall_confidence: float = Field(
        default=0.85,
        ge=0.0,
        le=1.0,
        description="Overall confidence in recommendations"
    )
    execution_time_ms: float = Field(..., description="Query execution time in milliseconds")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "success",
                "top_3_tools": [
                    {
                        "tool_name": "Apache Airflow",
                        "rank": 1,
                        "match_score": 0.92,
                        "comparison_data": {}
                    }
                ],
                "reasoning": "Apache Airflow matches your hybrid use case...",
                "overall_confidence": 0.88,
                "execution_time_ms": 1250.45
            }
        }


class RefreshKBResponse(BaseModel):
    """Response from knowledge base refresh"""
    status: str = Field(..., description="started, in-progress, completed, or failed")
    task_id: Optional[str] = Field(default=None, description="Celery task ID")
    documents_added: int = Field(default=0, description="Number of new documents added")
    documents_updated: int = Field(default=0, description="Number of documents updated")
    documents_skipped: int = Field(default=0, description="Number of documents skipped")
    chunks_created: int = Field(default=0, description="Number of chunks created")
    embeddings_generated: int = Field(default=0, description="Number of embeddings generated")
    duration_seconds: float = Field(default=0.0, description="Total duration in seconds")
    error_message: Optional[str] = Field(default=None, description="Error message if failed")
    tools_refreshed: List[str] = Field(default=[], description="List of tools refreshed")
    started_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: Optional[datetime] = Field(default=None)

    class Config:
        json_schema_extra = {
            "example": {
                "status": "completed",
                "task_id": "abc123def456",
                "documents_added": 42,
                "documents_updated": 15,
                "documents_skipped": 3,
                "chunks_created": 250,
                "embeddings_generated": 250,
                "duration_seconds": 145.67,
                "tools_refreshed": ["apache_airflow", "aws_glue"],
                "started_at": "2025-01-15T10:30:00",
                "completed_at": "2025-01-15T10:32:26"
            }
        }


class HealthResponse(BaseModel):
    """Health check response"""
    status: str = Field(default="healthy")
    version: str = Field(default="1.0.0")
    database_connected: bool = Field(default=True)
    vector_store_ready: bool = Field(default=True)
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "version": "1.0.0",
                "database_connected": True,
                "vector_store_ready": True,
                "timestamp": "2025-01-15T10:30:00"
            }
        }


class ErrorResponse(BaseModel):
    """Error response"""
    status: str = Field(default="error")
    error_code: str = Field(..., description="Error code identifier")
    message: str = Field(..., description="Error message")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Additional error details")

    class Config:
        json_schema_extra = {
            "example": {
                "status": "error",
                "error_code": "INVALID_REQUEST",
                "message": "Invalid use_case provided",
                "details": {"received": "invalid_value", "expected": ["batch", "streaming", "hybrid"]}
            }
        }
