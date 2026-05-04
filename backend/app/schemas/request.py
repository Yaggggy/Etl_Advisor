from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum

class UseCaseEnum(str, Enum):
    batch = "batch"
    streaming = "streaming"
    hybrid = "hybrid"

class ScaleEnum(str, Enum):
    startup = "startup"
    mid_size = "mid-size"
    enterprise = "enterprise"

class BudgetEnum(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"

class CloudPreferenceEnum(str, Enum):
    cloud = "cloud"
    on_premise = "on-premise"
    hybrid = "hybrid"

class EaseVsFlexibilityEnum(str, Enum):
    ease = "ease"
    balanced = "balanced"
    flexibility = "flexibility"


class ETLQueryRequest(BaseModel):
    """User's ETL tool requirement request"""
    use_case: UseCaseEnum = Field(..., description="batch, streaming, or hybrid")
    scale: ScaleEnum = Field(..., description="startup, mid-size, or enterprise")
    budget: BudgetEnum = Field(..., description="low, medium, or high")
    cloud_preference: CloudPreferenceEnum = Field(..., description="cloud, on-premise, or hybrid")
    realtime_needed: bool = Field(default=False, description="Real-time processing requirement")
    ease_vs_flexibility: EaseVsFlexibilityEnum = Field(
        default="balanced",
        description="Preference: ease, balanced, or flexibility"
    )
    additional_requirements: Optional[str] = Field(
        default=None,
        description="Any additional specific requirements"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "use_case": "hybrid",
                "scale": "enterprise",
                "budget": "high",
                "cloud_preference": "hybrid",
                "realtime_needed": True,
                "ease_vs_flexibility": "balanced",
                "additional_requirements": "Need to handle streaming data from Kafka"
            }
        }


class RefreshKBRequest(BaseModel):
    """Request to refresh knowledge base"""
    tool_names: Optional[List[str]] = Field(
        default=None,
        description="Specific tools to refresh. If None, refresh all."
    )
    force: bool = Field(
        default=False,
        description="Force refresh even if recently crawled"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "tool_names": ["apache_airflow", "aws_glue"],
                "force": False
            }
        }
